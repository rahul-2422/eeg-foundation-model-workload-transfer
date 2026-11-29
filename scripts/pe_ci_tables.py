# 95% paired t intervals for every comparison that already has an MDE (F1-F6, T8, T12, S-A, S-A2, then T10, the S-A unit table,
# the S-A F1-type reading-change table and the S-B T12 reading-change table): mean difference +/- t(0.975, n-1) x SD_d / sqrt(n).
# Computed after the primary results, from stored values only; no fits, no reading changed. The per-subject arrays are exactly those behind each MDE: the existing table
# generators are re-run with every file WRITE blocked and their comparisons captured, so SD_d is shared by interval and MDE. Existing tables are only read.
# Writes reports/phaseE/CI_tables.md, and only if every mean difference and MDE matches its source table to three decimals (exit 1 otherwise).
import builtins, contextlib, io, os, re, runpy, sys
import numpy as np
from scipy.stats import t as tdist

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pe_report as R

E = os.path.join(HERE, "..", "reports", "phaseE")
_open = builtins.open


def _read_only_open(file, mode="r", *a, **k):
    if any(c in mode for c in "wax+"):
        return io.BytesIO() if "b" in mode else io.StringIO()      # the generators' output goes nowhere
    return _open(file, mode, *a, **k)


captured = {}                                                       # family name -> [(label, a, b)]
_family_table = R.family_table


def _capture(name, comps):
    captured[name.split(" ")[0]] = [c for c in comps if c[1] is not None and c[2] is not None]
    return _family_table(name, comps)


def run(script):
    R.family_table = _capture; builtins.open = _read_only_open
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return runpy.run_path(os.path.join(HERE, script), run_name="__main__")
    finally:
        builtins.open = _open; R.family_table = _family_table


g_pre, g_e3, g_sens = run("pe_preE3_tables.py"), run("pe_e3_report.py"), run("pe_sensitivity_report.py")

# ---------------------------------------------------------------- comparisons per section: key -> (a, b)
SECTIONS = {f: {(lab,): (a, b) for lab, a, b in captured[f]} for f in ("F1", "F2a", "F2b", "F2c", "F3", "F4", "F5", "F6", "S-A")}
SECTIONS["T8"] = {(c, lab): (a, b) for c, lab, a, b in g_pre["named"]}
t12 = {}
for c in ("C1", "C2", "C3"):
    vals = {u: float(np.nanmean([np.nanmean(g_e3["CL"][(c, u, s)]["val"]) for s in range(3)])) for u in ("spectral", "riem", "csp")}; bc = max(vals, key=vals.get)
    for m in R.FMS:
        for mode in ("lora", "full"):
            a = g_e3["ft"](c, m, "pre", mode)[0]
            for col, b in (("vs EEGNet ERM", g_e3["net_"](c)), ("vs spectral view", g_e3["cls_"](c, "spectral")), (f"vs validation-chosen classical ({bc})", g_e3["cls_"](c, bc))):
                t12[(c, m, mode, col)] = (a, b)
SECTIONS["T12"] = t12
SECTIONS["S-A2"] = {**{(lab, "primary"): (a, b) for lab, a, b in g_sens["cp"]}, **{(lab, "sensitivity"): (a, b) for lab, a, b in g_sens["cs"]}}

# remaining tables with an MDE or an MDE-based reading (appended after the sections above)
G = g_sens
SECTIONS["T10"] = {(c, m, mode): pair for c in ("C1", "C2", "C3") for m in R.FMS for mode, pair in (
    ("frozen", (g_e3["frozen"](c, m, "pre")[0], g_e3["frozen"](c, m, "rand")[0])),
    ("lora", (g_e3["ft"](c, m, "pre", "lora")[0], g_e3["ft"](c, m, "rand", "lora")[0])),
    ("full", (g_e3["ft"](c, m, "pre", "full")[0], g_e3["ft"](c, m, "rand", "full")[0])))}
SECTIONS["S-A units"] = {tuple(key[0].split(": ", 1)): pair for key, pair in SECTIONS["S-A"].items()}
f1type = {}
for c in ("C1", "C2"):
    labels = None
    for arm, (E1_, EN_, CL_) in (("primary", (G["E1"], G["EN"], G["CL"])), ("sensitivity", (G["E1s"], G["ENs"], G["CLs"]))):
        bc = G["best"](CL_, c); pairs = []
        for m in R.FMS:
            a = G["fmA"](E1_, c, m)[0]; pairs.append((f"{m} - EEGNet ERM", a, G["netA"](EN_, c)[0])); pairs.append((f"{m} - {bc} (validation-chosen)", a, G["clsA"](CL_, c, bc)[0]))
        labels = labels or [p_[0] for p_ in pairs]                    # rows are labelled by the primary arm's comparison
        for lab, (_, a, b) in zip(labels, pairs): f1type[(c, lab, arm)] = (a, b)
