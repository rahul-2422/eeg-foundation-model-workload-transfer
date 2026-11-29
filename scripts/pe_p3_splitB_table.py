# Descriptive table of the P3 secondary split B (frozen probes; PHASE_E_prereg.md Sec. 5): support = session 1 prefix, query = session 2.
# Reads the stored values in reports/phaseE/p3_wB.pkl only: no fits, no tests, no q-values, no MDE readings. Writes reports/phaseE/P3_splitB_table.md.
import os, pickle
import numpy as np

OUT = os.path.join(os.path.dirname(__file__), "..", "reports", "phaseE")
P3 = pickle.load(open(os.path.join(OUT, "p3_wB.pkl"), "rb"))
CELLS = ["C2", "C3", "D1"]
NAME = {"labram": "LaBraM", "cbramod": "CBraMod", "biot": "BIOT", "reve": "REVE"}
INIT = {"pre": "pretrained", "rand": "random-init"}
ARMS = [(c, m, i) for c in CELLS for m in NAME for i in INIT]
VARIANTS = [("adapt", "personal"), ("exch", "exchanged"), ("tonly", "target-only")]


def v(arm, split, k, key="adapt"):
    """Mean over subjects of the per-subject AUC, the three seeds averaged within each subject first."""
    per_subject = np.mean([P3[arm + (s,)][split][k][key] for s in range(3)], axis=0)
    assert len(per_subject) == 29 and not np.isnan(per_subject).any(), (arm, split, k, key)
    return float(per_subject.mean())


def d(arm, split, k, key="adapt"):  # difference from the same arm's k = 0 in the same split
    return v(arm, split, k, key) - v(arm, split, 0)


def names(arms):
    return ", ".join(f"{c} {INIT[i]} {NAME[m]}" for c, m, i in arms)


w = []
a = w.append
a("# P3 secondary split B: frozen-probe label efficiency (support = session 1 prefix, query = session 2)\n")
a("**Access level: A2 for k > 0; A0 for k = 0.**\n")
a("descriptive; secondary split; not a registered comparison\n")
a("Constructs: C2 harmonized extreme, STEW to COG-BCI; C3 MATB graded, 3-class; D1 COG-BCI harmonized extreme. Mean per-subject ROC-AUC over 29 subjects, the three seeds averaged within each subject first. "
  "k = 0 is the population reference scored on the session 2 query. personal = the held-out subject's own support; exchanged = another subject's support; target-only = same objective centred on zero, same k samples. "
  "Source: `p3_wB.pkl`. Script: `scripts/pe_p3_splitB_table.py`.\n")
cols = [f"{label} k={k}" for _, label in VARIANTS for k in (5, 10, 20)]
a("| cell | model | init | k=0 | " + " | ".join(cols) + " |")
a("|---|---|---|" + "---|" * (1 + len(cols)))
for arm in ARMS:
    c, m, i = arm
    a(f"| {c} | {NAME[m]} | {INIT[i]} | {v(arm, 'B', 0):.3f} | " + " | ".join(f"{v(arm, 'B', k, key):.3f}" for key, _ in VARIANTS for k in (5, 10, 20)) + " |")

# ---- comparison paragraph: every number below is computed here; the asserts stop the script if a sentence stops being true
rise = [("C2", "biot", "pre"), ("C2", "biot", "rand"), ("C2", "reve", "pre"), ("D1", "reve", "pre")]
for sp, k in (("A", 20), ("A", 50), ("B", 20)):
    assert set(sorted(ARMS, key=lambda x: -d(x, sp, k))[:4]) == set(rise), (sp, k)
turned = [("D1", "biot", "pre"), ("D1", "labram", "pre")]
drops = [("C2", "labram", "pre"), ("C3", "labram", "pre"), ("D1", "labram", "pre")] + [(c, "biot", i) for c in ("C3", "D1") for i in INIT]
for sp in ("A", "B"):
    assert set(sorted(ARMS, key=lambda x: d(x, sp, 20, "exch"))[:7]) == set(drops), sp
    assert d(("C2", "biot", "pre"), sp, 20, "exch") > 0
below = {sp: sum(d(x, sp, 20, "exch") < 0 for x in ARMS) for sp in ("A", "B")}
gap = lambda arm, sp: v(arm, sp, {"A": 50, "B": 20}[sp], "tonly") - v(arm, sp, {"A": 50, "B": 20}[sp])
trail = {sp: sum(gap(x, sp) < 0 for x in ARMS) for sp in ("A", "B")}
c2biot = [("C2", "biot", "pre"), ("C2", "biot", "rand")]
for sp in ("A", "B"):
    assert [x for x in ARMS if gap(x, sp) >= 0] == c2biot, sp
    assert set(sorted(ARMS, key=lambda x: gap(x, sp))[:2]) <= {("C3", "reve", "pre"), ("D1", "reve", "pre"), ("C3", "cbramod", "pre"), ("D1", "cbramod", "pre")}, sp
reve = [("C3", "reve", "pre"), ("D1", "reve", "pre")]
assert set(sorted(ARMS, key=lambda x: gap(x, "B"))[:2]) == set(reve)
fmt = lambda xs: ", ".join(f"{x:+.3f}" for x in xs)
rng = lambda sp: f"{min(-d(x, sp, 20, 'exch') for x in drops):.3f} to {max(-d(x, sp, 20, 'exch') for x in drops):.3f}"

a("\n## Comparison with the primary split (T4 in `PRE_E3_tables.md`), descriptive only\n")
a("Each split is read against its own k = 0 (split B scores session 2 and stops at k = 20; the primary split scores session 3 and goes to k = 50). "
  f"**Personal adapters:** mostly the same pattern. The four largest rises are in the same arms ({names(rise)}): at k = 20, {fmt(d(x, 'B', 20) for x in rise)} in split B and {fmt(d(x, 'A', 20) for x in rise)} in the primary split. "
  f"Unlike the primary split, {' and '.join(names([x]) for x in turned)} fall below k = 0 ({fmt(d(x, 'B', 20) for x in turned)}; primary {fmt(d(x, 'A', 20) for x in turned)}). "
  f"**Exchanged adapter:** same direction. At k = 20 it is below k = 0 in {below['B']} of 24 arms (primary {below['A']}), with the largest drops again in pretrained LaBraM (all cells) and in BIOT in C3 and D1 ({rng('B')}; primary {rng('A')}); C2 pretrained BIOT stays above k = 0 in both. "
  f"**Target-only at the largest k:** same pattern. It reaches the personal adapter only for BIOT in C2 ({fmt(gap(x, 'B') for x in c2biot)}; primary {fmt(gap(x, 'A') for x in c2biot)}) and is below it in the other {trail['B']} arms. "
  f"For C2 pretrained REVE it is further behind ({gap(('C2', 'reve', 'pre'), 'B'):+.3f}; primary {gap(('C2', 'reve', 'pre'), 'A'):+.3f}).")

open(os.path.join(OUT, "P3_splitB_table.md"), "w").write("\n".join(w) + "\n")
print("P3_splitB_table.md written;", len(ARMS), "rows")
