# Phase E E0 checks (reports/phaseE/PHASE_E_prereg.md Section 10). All must pass; any failure is escalated.
import glob, os, sys, time, warnings
import numpy as np
import torch
from scipy.signal import butter, sosfiltfilt
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
ROOT = os.path.join(os.path.dirname(__file__), "..")
res = {}
lines = []
def pr(s=""): print(s, flush=True); lines.append(s)

def check1():
    import mne; mne.set_log_level("ERROR")
    OURS = ["AF3", "F7", "F3", "FC5", "T7", "P7", "O1", "O2", "P8", "T8", "FC6", "F4", "F8", "AF4"]
    stew = []
    for p in sorted(glob.glob(os.path.join(ROOT, "data", "stew", "raw", "STEW Dataset", "sub*_*.txt"))):
        x = np.loadtxt(p).T; x = x - x.mean(1, keepdims=True)  # assumed microvolts
        stew.append(sosfiltfilt(butter(4, [0.5, 45], btype="band", fs=128, output="sos"), x, axis=1).std(1))
    cog = []
    for sub in sorted(glob.glob(os.path.join(ROOT, "data", "cogbci", "raw", "**", "ses-S1", "eeg"), recursive=True)):
        for stem in ("MATBeasy", "RS_Beg_EO"):
            f = os.path.join(sub, stem + ".set")
            if not os.path.exists(f): continue
            raw = mne.io.read_raw_eeglab(f, preload=True); raw.pick(OURS)
            x = raw.get_data(picks=OURS) * 1e6; x = x - x.mean(1, keepdims=True)
            cog.append(sosfiltfilt(butter(4, [0.5, 45], btype="band", fs=raw.info["sfreq"], output="sos"), x, axis=1).std(1))
    s, c = np.median(stew, 0), np.median(cog, 0); ratio = s / c
    pr("### E0.1 STEW amplitudes in microvolts (per-channel SD after 0.5-45 Hz band-pass, median over recordings)")
    pr(f"STEW: {len(stew)} recordings assumed uV; COG-BCI: {len(cog)} recordings (session 1, MATBeasy + RS_Beg_EO, volts -> uV).")
    pr("| channel | STEW SD (uV) | COG-BCI SD (uV) | ratio |"); pr("|---|---|---|---|")
    for ch, a, b, r in zip(OURS, s, c, ratio): pr(f"| {ch} | {a:.1f} | {b:.1f} | {r:.2f} |")
    med = float(np.median(ratio)); ok = 1 / 3 <= med <= 3
    pr(f"Median ratio STEW/COG-BCI = {med:.2f}; pass criterion [1/3, 3]: **{'PASS' if ok else 'FAIL'}**")
    # post-pipeline epochs for reference
    import epoch_store
    for t, nm in (("T2", "STEW"), ("T3", "COG-BCI")):
        X, *_ = epoch_store.open_task(t); sd = np.asarray(X[::7]).std(axis=(0, 2)) * 1e6
        pr(f"Reference, cleaned epochs ({nm}, volts -> uV), median per-channel SD: {np.median(sd):.1f} uV")
    return ok

def check2():
    import fm_adapter as A
    from safetensors.torch import load_file
    pr("### E0.2 REVE attention-pooling unit test")
    x = np.random.default_rng(0).standard_normal((64, 14, 256)) * 8e-6
    f = A.FM("reve", True); f.fit_norm(x)
    q = load_file(os.path.join(ROOT, "data", "fm_weights", "brain-bzh__reve-base", "model.safetensors"))["cls_query_token"]
    t1 = torch.equal(f.model.cls_query_token.detach().cpu(), q)
    a1, a2 = f.embed_attn(x), f.embed_attn(x); t2 = float(np.abs(a1 - a2).max()) == 0.0
    m, _ = f.embed(x); t3 = not np.allclose(a1, m, atol=1e-3)
    c = A.FM("reve", True, device="cpu"); c.fit_norm(x); rel = float(np.abs(c.embed_attn(x) - a1).max() / np.abs(a1).max()); t4 = rel < 1e-3
    xp = f.prepare(x[:8]); tk = f.tokens(xp); ref = f.model._attention_pooling(tk.reshape(8, 14, 2, 512).to(f.device)).detach().cpu().numpy()
    t5 = float(np.abs(ref - f.embed_attn(x[:8])).max()) < 1e-5
    pr(f"query equals released cls_query_token: {t1}; two passes identical (max diff {float(np.abs(a1-a2).max())}): {t2}; differs from mean pooling: {t3}; CPU vs GPU rel diff {rel:.1e} (< 1e-3): {t4}; equals braindecode _attention_pooling: {t5}")
    ok = all([t1, t2, t3, t4, t5]); pr(f"**{'PASS' if ok else 'FAIL'}**"); return ok