SECTIONS["S-A F1-type"] = f1type
sbt12 = {}
for c in ("C1", "C2"):
    net4 = G["netA"](G["EN"], c)[0]; net6 = np.nanmean([G["EN6"][(c, "erm", s)]["auc"] for s in range(3)], 0); spec = G["clsA"](G["CL"], c, "spectral")[0]
    for m in R.FMS:
        for mode in ("lora", "full"):
            a4, a6 = G["sens_auc"][(c, m, "pre", mode)]
            for col, pair in (("vs EEGNet ERM, registered grid", (a4, net4)), ("vs EEGNet ERM, 6-value grids", (a6, net6)), ("vs spectral, registered grid", (a4, spec)), ("vs spectral, 6-value FM grid", (a6, spec))):
                sbt12[(c, m, mode, col)] = pair
SECTIONS["S-B T12"] = sbt12


def interval(a, b):
    d = np.asarray(a - b, dtype=float); d = d[~np.isnan(d)]; n = len(d); half = tdist.ppf(0.975, n - 1) * d.std(ddof=1) / np.sqrt(n)
    return n, float(d.mean()), R.mde(np.asarray(a - b)), float(d.mean() - half), float(d.mean() + half)


# ---------------------------------------------------------------- the existing tables, parsed: key -> (n or None, diff string, MDE string, reading or None)
def read(name):
    return _open(os.path.join(E, name)).read()


def block(text, heading):
    lines = text.splitlines(); i = next(i for i, l in enumerate(lines) if l.startswith(heading)); out = []
    for l in lines[i + 1:]:
        if l.startswith("#"): break
        if l.startswith("|") and not l.startswith("|---"): out.append([c.strip() for c in re.split(r"(?<!\\)\|", l.strip())[1:-1]])
    return out[1:]                                                  # drop the header row


pre, e3, sens = read("PRE_E3_tables.md"), read("E3_tables.md"), read("SENSITIVITY_tables.md")
source = {}
for fam, text in (("F1", pre), ("F2a", pre), ("F2b", pre), ("F2c", pre), ("F3", pre), ("F4", pre), ("F5", e3), ("F6", e3), ("S-A", sens)):
    source[fam] = {(r[0],): (r[1], r[2], r[3], r[8]) for r in block(text, f"### {fam} (")}
source["T8"] = {(r[0], r[1]): (r[2], r[3], r[4], r[5]) for r in block(pre, "## T8.")}
source["T12"] = {}
chosen = {}
for r in block(e3, "## T12."):
    c, m, mode = r[0], r[1], r[2]
    for col, cell in (("vs EEGNet ERM", r[4]), ("vs spectral view", r[5]), (None, r[6])):
        if col is None:
            view, cell = cell.split(": ", 1); col = f"vs validation-chosen classical ({view})"
        mt = re.match(r"([+-][\d.]+) \((.*?), MDE ([\d.]+)\)$", cell)
        source["T12"][(c, m, mode, col)] = (None, mt.group(1), mt.group(3), mt.group(2))
source["S-A2"] = {}
for r in block(sens, "### S-A2."):
    source["S-A2"][(r[0], "primary")] = (r[1], r[2], r[3], r[5]); source["S-A2"][(r[0], "sensitivity")] = (r[1], r[6], r[7], r[12])

source["T10"] = {}
for r in block(e3, "## T10."):
    for mode, i in (("frozen", 2), ("lora", 4), ("full", 6)):
        source["T10"][(r[0], r[1], mode)] = (None, r[i].split()[0], r[i + 1], "ind." if "(ind.)" in r[i] else "A>B" if r[i].startswith("+") else "A<B")
