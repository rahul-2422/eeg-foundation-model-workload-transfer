# Unit tests for scripts/fm_adapter.py: synthetic signal with known properties + one real COG-BCI subject.
import os, sys, warnings
import numpy as np
import torch
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import fm_adapter as A

torch.set_num_threads(8)
rng = np.random.default_rng(0)
EXPECT_TOKENS = {"labram": (28, 200), "cbramod": (28, 200), "biot": (42, 256), "reve": (28, 512)}


def synth(n=16):
    t = np.arange(256) / 128.0
    x = 10e-6 * np.sin(2 * np.pi * 10 * t)[None, None, :] * rng.uniform(0.5, 1.5, (n, 14, 1))  # 10 Hz, ~7 uV rms, in volts
    return (x + 2e-6 * rng.standard_normal((n, 14, 256))).astype(np.float64)


def test_resample():
    x = synth(2)
    y = A.to_200hz(x)
    assert y.shape == (2, 14, 400)
    f = np.fft.rfftfreq(400, 1 / 200)
    assert abs(f[np.argmax(np.abs(np.fft.rfft(y[0, 0])))] - 10) < 1.0, "10 Hz must stay at 10 Hz after 128->200 Hz"


def test_scaling():
    x = synth(32)
    for name, check in (("labram", lambda p: 0.02 < p.std() < 0.2), ("cbramod", lambda p: 0.02 < p.std() < 0.2),
                        ("biot", lambda p: np.allclose(np.quantile(np.abs(p), 0.95, axis=-1), 1.0, atol=1e-3))):
        f = A.FM(name, pretrained=False)
        assert check(f.prepare(x)), (name, f.prepare(x).std())
    f = A.FM("reve", pretrained=False)
    f.fit_norm(x)
    p = f.prepare(x)
    assert abs(p.mean()) < 0.05 and 0.9 < p.std() < 1.1 and np.abs(p).max() <= 15 + 1e-6, "REVE: train-fold z-score then clip 15"
    big = x.copy(); big[0, 0, 100] = 1.0  # a 1 V artifact must be clipped, not passed through
    assert np.abs(f.prepare(big)).max() <= 15 + 1e-6
    for name in A.MODELS:  # shared sensitivity scheme
        q = A.FM(name, pretrained=False, scheme="epochz").prepare(x)
        assert np.allclose(q.mean(-1), 0, atol=1e-4) and (np.allclose(q.std(-1), 1, atol=1e-3) or name == "reve")


def test_shapes_and_pretrained_vs_random():
    x = synth(8)
    for name in A.MODELS:
        fp, fr = A.FM(name, True), A.FM(name, False, seed=1)
        fp.fit_norm(x); fr.fit_norm(x)
        mp, flp = fp.embed(x)
        mr, _ = fr.embed(x)
        T, D = EXPECT_TOKENS[name]
        assert mp.shape == (8, D) and flp.shape == (8, T * D), (name, mp.shape, flp.shape)
        assert np.isfinite(mp).all() and np.isfinite(flp).all()
        assert not np.allclose(mp, mr, atol=1e-3), f"{name}: pretrained and random-init embeddings must differ"
        assert np.allclose(mp, A.FM(name, True).__class__(name, True).embed(x)[0], atol=1e-3) if name != "reve" else True
        print(f"  {name}: tokens {T}x{D}, params {A.param_count(name)/1e6:.2f}M, pretrained-vs-random mean|diff| {np.abs(mp-mr).mean():.3f}")


def test_channel_order_matters_for_cbramod():
    x = synth(8)
    f = A.FM("cbramod", True)
    a = f.embed(x)[0]; b = f.embed(x[:, ::-1, :].copy())[0]
    assert not np.allclose(a, b, atol=1e-4), "CBraMod must be sensitive to channel order (so the order must be fixed)"


def test_real_subject():
    sys.path.insert(0, os.path.dirname(__file__))
    from a2b_harder_splits import load_by_subject_then_session
    from stage1_classify_gate2p import FAITHFUL_DIR, get_subject_data, TASKS
    by = load_by_subject_then_session(FAITHFUL_DIR, TASKS["matb"])
    by = {s: by[s] for s in sorted(by)[:1]}
    sd, sf = get_subject_data(by, {"matb_easy": 0, "matb_med": 1, "matb_diff": 2})
    (s, (d, y)), = sd.items()
    assert sf == 128 and d.shape[1:] == (14, 256)
    sel = rng.choice(len(d), 48, replace=False)
    d = d[sel]
    print(f"  real subject {s}: {d.shape}, rms {np.sqrt((d**2).mean())*1e6:.1f} uV")
    for name in A.MODELS:
        f = A.FM(name, True); f.fit_norm(d)
        xp = f.prepare(d)
        m, fl = f.embed(d)
        T, D = EXPECT_TOKENS[name]
        assert np.isfinite(m).all() and m.shape == (48, D) and fl.shape == (48, T * D)
        print(f"  {name}: model-input std {xp.std():.3f}, embedding mean|x| {np.abs(m).mean():.3f}")


def test_gpu_matches_cpu():
    if not torch.cuda.is_available():
        print("  (no GPU: skipped)"); return
    x = synth(64)
    for name in A.MODELS:
        c, g = A.FM(name, True, device="cpu"), A.FM(name, True, device="cuda")
        c.fit_norm(x); g.fit_norm(x)
        mc, fc = c.embed(x); mg, fg = g.embed(x)
        rel = np.abs(mc - mg).max() / (np.abs(mc).max() + 1e-12)
        assert rel < 1e-3 and np.abs(fc - fg).max() / (np.abs(fc).max() + 1e-12) < 1e-3, (name, rel)
        b = A.FM(name, True, device="cuda", precision="bf16"); b.fit_norm(x)
        mb, _ = b.embed(x)
        cos = float(np.mean(np.sum(mc * mb, 1) / (np.linalg.norm(mc, axis=1) * np.linalg.norm(mb, axis=1))))
        print(f"  {name}: cuda fp32 vs cpu max rel diff {rel:.1e}; bf16 vs cpu mean cosine {cos:.4f}")


if __name__ == "__main__":
    for t in (test_resample, test_scaling, test_shapes_and_pretrained_vs_random, test_channel_order_matters_for_cbramod, test_real_subject, test_gpu_matches_cpu):
        print(t.__name__); t()
    print("ALL ADAPTER TESTS PASSED")