def check3():
    import epoch_store, pe_nets, pe_common as C
    pr("### E0.3 EEGNet smoke test with negative control (D2: STEW rest vs SIMKAP, LOSO, 100-epoch cap, lr 1e-3, 30 epochs)")
    X, y, subj, rec = epoch_store.open_task("T2"); subs = list(np.unique(subj))
    pr(f"EEGNet trainable parameters: {pe_nets.n_params(2)} (Mubaroq's 3.8k net is not matched; no attempt to match)")
    caps = [C.cap_indices(y, subj, h, 0, f) for f, h in enumerate(subs)]
    def run(yy):
        aucs = []
        for f, h in enumerate(subs):
            tr, te = caps[f], np.where(subj == h)[0]
            pp = pe_nets.fit(np.asarray(X[tr]), yy[tr], seed=f)
            aucs.append(C.subject_auc(yy[te], pp(np.asarray(X[te]))[:, 1]))
        return float(np.nanmean(aucs))
    t0 = time.time(); true_auc = run(y); pr(f"true-label mean AUC {true_auc:.3f} ({time.time()-t0:.0f} s)")
    ctrl = [run(C.balanced_flip_labels(y, subj, np.random.default_rng(5000 + r))) for r in range(5)]
    pr(f"balanced-flip control (5 repetitions): {np.round(ctrl, 3).tolist()}, mean {np.mean(ctrl):.3f}")
    ok = true_auc >= 0.70 and abs(np.mean(ctrl) - 0.5) <= 0.05
    pr(f"pass criteria: true AUC >= 0.70 and |control mean - 0.5| <= 0.05: **{'PASS' if ok else 'FAIL'}**"); return ok

def check4():
    import pe_a1
    pr("### E0.4 A1 methods on synthetic data")
    rng = np.random.default_rng(0); ok = True
    X = rng.standard_normal((40, 14, 256)) * (1 + rng.random((14, 1))); y = np.array([0, 1] * 20)
    A = pe_a1.euclidean_alignment(X, y, [0, 1])
    R = np.mean([a @ a.T / a.shape[1] for a in A], axis=0); t1 = np.allclose(R, np.eye(14), atol=1e-6)
    from pyriemann.utils.mean import mean_covariance
    C = pe_a1.covariances(X); Cc = pe_a1.recenter_covariances(C, y, [0, 1]); t2 = np.allclose(mean_covariance(Cc, metric="riemann"), np.eye(14), atol=1e-4)
    def raises(fn):
        try: fn()
        except ValueError: return True
        return False
    t3 = raises(lambda: pe_a1.euclidean_alignment(X, np.zeros(40, int), [0, 1])) and raises(lambda: pe_a1.recenter_covariances(C, np.ones(40, int), [0, 1]))
    t4 = not raises(lambda: pe_a1.euclidean_alignment(X, y, [0, 1]))
    f = torch.randn(64, 8); t5 = float(pe_a1.coral_loss(f, f.clone())) == 0.0 and float(pe_a1.coral_loss(f, 3 * torch.randn(64, 8))) > 0
    z = torch.randn(5, 3, requires_grad=True); pe_a1.grad_reverse(z, 0.7).sum().backward(); t6 = torch.allclose(z.grad, -0.7 * torch.ones_like(z))
    pr(f"EA gives identity mean covariance: {t1}; re-centering gives identity Riemannian mean: {t2}; one-class units are rejected by EA and re-centering: {t3}; all-class unit accepted: {t4}; CORAL zero for identical covariances and positive otherwise: {t5}; DANN reversal flips and scales the gradient by -lambda: {t6}")
    ok = all([t1, t2, t3, t4, t5, t6]); pr(f"**{'PASS' if ok else 'FAIL'}**"); return ok

if __name__ == "__main__":
    which = sys.argv[1:] or ["1", "2", "3", "4"]
    results = {}
    for w in which:
        results[w] = {"1": check1, "2": check2, "3": check3, "4": check4}[w]()
    pr(f"\nE0 summary: {results}")
    open(os.path.join(ROOT, "reports", "phaseE", f"E0_checks_{'_'.join(which)}.md"), "w").write("\n".join(lines))