source["S-A units"] = {(r[0], r[1]): (r[6], r[4], r[5], None) for r in block(sens, "## S-A. Sensitivity") if len(r) == 7 and r[0] in ("C1", "C2")}
source["S-A F1-type"] = {}
for r in block(sens, "### Do the registered F1-type readings change?"):
    for arm, cell in (("primary", r[2]), ("sensitivity", r[3])):
        mt = re.match(r"([+-][\d.]+) \(([\d.]+)\), (.+)$", cell)
        source["S-A F1-type"][(r[0], r[1].split(" (sens. comparator:")[0], arm)] = (None, mt.group(1), mt.group(2), mt.group(3))
source["S-B T12"] = {}
for r in block(sens, "### T12 readings under the 6-value grids"):
    for col, i in (("vs EEGNet ERM, registered grid", 3), ("vs EEGNet ERM, 6-value grids", 4), ("vs spectral, registered grid", 5), ("vs spectral, 6-value FM grid", 6)):
        diff, reading = r[i].split()
        source["S-B T12"][(r[0], r[1], r[2], col)] = (None, diff, None, reading)          # this table prints no MDE

# ---------------------------------------------------------------- consistency check, then write
ORDER = ["F1", "F2a", "F2b", "F2c", "F3", "F4", "F5", "F6", "T8", "T12", "S-A", "S-A2", "T10", "S-A units", "S-A F1-type", "S-B T12"]
REGISTERED = ORDER[:8]
checked, bad, rows = 0, [], {}
for s in ORDER:
    for key in sorted(set(source[s]) ^ set(SECTIONS[s])): bad.append(f"{s} {key}: present in only one of the source table and the computation")
    rows[s] = []
    for key, (n_src, diff_src, mde_src, reading) in source[s].items():
        if key not in SECTIONS[s]: continue
        n, d, m, lo, hi = interval(*SECTIONS[s][key]); checked += 1
        wrong_reading = s in ("T10", "S-B T12") and reading != ("ind." if abs(d) < m else "A>B" if d > 0 else "A<B")   # MDE-only readings
        if f"{d:+.3f}" != diff_src or (mde_src is not None and f"{m:.3f}" != mde_src) or (n_src is not None and int(n_src) != n) or wrong_reading:
            bad.append(f"{s} {key}: source n={n_src} diff={diff_src} MDE={mde_src}; computed n={n} diff={d:+.3f} MDE={m:.3f}")
        rows[s].append(dict(key=key, n=n, diff=diff_src, mde=mde_src or f"{m:.3f}", lo=lo, hi=hi, reading=reading))
print(f"consistency check: {checked} rows checked, {len(bad)} mismatches")
for b_ in bad: print("  MISMATCH", b_)
if bad: sys.exit(1)

