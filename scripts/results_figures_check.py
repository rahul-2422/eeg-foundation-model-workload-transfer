# Checks every value in results/figures/data/*.csv against the source tables at the tag results-v1.2, at the precision shown there, plus the anchors of the finalized text.
# Values that no table prints (per-subject AUCs; some calibration points) are recomputed from the stored pickles by a second code path and counted separately.
# Parser and recomputation are written independently of results_figures.py. Exit code 1 on any mismatch or failed anchor.
import csv, datetime, glob, os, pickle, statistics, subprocess, sys, zoneinfo
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); FIG = os.path.join(ROOT, "results", "figures"); TAG = "results-v1.2"; PE = "reports/phaseE/"
FMS = ["labram", "cbramod", "biot", "reve"]


def git(*a): return subprocess.check_output(["git", "-C", ROOT, *a])
def text(p): return open(os.path.join(ROOT, p)).read()
def pkl(*names):
    d = {}
    for n in names: d.update(pickle.loads(open(os.path.join(ROOT, PE + n), "rb").read()))
    return d


def tables(path):
    """[(heading line, header cells, rows)] for every markdown table in the file"""
    out, head, cur = [], "", None
    for line in text(path).splitlines() + [""]:
        if line.startswith("|"):
            cells = [c.strip() for c in line.replace("\\|", "¦").strip().strip("|").split("|")]
            if cur is None: cur = (head, cells, [])
            elif not line.startswith("|---"): cur[2].append(dict(zip(cur[1], cells)))
        else:
            if cur is not None: out.append(cur); cur = None
            if line.startswith("#"): head = line
    return out


def find(path, heading, column=None):
    rows = [r for h, cols, rs in tables(path) if h.startswith(heading) and (column is None or column in cols) for r in rs]
    assert rows, (path, heading)
    return rows


def data(name): return list(csv.DictReader(open(os.path.join(FIG, os.path.dirname(name), "data", os.path.basename(name) + ".csv"))))


results = {}                                              # figure -> [rows checked against a table, rows checked against pickle only, mismatches]
def note(fig, ok, msg, table=True):
    r = results.setdefault(fig, [0, 0, []]); r[0 if table else 1] += 1
    if not ok: r[2].append(msg)


def same(value, shown):
    """value (str) equals the table's string at the table's precision"""
    d = len(shown.split(".")[1]) if "." in shown else 0
    return f"{float(value):.{d}f}" == f"{float(shown):.{d}f}"


# ---------------------------------------------------------------- diagrams: every row quotes its source
skipped = 0
for fig in ("fig1_study_design", "figS2_progression"):
    for r in data(fig):
        if r["source"].startswith("git tag "):                    # verified when the tag objects are present; local dates (America/Los_Angeles)
            ref = subprocess.run(["git", "-C", ROOT, "for-each-ref", "refs/tags/" + r["source"].split()[-1], "--format=%(creatordate:unix)%09%(contents:subject)"], capture_output=True, text=True).stdout.strip()
            if not ref: skipped += 1; continue
            stamp, subject = ref.split("\t")
            local = datetime.datetime.fromtimestamp(int(stamp), zoneinfo.ZoneInfo("America/Los_Angeles")).date().isoformat()
            note(fig, local == r["value"] and r["quote"] == subject, f"{r['item']}: tag date or subject differs"); continue
        if not os.path.exists(os.path.join(ROOT, r["source"])): skipped += 1; continue
        lines = text(r["source"]).splitlines(); hit = [i for i, l in enumerate(lines) if r["quote"] in l]
        ok = bool(hit)
        if ok and fig == "figS2_progression" and r["value"]:
            i = hit[0]; section = next((l for l in lines[i::-1] if l.startswith("## ")), "")
            ok = r["value"] in lines[i] or r["value"] in section
        note(fig, ok, f"{r['item']}: quote or date not found in {r['source']}")

print("diagram rows skipped (cited file or tag not present):", skipped)

