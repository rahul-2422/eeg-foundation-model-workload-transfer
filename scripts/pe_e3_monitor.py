# E3 cost monitor (item 17 a, d). Every 15 minutes: re-projects the F5 total from the measured fit seconds (measured / expected ratio per record, expected from the pilot-time formula of item 17),
# writes reports/phaseE/E3_projection.md, and
#   - if a (model, init) block of F5 is complete and the projected total exceeds 100 GPU-h: writes reports/phaseE/E3_STOP (every worker stops at its next save) and ESCALATION_e3_cost.md;
#   - after the first complete F6 (model, init, seed): projects F6; if it exceeds 40 GPU-h and k is not yet reduced, writes reports/phaseE/e3_ks6.txt = "10,50" (registered rule: k in {0,10,50}).
# GPU-h = sum of per-fit wall-clock seconds over workers (conservative); wall-clock is reported next to it.
import glob, os, pickle, sys, time
import numpy as np
OUT = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseE")
PIL = {"lora": {"labram": 15, "cbramod": 33, "biot": 10, "reve": 42}, "full": {"labram": 15, "cbramod": 32, "biot": 8, "reve": 58}}   # E3_pilot.md, 20-epoch fit seconds
NTRAIN = {"C1": 29, "C2": 34, "C3": 28}
LORA_MS = {"labram": 21.1, "cbramod": 46.7, "biot": 14.8, "reve": 59.3}
MODELS = ["labram", "cbramod", "biot", "reve"]
PER_BLOCK = 310                                                # records per (model, init): (1 + 1 + 29) groups x 2 modes x 5 seeds


def exp_sec(cell, model, mode):                                # expected seconds of one group (5 fits) = pilot seconds x 5.25 x N / 28
    return PIL[mode][model] * 5.25 * NTRAIN[cell] / 28


def load(pat):
    d = {}
    for f in glob.glob(os.path.join(OUT, pat)):
        if "smoke" in f: continue
        try: d.update(pickle.load(open(f, "rb")))
        except Exception: pass
    return d


EXCL = os.path.join(OUT, "e3_timing_exclude.txt")             # groups timed while two GPU workers shared the GPU (each ran about 1.85x slower); their results are valid, their seconds are not used for the projection


def f5_state():
    d = load("e3_f5_*.pkl"); blocks = {}; excl = set(open(EXCL).read().split()) if os.path.exists(EXCL) else set()
    for (cell, model, init, mode, seed, fold), r in d.items():
        b = blocks.setdefault((model, init), dict(n=0, meas=0.0, exp=0.0, f6prep=0.0))
        if f"{cell},{model},{init},{mode},{seed},{fold}" in excl:
            b["n"] += 1; continue
        b["n"] += 1; b["meas"] += r["sec_tune"] + r["sec_refit"] + r["sec_eval"]; b["exp"] += exp_sec(cell, model, mode); b["f6prep"] += r.get("sec_f6prep", 0.0)
    return blocks