HEAD = {
    "F1": "Access level: A0. Construct: harmonized extreme, cross-dataset (C1 COG-BCI -> STEW, C2 STEW -> COG-BCI). Source: PRE_E3_tables.md.",
    "F2a": "Access level: A0. Construct: MATB graded 3-class, within-dataset (C3). Source: PRE_E3_tables.md.",
    "F2b": "Access level: A0. Construct: within-task load contrast (memory vs listening), within-dataset (C4). Source: PRE_E3_tables.md.",
    "F2c": "Access level: A0. Construct: harmonized extreme, within-dataset (D1 COG-BCI, D2 STEW). Source: PRE_E3_tables.md.",
    "F3": "Access level: A1 (unlabeled target data) versus the A0 version of the same method. Construct: harmonized extreme, cross-dataset (C1, C2). Source: PRE_E3_tables.md.",
    "F4": "Access level: A2 (k labeled target samples). Constructs: C2 harmonized extreme STEW -> COG-BCI; C3 MATB graded; D1 COG-BCI harmonized extreme. Source: PRE_E3_tables.md.",
    "F5": "Access level: A0. Constructs: C1, C2 harmonized extreme, cross-dataset; C3 MATB graded. Source: E3_tables.md.",
    "F6": "Access level: A2 (k labeled target samples; the k = 0 reference is A0). Constructs: C2 harmonized extreme STEW -> COG-BCI; C3 MATB graded; D1 COG-BCI harmonized extreme. Source: E3_tables.md.",
    "T8": "Access level: A0. Construct: per cell (C1 harmonized extreme cross-dataset; C3 MATB graded; C4 within-task load contrast; D1, D2 harmonized extreme within-dataset). Descriptive. Source: PRE_E3_tables.md.",
    "T12": "Access level: A0 vs A0. Constructs: C1, C2 harmonized extreme, cross-dataset; C3 MATB graded. Descriptive; the source table has no n column (n is the number of subjects paired here). Source: E3_tables.md.",
    "S-A": "Access level: A0. Construct: harmonized extreme, cross-dataset (C1, C2). Sensitivity: EOG-proxy on COG-BCI; A = sensitivity arm, B = primary arm. Source: SENSITIVITY_tables.md.",
    "S-A2": "Access level: A0. Construct: harmonized extreme, cross-dataset (C1, C2). Pretrained frozen FM (A) minus classical view (B), in the primary arm and in the sensitivity arm. Source: SENSITIVITY_tables.md.",
    "T10": "Access level: A0. Constructs: C1, C2 harmonized extreme, cross-dataset; C3 MATB graded. Pretrained (A) minus random-init (B). Descriptive; the source table has no n column. Source: E3_tables.md.",
    "S-A units": "Access level: A0. Construct: harmonized extreme, cross-dataset (C1, C2). Sensitivity arm (A) minus primary arm (B); the same comparisons as S-A, as printed in the unit table. Source: SENSITIVITY_tables.md.",
    "S-A F1-type": "Access level: A0. Construct: harmonized extreme, cross-dataset (C1, C2). Pretrained frozen FM minus EEGNet ERM or the validation-chosen classical view, in each arm. Source: SENSITIVITY_tables.md.",
    "S-B T12": "Access level: A0 vs A0. Construct: harmonized extreme, cross-dataset (C1, C2). Exploratory learning-rate grid sensitivity. The source table prints no MDE: the MDE here is computed, and the check covers the difference and the MDE-only reading. Source: SENSITIVITY_tables.md.",
}
KEYCOLS = {"T10": ["cell", "model", "mode"], "S-A units": ["cell", "unit"], "S-A F1-type": ["cell", "comparison", "arm"], "S-B T12": ["cell", "model", "mode", "comparison"], "T8": ["cell", "comparison"], "T12": ["cell", "model", "mode", "comparison"], "S-A2": ["comparison", "arm"]}
out = ["95% paired t intervals, computed after the primary results from stored per-subject scores; optimistic for the same reason as the MDEs (non-independent scores); no reading changed.",
       "Access level and construct of each section are given under its heading, as in the source tables. Interval = mean difference +/- t(0.975, n - 1) x SD_d / sqrt(n), with SD_d the standard deviation behind that row's MDE.", ""]
for s in ORDER:
    cols = KEYCOLS.get(s, ["comparison"])
    out += [f"## {s} ({len(rows[s])} rows)", HEAD[s], "", "| " + " | ".join(cols) + " | n | mean diff (A - B) | MDE | 95% CI lower | 95% CI upper |", "|" + "---|" * (len(cols) + 5)]
    out += [f"| {' | '.join(r['key'])} | {r['n']} | {r['diff']} | {r['mde']} | {r['lo']:+.3f} | {r['hi']:+.3f} |" for r in rows[s]]
    out.append("")
_open(os.path.join(E, "CI_tables.md"), "w").write("\n".join(out))

# ---------------------------------------------------------------- descriptive summary (registered families only; the reading rule uses the MDE and q, not the interval)
reg = [(s, r) for s in REGISTERED for r in rows[s]]
print(f"registered comparisons: {len(reg)}")
print("five widest registered intervals:")
for s, r in sorted(reg, key=lambda x: x[1]["lo"] - x[1]["hi"])[:5]:
    print(f"  {s} | {r['key'][0]} | n={r['n']} diff {r['diff']} MDE {r['mde']} CI [{r['lo']:+.3f}, {r['hi']:+.3f}] width {r['hi'] - r['lo']:.3f} | {r['reading']}")
directional = [(s, r) for s, r in reg if r["reading"] in ("A > B", "A < B")]
zero_in = [(s, r) for s, r in directional if r["lo"] <= 0 <= r["hi"]]
indist = [(s, r) for s, r in reg if r["reading"] == "indistinguishable"]
zero_out = [(s, r) for s, r in indist if r["lo"] > 0 or r["hi"] < 0]
print(f"'A > B' / 'A < B' readings whose interval includes zero: {len(zero_in)} of {len(directional)}")
for s, r in zero_in: print(f"  {s} | {r['key'][0]} | CI [{r['lo']:+.4f}, {r['hi']:+.4f}]")
print(f"'indistinguishable' readings whose interval excludes zero: {len(zero_out)} of {len(indist)}")
print("  by family:", {s: sum(1 for t_, _ in zero_out if t_ == s) for s in REGISTERED})