# ---------------------------------------------------------------- figure 2
ci = PE + "CI_tables.md"
prim = {r["comparison"]: r for f in ("F1", "F2a", "F2b", "F2c") for r in find(PE + "PRE_E3_tables.md", f"### {f} (")}
cireg = {r["comparison"]: r for f in ("F1", "F2a", "F2b", "F2c") for r in find(ci, f"## {f} (")}
cit = {s: {(r["cell"], r["model"], r["mode"]): r for r in find(ci, f"## {s} (") if r.get("comparison", "vs EEGNet ERM") == "vs EEGNet ERM"} for s in ("T12", "T10")}
t12 = {(r["cell"], r["model"], r["mode"]): r for r in find(PE + "E3_tables.md", "## T12.")}
t10 = {(r["cell"], r["model"]): r for r in find(PE + "E3_tables.md", "## T10.")}
f2 = data("fig2_forest")
for fig_, r in [(n, r) for n in ("fig2_forest",) for r in data(n)]:
    a = r["panel"] == "a"; key = (r["cell"], r["model"], r["mode"])
    if r["status"] == "registered":
        label = f"{r['cell']}: {r['model']} " + ("- EEGNet ERM" if a else "pretrained - random-init")
        c, d, m = cireg[label], prim[label]["mean diff (A - B)"], prim[label]["MDE"]
    else:
        c = cit["T12" if a else "T10"][key]
        if a:
            cell = t12[key]["vs EEGNet ERM (diff, reading)"]; d = cell.split()[0]; m = cell.split("MDE ")[1].rstrip(")")
        else:
            row = list(t10[key[:2]].values()); i = {"frozen": 2, "lora": 4, "full": 6}[r["mode"]]; d, m = row[i].split()[0], None
            line = next(l for l in text(PE + "E3_tables.md").split("## T10.")[1].splitlines() if l.startswith(f"| {r['cell']} | {r['model']} |")); m = line.strip("|").split("|")[i + 1].strip()
    ok = same(r["diff"], d) and same(r["mde"], m) and all(same(r[k], c[v]) for k, v in (("diff", "mean diff (A - B)"), ("mde", "MDE"), ("ci_lower", "95% CI lower"), ("ci_upper", "95% CI upper")))
    note(fig_, ok, f"{r['panel']} {key}")
assert len(f2) == 96 and sum(r["status"] == "registered" for r in f2) == 48

# ---------------------------------------------------------------- figure 3 and its random-init version
t4 = {(r["cell"], r["model"], r["init"]): r for r in find(PE + "PRE_E3_tables.md", "## T4.")}
t11 = {(r["cell"], r["model"], r["init"]): r for r in find(PE + "E3_tables.md", "## T11.")}
p3, f6 = pkl("p3_wB.pkl"), pkl("e3_f6_wA.pkl", "e3_f6_wB.pkl")
for fig in ("fig3_calibration", "figS3_calibration_random_init"):
    rows = data(fig); assert len(rows) == 312
    for r in rows:
        key = (r["cell"], r["model"], r["init"]); k = int(r["k"]); frozen = r["protocol"] == "frozen probe"
        t = (t4 if frozen else t11)[key]
        col = "k=0" if (not frozen and k == 0) else f"{r['series']} k={k}"
        if col in t: note(fig, same(r["mean_auc"], t[col]), f"{key} {col}: {r['mean_auc']} vs {t[col]}")
        else:
            field = {"personal": "adapt" if frozen else "personal", "exchanged": "exch", "target-only": "tonly"}[r["series"]]
            if frozen:
                M = np.array([p3[(*key, s)]["A"][k][field] for s in range(3)]); v = np.nanmean([np.nanmean(M[:, j]) for j in range(M.shape[1])])
            else:
                subs = {x[4] for x in f6 if x[:3] == key}; v = np.nanmean([sum(f6[(*key, s, h)][field][k] for s in range(5)) / 5 for h in subs])
            note(fig, abs(v - float(r["mean_auc"])) < 1e-6, f"{key} {r['protocol']} {r['series']} k={k}", table=False)

# ---------------------------------------------------------------- calibration means table: exactly the plotted points of both calibration figures
cm = list(csv.DictReader(open(os.path.join(ROOT, "results", "tables", "calibration_means.csv"))))
names = {"labram": "LaBraM", "cbramod": "CBraMod", "biot": "BIOT", "reve": "REVE"}
plotted = {(r["cell"], names[r["model"]], "pretrained" if r["init"] == "pre" else "randomly initialized", r["protocol"], r["series"], r["k"]): r["mean_auc"]
           for n in ("fig3_calibration", "figS3_calibration_random_init") for r in data(n)}
assert len(cm) == len(plotted) == 624
for r in cm:
    key = (r["cell"], r["model"], r["initialization"], r["mode"], r["adapter"], r["k"]); frozen = r["mode"] == "frozen probe"; k = int(r["k"])
    model = next(m for m, n in names.items() if n == r["model"]); tkey = (r["cell"], model, "pre" if r["initialization"] == "pretrained" else "rand")
    t = (t4 if frozen else t11)[tkey]; col = "k=0" if (not frozen and k == 0) else f"{r['adapter']} k={k}"
    ok = plotted.get(key) == r["mean_auc"] and r["table_value"] == t.get(col, "") and (same(r["mean_auc"], t[col]) and r["source"].endswith("T4" if frozen else "T11") if col in t else r["source"].endswith(".pkl"))
    if col not in t: ok = ok and any(x[:2] == tkey[:2] for x in pkl(r["source"].split("/")[-1])) if not frozen else ok
    note("calibration_means.csv", ok, f"{key}", table=col in t)