def main():
    # expected seconds for the whole F5 (both inits, 5 seeds): per (model, init) block = 5 seeds x (C1 + C2 + 29 x C3) x (lora + full)
    def block_exp(m): return 5 * sum(exp_sec(c, m, md) * (29 if c == "C3" else 1) for c in NTRAIN for md in ("lora", "full"))
    total_exp = sum(2 * block_exp(m) for m in MODELS)
    while True:
        blocks = f5_state(); done_blocks = {k: b for k, b in blocks.items() if b["n"] >= PER_BLOCK}
        meas_all = sum(b["meas"] for b in blocks.values()); exp_all = sum(b["exp"] for b in blocks.values())
        lines = [f"# E3 cost projection (auto, {time.strftime('%F %T')})", "", f"Expected total F5 by the item 17 formula: {total_exp / 3600:.1f} GPU-h (trigger 100). Measured so far: {meas_all / 3600:.2f} worker-hours over {sum(b['n'] for b in blocks.values())} groups.", ""]
        lines += ["| block | groups | measured h | expected h | ratio |", "|---|---|---|---|---|"]
        for (m, i), b in sorted(blocks.items()): lines.append(f"| {m}:{i} | {b['n']}/{PER_BLOCK} | {b['meas'] / 3600:.2f} | {b['exp'] / 3600:.2f} | {b['meas'] / max(b['exp'], 1e-9):.2f} |")
        if blocks and exp_all > 0:
            fi = meas_all / max(exp_all, 1e-9); lines += ["", f"Indicative projection (all completed groups, ratio {fi:.3f}): **{fi * total_exp / 3600:.1f} GPU-h**."]
        stop = None
        if done_blocks:
            fm_, fe = sum(b["meas"] for b in done_blocks.values()), sum(b["exp"] for b in done_blocks.values()); f = fm_ / fe; proj = f * total_exp / 3600
            lines += [f"Formal projection from {len(done_blocks)} complete block(s) (ratio {f:.3f}): **{proj:.1f} GPU-h** against the 100 GPU-h trigger."]
            if proj > 100: stop = f"projected F5 total {proj:.1f} GPU-h exceeds the 100 GPU-h trigger (ratio {f:.3f} from blocks {sorted(done_blocks)})"
        # F6
        d6 = load("e3_f6_*.pkl"); trip = {}
        for (cell, model, init, seed, sub), r in d6.items():
            t = trip.setdefault((model, init, seed), dict(n=0, sec=0.0)); t["n"] += 1; t["sec"] += r["sec_total"]
        complete6 = {k: v for k, v in trip.items() if v["n"] >= 87}
        lines += ["", f"F6: {len(d6)} subject records; complete (model, init, seed) triples: {len(complete6)}."]
        if complete6:
            (m0, i0, s0), t0 = next(iter(sorted(complete6.items())))
            w = sum(2 * 5 * LORA_MS[m] / LORA_MS[m0] for m in MODELS); proj6 = t0["sec"] * w / 3600
            lines.append(f"F6 projection from {m0}:{i0} seed {s0} ({t0['sec'] / 3600:.2f} h, weights by pilot LoRA ms/step): **{proj6:.1f} GPU-h** against the 40 GPU-h budget (k grid now: {open(os.path.join(OUT, 'e3_ks6.txt')).read() if os.path.exists(os.path.join(OUT, 'e3_ks6.txt')) else '5,10,20,50'}).")
            if proj6 > 40 and not os.path.exists(os.path.join(OUT, "e3_ks6.txt")):
                open(os.path.join(OUT, "e3_ks6.txt"), "w").write("10,50"); lines.append("**Registered rule applied: k reduced to {0, 10, 50} for all remaining F6 runs** (item 17 d).")
                open(os.path.join(OUT, "e3_projection.log"), "a").write(f"{time.strftime('%F %T')} F6 projection {proj6:.1f} GPU-h > 40: k reduced to 10,50\n")
        open(os.path.join(OUT, "E3_projection.md"), "w").write("\n".join(lines) + "\n")
        open(os.path.join(OUT, "e3_projection.log"), "a").write(f"{time.strftime('%F %T')} F5 groups {sum(b['n'] for b in blocks.values())} measured {meas_all / 3600:.2f} h" + (f" indicative {fi * total_exp / 3600:.1f} h" if blocks and exp_all > 0 else "") + "\n")
        if stop and not os.path.exists(os.path.join(OUT, "E3_STOP")):
            open(os.path.join(OUT, "E3_STOP"), "w").write(f"{time.strftime('%F %T')} {stop}\n")
            open(os.path.join(OUT, "ESCALATION_e3_cost.md"), "w").write(f"# Escalation: E3 cost trigger ({time.strftime('%F')})\n\n{stop}.\n\nAll workers stop at their next save. Nothing was trimmed. Awaiting my written decision (item 16).\n")
        if "--once" in sys.argv: break
        time.sleep(900)


if __name__ == "__main__":
    main()
