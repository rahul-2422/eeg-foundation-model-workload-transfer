# Verify that a Phase E stage produced every expected result (exit 0 = complete, 1 = incomplete or any non-converged fit). Used by run_pipeline.sh to stop instead of continuing blindly.
import glob, os, pickle, sys
sys.path.insert(0, os.path.dirname(__file__))
import pe_cells as CE
OUT = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseE")
FMS = ["labram", "cbramod", "biot", "reve"]
A1 = ["ea_riem", "ea_csp", "recenter_riem"] + [f"ea_{m}" for m in FMS]


def load(prefix):
    d = {}
    for f in glob.glob(os.path.join(OUT, prefix + "*.pkl")): d.update(pickle.load(open(f, "rb")))
    return d


def expected(stage):
    if stage == "e1": return {(c, m, i, s) for c in CE.ALL_CELLS for m in FMS for i in ("pre", "rand") for s in range(3)}, "e1_w"
    if stage == "classical":
        k = {(c, m, s) for c in CE.ALL_CELLS for m in ("spectral", "riem", "csp") for s in range(3)}
        return k | {(c, m, s) for c in ("C1", "C2") for m in A1 for s in range(3)}, "classical_"
    if stage == "eegnet":
        return {(c, "erm", s) for c in CE.ALL_CELLS for s in range(3)} | {(c, m, s) for c in ("C1", "C2") for m in ("coral", "dann") for s in range(3)}, "eegnet_"
    if stage == "p3": return {(c, m, i, s) for c in ("C2", "C3", "D1") for m in FMS for i in ("pre", "rand") for s in range(3)}, "p3_"
    if stage in ("controls_fm", "controls_other"):
        fm = {(c, "fm", m) for c in CE.ALL_CELLS for m in FMS}
        oth = {(c, "cls", m) for c in CE.ALL_CELLS for m in ("spectral", "riem", "csp")} | {(c, "cls", m) for c in ("C1", "C2") for m in A1} \
            | {(c, "eegnet", "erm") for c in CE.ALL_CELLS} | {(c, "eegnet", m) for c in ("C1", "C2") for m in ("coral", "dann")}
        return (fm if stage == "controls_fm" else oth), "controls_"
    raise ValueError(stage)


if __name__ == "__main__":
    stage = sys.argv[1]; exp, prefix = expected(stage); d = load(prefix); missing = sorted(exp - set(d))
    bad = [k for k, v in d.items() if isinstance(v, dict) and "_fitlog" in v and v["_fitlog"]["n_nonconverged"] > 0]
    print(f"{stage}: {len(exp) - len(missing)}/{len(exp)} expected results present; non-converged: {len(bad)}")
    if missing: print("  missing (first 8):", missing[:8])
    sys.exit(0 if not missing and not bad else 1)