# ---------------------------------------------------------------- figure 4
f4 = data("fig4_fragility"); cl = pkl("classical_wA.pkl"); pa = [r for r in f4 if r["panel"] == "a"]
for r in pa:
    es = [cl[("C1", r["unit"], s)] for s in range(3)]; v = sum(e["auc"][list(e["subjects"]).index(r["subject"])] for e in es) / 3
    note("fig4_fragility", abs(v - float(r["value"])) < 1e-6, f"a {r['unit']} {r['subject']}", table=False)
t0 = {r["method"]: r for r in find(PE + "PRE_E3_tables.md", "## T0.")}
means = {u: np.mean([float(r["value"]) for r in pa if r["unit"] == u]) for u in ("riem", "spectral")}
for u, v in means.items(): note("fig4_fragility", same(v, t0[f"classical: {u}"]["C1"]), f"a mean {u} {v}")
units = {(r["cell"], r["unit"]): r for r in find(PE + "SENSITIVITY_tables.md", "## S-A. Sensitivity", "sensitivity AUC")}
ciu = {(r["cell"], r["unit"]): r for r in find(ci, "## S-A units (")}
pb = [r for r in f4 if r["panel"] == "c"]; assert len(pb) == 16
fam = {r["comparison"]: r for r in find(PE + "SENSITIVITY_tables.md", "### S-A (sensitivity family")}
for r in pb:
    d, m, lo, hi = r["value"].split(";"); key = (r["cell"], r["unit"]); s, c = units[key], ciu[key]
    marg = fam[f"{key[0]}: {key[1]}"]["reading"] != "indistinguishable" and abs(float(d)) < 1.25 * float(m)
    note("fig4_fragility", same(d, s["diff (sens - primary)"]) and same(m, s["MDE"]) and same(lo, c["95% CI lower"]) and same(hi, c["95% CI upper"]) and (r["flag"] == "marginal") == marg, f"c {key}")
sec = {(c, r["unit"]): r for c in ("C1", "C2") for r in find(PE + "SECONDARY_METRICS.md", f"## {c}:")}
pc = [r for r in f4 if r["panel"] == "b"]
for r in pc:
    s = sec[(r["cell"], r["unit"])]; a, b, g = r["value"].split(";")
    note("fig4_fragility", same(a, s["mean AUC"]) and same(b, s["mean balanced accuracy"]) and same(g, s["AUC - bacc gap"]), f"b {r['cell']} {r['unit']}")
note("fig4_fragility", {(r["cell"], r["unit"]) for r in pc} == {k for k, s in sec.items() if float(s["mean AUC"]) >= 0.70}, "b unit set is not exactly the units with AUC >= 0.70")

# ---------------------------------------------------------------- negative controls
s1 = data("figS1_negative_controls")
src = {"registered": (find(PE + "PRE_E3_audit.md", "## A1.", "unit"), "mean", 98),
       "rebalanced": (find(PE + "REBALANCED_control_results.md", "# Rebalanced"), "REBALANCED mean", 16),
       "matched cleaning": (find(PE + "SENSITIVITY_tables.md", "### Balanced-flip controls"), "mean of repetition means", 16)}
for name, (rows, col, n) in src.items():
    T = {(r["cell"], r["unit"]): r[col] for r in rows if "unit" in r and col in r}; mine = [r for r in s1 if r["control_set"] == name]
    assert len(T) == n == len(mine), (name, len(T), len(mine))
    for r in mine: note("figS1_negative_controls", same(r["mean_control_auc"], T[(r["cell"], r["unit"])]), f"{name} {r['cell']} {r['unit']}")

# ---------------------------------------------------------------- anchors
anchors = []
def anchor(name, got, want): anchors.append((name, got, want, got == want))
def one(rows, **kw):
    m = [r for r in rows if all(r[k] == v for k, v in kw.items())]; assert len(m) == 1, (kw, len(m)); return m[0]
def f3(x): return f"{float(x):.3f}"

anchor("C1 Riemannian mean", f3(means["riem"]), "0.418"); anchor("C1 spectral mean", f3(means["spectral"]), "0.799")
riem = [float(r["value"]) for r in pa if r["unit"] == "riem"]
anchor("C1 Riemannian subjects below 0.5", (sum(v < 0.5 for v in riem), len(riem)), (22, 34))
r = one(f2, panel="a", cell="C1", model="reve", mode="full"); anchor("REVE full - EEGNet C1 (diff, MDE)", (r["diff"], r["mde"]), ("+0.098", "0.091"))
r = one(f2, panel="a", cell="C3", model="cbramod", mode="full"); anchor("CBraMod full - EEGNet C3 (diff, CI)", (r["diff"], r["ci_lower"], r["ci_upper"]), ("-0.028", "-0.049", "-0.007"))
for cell, want in (("C1", ("+0.130", "+0.067", "+0.194")), ("C2", ("+0.193", "+0.152", "+0.234"))):
    r = one(f2, panel="b", cell=cell, model="reve", mode="frozen"); anchor(f"REVE pre - rand {cell} (diff, CI)", (r["diff"], r["ci_lower"], r["ci_upper"]), want)
for cell, want in (("C1", "-0.135"), ("C2", "-0.044")): anchor(f"BIOT pre - rand {cell}", one(f2, panel="b", cell=cell, model="biot", mode="frozen")["diff"], want)
cal = data("fig3_calibration")
def pt(proto, model, series, k): return f3(one(cal, protocol=proto, cell="C2", model=model, series=series, k=str(k))["mean_auc"])
anchor("frozen C2 LaBraM k=0, personal 50, exchanged 50", (pt("frozen probe", "labram", "personal", 0), pt("frozen probe", "labram", "personal", 50), pt("frozen probe", "labram", "exchanged", 50)), ("0.691", "0.710", "0.608"))
anchor("frozen C2 REVE k=50 target-only, personal", (pt("frozen probe", "reve", "target-only", 50), pt("frozen probe", "reve", "personal", 50)), ("0.808", "0.817"))
anchor("LoRA C2 BIOT k=50 target-only, personal", (pt("LoRA", "biot", "target-only", 50), pt("LoRA", "biot", "personal", 50)), ("0.722", "0.722"))
anchor("LoRA C2 REVE k=50 target-only, personal", (pt("LoRA", "reve", "target-only", 50), pt("LoRA", "reve", "personal", 50)), ("0.792", "0.790"))
anchor("marginal readings in the matched-cleaning panel (cell, unit, diff, MDE)", [(r["cell"], r["unit"], *r["value"].split(";")[:2]) for r in pb if r["flag"] == "marginal"], [("C1", "classical spectral", "-0.072", "0.061")])
r = one(pc, cell="C1", unit="biot random-init lora fine-tuned (F5)"); anchor("random-init BIOT LoRA C1 (AUC, bacc)", tuple(r["value"].split(";")[:2]), ("0.809", "0.625"))
gaps = [float(r["value"].split(";")[2]) for r in pc]
anchor("AUC >= 0.70 units: n, min, max, median gap", (len(gaps), f3(min(gaps)), f3(max(gaps)), f3(statistics.median(gaps))), (23, "0.061", "0.184", "0.097"))
anchor("negative-control units", sum(r["control_set"] == "registered" for r in s1), 98)
anchor("crossings", sorted((r["cell"], r["unit"], f3(r["mean_control_auc"])) for r in s1 if r["crossing"] == "yes"), [("D2", "cls:csp", "0.469"), ("D2", "cls:spectral", "0.467")])

# ---------------------------------------------------------------- files, captions, read-only check
bad_files = [f"{n}.{e}" for n in results if not n.endswith(".csv") for e in ("pdf", "png") if not os.path.exists(os.path.join(FIG, f"{n}.{e}"))]
caps = open(os.path.join(FIG, "CAPTIONS.md")).read() if os.path.exists(os.path.join(FIG, "CAPTIONS.md")) else None
dashes = None if caps is None else sum(caps.count(c) for c in "–—")
terms = [t for t in ("fine tuned", "fine tuning", "target only", "random weights", "random-init", "random init", "randomly init.") if caps and t in caps.lower()]
for f in glob.glob(os.path.join(FIG, "*.pdf")):
    words = " ".join(subprocess.check_output(["pdftotext", f, "-"]).decode().split()).lower()
    terms += [f"{os.path.basename(f)}: {t}" for t in ("random init", "randomly init.", "random-init") if t in words]

print("| figure | rows checked against a table | rows checked against stored pickles only | mismatches |\n|---|---|---|---|")
for n, (a, b, m) in results.items(): print(f"| {n} | {a} | {b} | {len(m)} |")
for n, (a, b, m) in results.items():
    for x in m: print("MISMATCH", n, x)
print("\nanchors:")
for n, got, want, ok in anchors: print(f"  {'ok  ' if ok else 'FAIL'} {n}: {got}" + ("" if ok else f" (expected {want})"))
print("\nmissing files:", bad_files or "none", "| en/em dashes in captions:", dashes, "| non-paper terms in captions:", terms or "none")
sys.exit(1 if bad_files or dashes or terms or any(m for *_, m in results.values()) or not all(a[3] for a in anchors) else 0)
