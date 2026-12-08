# Check of the paper tables: every value in every results/tables/*.csv against its source, at the source's precision, with its own parser (nothing imported
# from results_tables.py except in the page-fit estimate, which reads the column widths). Exit 1 on any mismatch.
import csv, json, os, re, shutil, subprocess, sys, tempfile
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); sys.path.insert(0, HERE)
import numpy as np

TAG = "results-v1.2"; PE = "reports/phaseE/"; T = os.path.join(ROOT, "results", "tables")
PRE, E3, CI, SENS, PREREG = PE + "PRE_E3_tables.md", PE + "E3_tables.md", PE + "CI_tables.md", PE + "SENSITIVITY_tables.md", PE + "PHASE_E_prereg.md"


def git(*a): return subprocess.check_output(["git", "-C", ROOT, *a]).decode()
def src(path): return open(os.path.join(ROOT, path)).read()
def data(name): return list(csv.DictReader(open(os.path.join(T, name + ".csv"))))


def tables(path):
    """[(heading, [cell lists, header first])]"""
    out, head, block = [], "", []
    for l in src(path).splitlines() + [""]:
        if l.startswith("|"):
            if not l.startswith("|---"): block.append([c.strip() for c in re.split(r"(?<!\\)\|", l.strip())[1:-1]])
            continue
        if block: out.append((head, block)); block = []
        if l.startswith("#"): head = l
    return out


def sect(path, heading, column=None):
    for h, b in tables(path):
        if h.startswith(heading) and (column is None or column in b[0]): return b
    raise KeyError((path, heading, column))


def canon(s):
    s = str(s).lower()
    for a, b in (("randomly initialized", "rand"), ("random-init", "rand"), ("pretrained", "pre"), ("euclidean alignment", "ea"), ("riemannian", "riem"), ("reve-base", "reve"), ("full fine-tuning", "full"),
                 ("(no adaptation)", ""), ("(validation-chosen classical)", ""), ("validation-chosen", ""), ("pipeline", ""), ("classical", ""), ("view", ""), ("erm", ""), ("fine-tuned", ""), ("(f5)", ""),
                 ("frozen probe", ""), ("probe", ""), ("frozen", ""), ("with", ""), ("fm:", ""), ("cls:", ""), ("eegnet:", "eegnet "), ("recenter_", "re-centering "), ("ea_", "ea "), ("6-value fm grid", "6-value grid")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]", "", s)


def strip(v): return re.sub(r"[†‡§]", "", str(v))
RESULT = {}


def note(name, ok, msg=""):
    r = RESULT.setdefault(name, [0, 0, []]); r[0] += 1
    if not ok: r[1] += 1; r[2].append(msg)


def same(name, got, want, what):
    note(name, len(got) == len(want) and all(strip(a) == strip(b) for a, b in zip(got, want)), f"{what}: table {got} source {want}")


def cirows(section):
    b = sect(CI, f"## {section} ("); n = b[0].index("n")
    return {tuple(canon(x) for x in r[:n]): dict(zip(b[0], r)) for r in b[1:]}


def iv(r): return f"[{r['95% CI lower']}, {r['95% CI upper']}]"
CELLS = ["C1", "C2", "C3", "C4", "D1", "D2"]; MODES = {"frozen probe": "frozen", "LoRA": "lora", "full fine-tuning": "full"}

# ---------------------------------------------------------------- main text
d = data("table_cells"); prereg = src(PREREG); sec1 = {r[0].split()[0]: r for r in sect(PREREG, "## 1.")[1:] for r in [[c.replace("**", "") for c in r]]}
subj = {"COG-BCI": "29", "STEW": "34", "ds003838": "65"}
for r in d:
    c = r["cell"]; row = sec1.get(c) or sec1.get("D1,") or sec1["S1-S4"]
    if c.startswith("S"):
        a, b = r["protocol"].split(" to "); ok = r["train"] == f"{subj[a]} ({a})" and r["test"] == f"{subj[b]} ({b})" and r["status"] == "secondary" and r["access"] == "none"
        P2 = dict(re.findall(r'"(S\d)": \("(T\d)", "T\d"\)', src("scripts/pe_cells.py"))); ok = ok and {"T1": "COG-BCI", "T2": "STEW", "T3": "COG-BCI", "T4": "ds003838"}[P2[c]] == a
    elif c in ("C1", "C2"):
        n1, n2 = re.findall(r"train (\d+), test (\d+)", row[3])[0]; ok = r["train"].startswith(n1) and r["test"].startswith(n2) and r["status"] == "primary" and "unlabeled" in r["access"]
    else:
        n = re.findall(r"\d+", sec1["D1,"][3] if c[0] == "D" else row[3]); n = n[1] if c == "D2" else n[0]
        ok = r["test"].startswith(n) and r["train"].endswith(f"of {n}") and r["status"] == ("supporting" if c[0] == "D" else "within-dataset, own family")
    ok = ok and ("unlabeled" in r["access"]) == (c in ("C1", "C2")) and ("labeled target epochs" in r["access"].replace("unlabeled target data", "")) == (c in ("C2", "C3", "D1"))
    ok = ok and ("fine-tuning" in r["ft"]) == (c in ("C1", "C2", "C3")) and ("LoRA calibration" in r["ft"]) == (c in ("C2", "C3", "D1"))
    if c.startswith("S"): ok = ok and r["label"] == "ds003838 memory vs listening on one side, the extreme label of COG-BCI or STEW on the other; construct-mismatched (memory mapped to high, listening to low)"
    note("table_cells", ok, c)
assert "memory-vs-listening mapped to low/high" in prereg and re.search(r'\("T4", "ds003838, memory vs listening", "ds003838", \["listening", "memory"\]\)', open(os.path.join(HERE, "results_tables.py")).read())
for quote in ("**F3** (A1, cells C1 and C2)", "**F5** (fine-tuned vs frozen, A0, only if E3 runs; cells C1, C2, C3)", "**F6** (A2, fine-tuned label efficiency, only if E3 runs; cells C2, C3, D1)", "**P3 for frozen probes (E2, family F4)** on the COG-BCI targets C2, C3, D1"):
    assert quote in prereg

import fm_adapter as A
from safetensors import safe_open
d = data("table_models")
expected = {"LaBraM": ("labram", "0563b6c", "5.8M", "braindecode__labram-pretrained", ["2,500 h", "20 datasets", "1,840 h"]), "CBraMod": ("cbramod", "584cdc4", "4.92M", "braindecode__cbramod-pretrained", ["TUEG", "27,062 h", "9,000 h"]),
            "BIOT": ("biot", "7e9aabf", "3.19M", "braindecode__biot-pretrained-six-datasets-18chs", ["5M MGH", "SHHS", "CHB-MIT, IIIC, TUAB"]), "REVE-Base": ("reve", "dc2a075", "69M", "brain-bzh__reve-base", ["60,000 hours", "92 datasets"])}
if not os.path.isdir(os.path.join(ROOT, "data", "fm_weights")): print("table_models weight checks skipped: data/fm_weights not present")
for r in (d if os.path.isdir(os.path.join(ROOT, "data", "fm_weights")) else []):
    key, rev, params, folder, facts = expected["REVE-Base" if r["model"] == "REVE" else r["model"]]; path = os.path.join(ROOT, "data", "fm_weights", folder)
    meta = open(os.path.join(path, ".cache/huggingface/download/model.safetensors.metadata")).readline()
    with safe_open(os.path.join(path, "model.safetensors"), "np") as f: stored = sum(int(np.prod(f.get_slice(k).get_shape())) for k in f.keys())
    loaded = sum(p.numel() for p in A.build(key, True, 0).parameters())
    count = loaded if key == "biot" else stored                                       # the BIOT file also holds buffers
    shown = float(r["params"].rstrip("†§M")); digits = len(r["params"].rstrip("†§M").partition(".")[2])
    fm = A.FM(key, True, 0, device="cpu"); x = np.zeros((2, 14, 256)) + np.random.default_rng(0).standard_normal((2, 14, 256)) * 1e-5; fm.fit_norm(x); mean, flat = fm.embed(x)
    pool = re.search(r'PRIMARY_POOL = \{(.*?)\}', src("scripts/pe_cells.py"))[1]; pool = json.loads("{" + pool + "}")[key]
    ok = meta.startswith(rev) and f"@ {rev}" in r["weights"] and shown == round(count / 1e6, digits) and r["params"].startswith(params) and r["pooling"] == {"mean": "mean", "flat": "flatten"}[pool]
    ok = ok and int(r["size"].replace(",", "")) == (mean if pool == "mean" else flat).shape[1]
    ok = ok and (key not in ("labram", "cbramod") or r["scaling"] == "signal in units of 100 microvolts") and (key != "cbramod" or r["channels"] == "fixed channel order (headset layout)")
    if key == "reve": ok = ok and r["model"] == "REVE" and r["weights"].startswith("REVE-Base, ") and r["channels"] == "3D electrode coordinates from the released position table"
    if key == "reve": ok = ok and "befa5b5" in r["weights"] and open(os.path.join(ROOT, "data/fm_weights/brain-bzh__reve-positions/.cache/huggingface/download/model.safetensors.metadata")).readline().startswith("befa5b5")
    note("table_models", ok, r["model"] + f" stored {stored} loaded {loaded}")
bib = open(os.path.join(ROOT, "references.bib")).read(); tx = open(os.path.join(T, "table_models.tex")).read(); keys = re.findall(r"\\citep\{(\w+)\}", tx)
note("table_models", keys == ["jiang2024", "wang2025cbramod", "yang2023", "yang2023biotrepo", "elouahidi2025"] and all("{" + k + "," in bib for k in keys), f"citation keys {keys}")

d = data("table_auc_no_target_data"); t0 = sect(PRE, "## T0."); assert len(d) == len(t0) - 2
for r, s in zip(d, t0[1:-1]):
    note("table_auc_no_target_data", "REVE-Base" not in r["method"], "REVE row label")
    note("table_auc_no_target_data", canon(r["method"]).replace("pre", "").replace("rand", "") in canon(s[0]), f"name {r['method']} / {s[0]}"); same("table_auc_no_target_data", [r[c] for c in CELLS], s[1:], s[0])
    for i, c in enumerate(CELLS): note("table_auc_no_target_data", ("‡" in r[c]) == (s[0] == f"classical: {t0[-1][i + 1]}") and ("†" in r[c]) == ("†" in s[i + 1]), f"mark {s[0]} {c}")

d = data("table_fine_tuning"); t9 = {(r[0], r[1], r[2]): r for r in sect(E3, "## T9.")[1:]}; t0r = {r[0]: r for r in t0[1:]}
assert len(d) == 10 and [(r["model"], r["init"]) for r in d[8:]] == [("EEGNet", "-"), ("spectral pipeline", "-")]
for r in d:
    for c in ("C1", "C2", "C3"):
        got = [r[f"{c}_{k}"] for k in ("frozen", "lora", "full")]
        if r["init"] == "-": same("table_fine_tuning", got, [t0r["EEGNet ERM" if r["model"] == "EEGNet" else "classical: spectral"][CELLS.index(c) + 1], "", ""], f"{c} {r['model']}")
        else: same("table_fine_tuning", got, t9[(r["model"].lower(), "pre" if r["init"] == "pretrained" else "rand", c)][3:6], f"{c} {r['model']} {r['init']}")
assert len({(r["model"], r["init"]) for r in d[:8]}) == 8

# ---------------------------------------------------------------- supplement
def plain(s): return s.replace("**", "").replace("`", "").replace("*", "")
d = data("supp_process_events")
SUBS = {"[fine-tuning] pilot bug": "E3/F6 pilot bug", "[pilot study]": "Gate 3P", "[frozen-probe stage] launch": "E1 launch", "[fine-tuning stage] implementation": "E3 implementation", "[fine-tuning] workers": "E3 workers",
        "and [the fine-tuning stage] ran": "and E3 ran", "[LoRA calibration] results": "F6 results", "[LoRA calibration] record": "F6 record", "[LoRA calibration] cost": "F6 cost", "[main-study]": "Phase E", "[the author's] request": "my request", "ds003838 [memory vs listening]": "ds003838 T4"}
files = {"reports/phase5/DEVIATIONS.md", "reports/phaseC/DS003838_EXPLORATORY_montage.md"}     # the only accepted sources
for r in d:
    assert r["source"] in files, r["source"]
    lines = src(r["source"]).splitlines()
    if r["source"] == "reports/phase5/DEVIATIONS.md": units = [plain(l) for l in lines if re.match(rf"\| A\d+ \| {re.escape(r['date'])} \|", l)]
    else: i = next(i for i, l in enumerate(lines) if l.startswith(f"## Addendum ({r['date']})")); units = [plain(" ".join(lines[i:]))]
    frags = []
    for col in ("happened", "effect"):
        s = r[col]
        for a, b in SUBS.items(): s = s.replace(a, b)
        frags += [f.strip() for f in s.split("[...]")]
    note("supp_process_events", any(all(f in u for f in frags) for u in units), f"{r['date']} {r['kind']}: a quoted fragment is not in a source entry of that date")

d = data("supp_families"); body = plain(prereg)
Q = {"[pilot study]": "Gate 3P", "only if [the fine-tuning stage] runs": "only if E3 runs", "if [the fine-tuning stage] runs": "if E3 runs", "[randomly initialized]": "random-init", "[label-efficiency]": "P3"}
for r in d:
    for col in ("kinds", "prediction", "support", "against"):
        s = r[col]
        for a, b in Q.items(): s = s.replace(a, b)
        sec = body[body.index("## 7."):body.index("## 8.")] if col == "kinds" else body[body.index("## 8."):body.index("## 9.")]
        scope = next(l for l in sec.splitlines() if l.strip().startswith(f"- {r['family']} ("))
        note("supp_families", s in scope, f"{r['family']} {col} not verbatim")

d = data("supp_calibration_split2"); b = sect(PE + "P3_splitB_table.md", "#", "personal k=5"); assert len(d) == len(b) - 1
for r, s in zip(d, b[1:]):
    v = list(r.values()); same("supp_calibration_split2", v[:2] + ["random-init" if v[2] == "randomly initialized" else v[2]] + v[3:], s, " ".join(s[:3]))

d = data("supp_input_variants"); b = sect(PRE, "## T6."); assert len(d) == len(b) - 1
for r, s in zip(d, b[1:]): v = list(r.values()); note("supp_input_variants", v[0] == s[0] and canon(v[1]) == s[1] and v[2:] == s[2:], " ".join(s[:2]))
d = data("supp_secondary_cells"); b = sect(PRE, "## T7."); assert len(d) == len(b) - 1
for r, s in zip(d, b[1:]): same("supp_secondary_cells", list(r.values()), s, s[0])

d = data("supp_negative_controls")
a = sect(PE + "PRE_E3_audit.md", "## A1.", "flips (rep 1)")[1:]; rb = sect(PE + "REBALANCED_control_results.md", "#", "REBALANCED mean"); sc = sect(SENS, "###", "crossing")[1:]
s_all = [("registered", r[0], r[1], r[2], r[3]) for r in a] + [("rebalanced", r[0], r[1], r[rb[0].index("REBALANCED mean")], r[rb[0].index("rebalanced rep SD")]) for r in rb[1:]] + [("matched cleaning", r[0], r[1], r[2], r[3]) for r in sc]
assert (len(a), len(rb) - 1, len(sc)) == (98, 16, 16) and len(d) == 130
for r, s in zip(d, s_all):
    note("supp_negative_controls", (r["set"], r["cell"], r["mean"], r["sd"]) == (s[0], s[1], s[3], s[4]) and canon(r["method"]) == canon(s[2]) and r["passed"] == ("no" if s[0] == "registered" and (s[1], s[2]) in (("D2", "cls:csp"), ("D2", "cls:spectral")) else "yes"), f"{s[:3]} {r['method']}")

def scores():
    import pickle
    from scipy.stats import t as tdist
    load = lambda n: pickle.loads(open(os.path.join(ROOT, PE + n), "rb").read())
    e1 = {**load("e1_wA.pkl"), **load("e1_wB.pkl")}; cl = load("classical_wA.pkl")
    fm = lambda c, m: np.mean([e1[(c, m, "pre", s)]["prim"]["auc"] for s in range(3)], 0); ea = np.mean([cl[("C2", "ea_biot", s)]["auc"] for s in range(3)], 0)
    out = {}
    for key, x in ((("F2b", "C4"), fm("C4", "labram") - fm("C4", "biot")), (("F3", "C2"), ea - fm("C2", "biot"))):
        assert not np.isnan(x).any(); out[key] = f"{x.mean() + tdist.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)):+.6f}"
    return out


EXACT = scores()
d = data("supp_registered_readings"); i = 0; rm = src("reports/phase5/RESULTS_MASTER.md").split("## Part 4.")[1].split("## Part 5.")[0]; nm = 0; out = ind = 0
for f in ("F1", "F2a", "F2b", "F2c", "F3", "F4", "F5", "F6"):
    s = sect(E3 if f in ("F5", "F6") else PRE, f"### {f} (")[1:]; c = cirows(f); line = re.search(rf"- \*\*{f}:\*\* (.*)", rm)[1]
    for row in s:
        r = d[i]; i += 1; cell, comp = row[0].split(": ", 1); k = c[(canon(row[0]),)]; marg = f"{row[0]}: diff" in line; nm += marg
        want = iv(k)
        if "‡" in r["ci"]:
            hi = EXACT[(f, cell)]; note("supp_registered_readings", k["95% CI upper"] == "-0.000" and f"{float(hi):+.3f}" == "-0.000", f"{row[0]}: {hi} does not round to the stored -0.000"); want = f"[{k['95% CI lower']}, {hi}]"; print("independent endpoint", f, row[0], hi)
        same("supp_registered_readings", [r["n"], r["diff"], r["ci"], r["mde"], r["p"], r["q"], r["reading"]], [row[1], row[2], want, row[3], row[5], row[6], row[8]], row[0])
        note("supp_registered_readings", r["family"] == f and r["cell"] == cell and canon(r["comparison"]) == canon(comp) and (r["marginal"] == "yes") == marg, f"label {row[0]} / {r['comparison']}")
        if row[8] == "indistinguishable": ind += 1; out += k["95% CI upper"].startswith("-") or (k["95% CI lower"].startswith("+") and k["95% CI lower"] != "+0.000")
assert i == len(d) == 294
note("supp_registered_readings", nm == len(re.findall(r": diff [+-]", rm)), "marginal count")
note("supp_registered_readings", (out, ind) == (32, 162) and f"{out} of the {ind} indistinguishable" in open(os.path.join(T, "supp_registered_readings.tex")).read(), f"interval count {out} of {ind}")
note("supp_registered_readings", [(r["family"], r["cell"]) for r in d if "‡" in r["ci"]] == [("F2b", "C4"), ("F3", "C2")], "the two -0.000 endpoints")

d = data("supp_descriptive_comparisons"); rows = []
c = cirows("T8")
for s in sect(PRE, "## T8.")[1:]: k = c[(canon(s[0]), canon(s[1]))]; rows.append(("named", s[0], s[1], s[2], s[3], iv(k), s[4], s[5]))
c = cirows("T10")
for s in sect(E3, "## T10.")[1:]:
    for mode, j in (("frozen", 2), ("lora", 4), ("full", 6)):
        k = c[(canon(s[0]), canon(s[1]), canon(mode))]; v = s[j].split()[0]; rows.append(("init.", s[0], f"{s[1]} {mode}", k["n"], v, iv(k), s[j + 1], "indistinguishable" if "ind." in s[j] else "A > B" if v[0] == "+" else "A < B"))
c = cirows("T12")
for s in sect(E3, "## T12.")[1:]:
    for j, key in ((4, "vs EEGNet ERM"), (5, "vs spectral view"), (6, None)):
        t = s[j]
        if key is None: view, t = t.split(": ", 1); key = f"vs validation-chosen classical ({view})"
        v, rd, mde = re.match(r"(\S+) \((.*), MDE ([\d.]+)\)", t).groups(); k = c[(canon(s[0]), canon(s[1]), canon(s[2]), canon(key))]
        rows.append(("fine-tuned", s[0], f"{s[1]} {s[2]} {key}", k["n"], v, iv(k), mde, {"ind.": "indistinguishable", "A>B": "A > B", "A<B": "A < B"}[rd]))
assert len(d) == len(rows) == 11 + 36 + 72
for r, s in zip(d, rows):
    same("supp_descriptive_comparisons", [r["set"], r["cell"], r["n"], r["diff"], r["ci"], r["mde"], r["reading"]], [s[0], s[1], s[3], s[4], s[5], s[6], s[7]], s[2])
    note("supp_descriptive_comparisons", canon(r["comparison"]) == canon(s[2]), f"label {r['comparison']} / {s[2]}")

d = data("supp_matched_cleaning"); rows = []
u = sect(SENS, "## S-A. Sensitivity", "sensitivity AUC") if any(h.startswith("## S-A. Sensitivity") and "sensitivity AUC" in b[0] for h, b in tables(SENS)) else next(b for h, b in tables(SENS) if "sensitivity AUC" in b[0])
fam = {r[0]: r for r in sect(SENS, "### S-A (sensitivity family")[1:]}; c = cirows("S-A units")
for s in u[1:]: f = fam[f"{s[0]}: {s[1]}"]; rows.append(("1", s[0], s[1], "matched minus primary", s[2], s[3], s[6], s[4], iv(c[(canon(s[0]), canon(s[1]))]), s[5], f[6], f[8]))
c = cirows("S-A F1-type")
for s in sect(SENS, "### Do the registered F1-type")[1:]:
    comp = s[1].split(" (sens. comparator:")[0]
    for arm, j, a2 in (("primary", 2, "primary"), ("matched", 3, "sensitivity")):
        v, mde, rd = re.match(r"(\S+) \(([\d.]+)\), (.+)", s[j]).groups(); k = c[(canon(s[0]), canon(comp), a2)]; rows.append(("2", s[0], comp, arm, "", "", k["n"], v, iv(k), mde, "", rd))
c = cirows("S-A2")
for s in sect(SENS, "### S-A2.")[1:]:
    cell, comp = s[0].split(": ")
    for arm, a2, j in (("primary", "primary", (2, 3, 4, 5)), ("matched", "sensitivity", (6, 7, 10, 12))):
        rows.append(("3", cell, comp, arm, "", "", s[1], s[j[0]], iv(c[(canon(s[0]), a2)]), s[j[1]], s[j[2]], s[j[3]]))
assert len(d) == len(rows) == 16 + 32 + 32
for r, s in zip(d, rows):
    same("supp_matched_cleaning", [r[k] for k in ("part", "cell", "arm", "primary_auc", "matched_auc", "n", "diff", "ci", "mde", "q", "reading")], [s[i] for i in (0, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11)], f"{s[0]} {s[1]} {s[2]}")
    marg = s[11] in ("A > B", "A < B") and abs(float(s[7])) < 1.25 * float(s[9])
    note("supp_matched_cleaning", canon(r["comparison"]) == canon(s[2]) and (r["marginal"] == "yes") == marg, f"label or marginal {r['comparison']} / {s[2]}")

part5 = src("reports/phase5/RESULTS_MASTER.md").split("## Part 5.")[1]
for h, b in tables(SENS):
    if "sensitivity family" in h or "F1-type" in h or "S-A2" in h:
        for row in b[1:]: note("supp_matched_cleaning", "| " + " | ".join(row) + " |" in part5, f"RESULTS_MASTER Part 5 copy differs: {row[:2]}")
ANCHORS = [(("1", "C1", "spectral", "matched minus primary"), "-0.072", "0.061", "yes"), (("2", "C2", "labram-spectral", "matched"), "+0.073", "0.068", "yes"), (("3", "C2", "labram-spectral", "matched"), "+0.073", "0.068", "yes"),
           (("3", "C1", "biot-spectral", "matched"), "-0.076", "0.070", "yes"), (("3", "C1", "biot-csp", "matched"), "+0.127", "0.116", "yes"), (("3", "C1", "cbramod-csp", "primary"), "-0.099", "0.086", "yes"),
           (("1", "C1", "csp", "matched minus primary"), "-0.124", "0.096", ""), (("3", "C1", "labram-csp", "matched"), "+0.171", "0.134", "")]
def short(x): return re.sub(r"pipeline|probe|frozen|pretrained|validationchosen|[ ,()]", "", x.lower().replace(" - ", "-"))
for (part, cell, comp, arm), diff, mde, flag in ANCHORS:
    m = [r for r in d if (r["part"], r["cell"], r["arm"]) == (part, cell, arm) and r["diff"] == diff and r["mde"] == mde and all(w in r["comparison"].lower() for w in comp.split("-"))]
    got = m[0]["marginal"] if len(m) == 1 else f"{len(m)} rows"
    note("supp_matched_cleaning", got == flag, f"anchor {part} {cell} {comp} {arm}: marginal {got!r}, expected {flag!r}")
    print("anchor", "ok  " if got == flag else "FAIL", f"part {part} {cell} {comp} {arm}: diff {diff}, MDE {mde}, marginal {'yes' if got == 'yes' else 'no'}")
print("marginal rows in supp_matched_cleaning:")
for r in d:
    if r["marginal"]: print("   part", r["part"], r["cell"], r["comparison"], "|", r["arm"], r["diff"], r["mde"], r["reading"])

d = data("supp_lr_grid_extension"); res = sect(SENS, "## S-B.", "groups")[1:]; rd = sect(SENS, "### T12 readings under")[1:]; c = cirows("S-B T12")
for r, s in zip(d[:len(res)], res):
    s = [x.strip("*") for x in s]; same("supp_lr_grid_extension", [r["groups"], r["differs"], r["wins"]], s[2:], s[0]); note("supp_lr_grid_extension", canon(r["model"]) == canon(s[0]) and canon(r["mode"]) == canon(s[1]), "label")
pairs = [(s, j, v, a, b) for s in rd for v, j, a, b in (("EEGNet", 3, "vs EEGNet ERM, registered grid", "vs EEGNet ERM, 6-value grids"), ("spectral pipeline", 5, "vs spectral, registered grid", "vs spectral, 6-value FM grid"))]
assert len(d) == len(res) + len(pairs) and len(rd) == 16
for r, (s, j, v, a, b) in zip(d[len(res):], pairs):
    ka, kb = (c[(canon(s[0]), canon(s[1]), canon(s[2]), canon(x))] for x in (a, b))
    same("supp_lr_grid_extension", [r["cell"], r["versus"], r["d4"], r["ci4"], r["d6"], r["ci6"], r["mde6"], r["changed"]], [s[0], v, s[j], iv(ka), s[j + 1], iv(kb), kb["MDE"], "yes" if s[j].split()[1] != s[j + 1].split()[1] else "no"], f"{s[:3]} {v}")
note("supp_lr_grid_extension", sum(r["changed"] == "yes" for r in d) == 1, "one changed reading")

d = data("supp_secondary_metrics"); rows = [(c, s) for c in CELLS + ["S1", "S2", "S3", "S4"] for s in sect(PE + "SECONDARY_METRICS.md", f"## {c}:")[1:]]; assert len(d) == len(rows)
for r, (c, s) in zip(d, rows):
    same("supp_secondary_metrics", [r["cell"], r["auc"], r["bacc"], r["gap"], r["subjects"]], [c, s[2], s[3], s[4], s[5]], f"{c} {s[0]}")
    note("supp_secondary_metrics", canon(r["unit"].replace(",", "")) == canon(s[0]) and r["access"] == {"A0": "none", "A1": "unlabeled"}[s[1]], f"label {r['unit']} / {s[0]}")

d = data("supp_calibration_means"); long = data("calibration_means"); look = {}
for path, head, proto in ((PRE, "## T4.", "frozen probe"), (E3, "## T11.", "LoRA")):
    b = sect(path, head)
    for s in b[1:]: look[(proto, s[0], s[1], s[2])] = dict(zip(b[0], s))
n = 0
for r in d:
    t = look[(r["mode"], r["cell"], r["model"].lower(), "pre" if r["init"] == "pretrained" else "rand")]
    for k in (0, 5, 10, 20, 50):
        got = r[f"k{k}"]
        if got == "-": continue
        n += 1; col = "k=0" if (r["mode"] == "LoRA" and k == 0) else f"{r['adapter']} k={k}"
        m = [x for x in long if (x["cell"], x["model"], x["mode"], x["adapter"], x["k"], x["initialization"].split()[0]) == (r["cell"], r["model"], r["mode"], r["adapter"], str(k), "pretrained" if r["init"] == "pretrained" else "randomly")]
        ok = len(m) == 1 and (strip(got) == t[col] and "†" not in got if col in t else "†" in got and strip(got) == f"{float(m[0]['mean_auc']):.3f}")
        note("supp_calibration_means", ok, f"{r['cell']} {r['model']} {r['init']} {r['mode']} {r['adapter']} k={k}: {got}")
assert n == len(long) == 624

# ---------------------------------------------------------------- LaTeX structure and page fit (no LaTeX installation: widths measured with the Computer Modern font shipped with matplotlib)
import io, contextlib
import results_tables as PT
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):      # rebuild elsewhere: the check writes nothing in the repository
    S = os.path.join(ROOT, "results", "supplementary_data"); shutil.copy(os.path.join(T, "calibration_means.csv"), tmp); PT.TABLES = tmp; PT.SUPP = os.path.join(tmp, "supp")
    skipped = []
    for f in PT.ALL:
        try: f()
        except FileNotFoundError as e:                       # generators that read data/ (not published)
            if os.path.isdir(os.path.join(ROOT, "data")): raise
            skipped.append(f.__name__)
    PT.supplementary_data()
    note_det = [f for f in os.listdir(T) if f.split(".")[0] not in skipped and open(os.path.join(T, f)).read() != open(os.path.join(tmp, f)).read()]
    note_det += [f for f in os.listdir(S) if open(os.path.join(S, f)).read() != open(os.path.join(PT.SUPP, f)).read()]
# supplementary data against the checked table CSVs: every field of every row
readme = open(os.path.join(S, "README.md")).read()
for name in PT.LONG:
    a = data(name); b = list(csv.DictReader(open(os.path.join(S, name + ".csv")))); assert len(a) == len(b) and f"## {name}.csv" in readme
    for x, y in zip(a, b):
        flat = " ".join(strip(v) for v in x.values()); ok = not any(m in v for v in y.values() for m in "†‡§")
        for k, v in y.items():
            if k.startswith("reading_") and k != "reading_changed": ok = ok and (v == "" or {"indistinguishable": "ind.", "A > B": "A>B", "A < B": "A<B"}[v] in flat)
            elif k not in ("not_established", "k_not_in_earlier_table"): ok = ok and (v == "" or v in flat)
        vals = {strip(v) for v in x.values()}
        ok = ok and all(strip(v) in {"", "-"} | set(y.values()) for kk, v in x.items() if kk not in ("ci", "ci4", "ci6", "d4", "d6"))
        for kk, sfx in (("ci", ""), ("ci4", "_4values"), ("ci6", "_6values")):
            if kk in x and x[kk]: ok = ok and strip(x[kk]) == f"[{y['ci_lower' + sfx]}, {y['ci_upper' + sfx]}]"
        note(name, ok, f"supplementary data row differs: {list(y.values())[:3]}")
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
import matplotlib
FONT = FontProperties(fname=os.path.join(matplotlib.get_data_path(), "fonts", "ttf", "cmr10.ttf"))
SIZE = {"scriptsize": (7, 8.0), "footnotesize": (8, 9.5)}; CM = 72.27 / 2.54; WIDTH, HEIGHT = 17.5 * CM, 23.0 * CM
_w = {}


def width(s, pt):
    s = re.sub(r"[†‡§]", "*", str(s)).replace("×", "x").replace("_", "-") or " "
    if s not in _w: _w[s] = TextPath((0, 0), s.replace("$", "S") + "|", size=10, prop=FONT).get_extents().width - TextPath((0, 0), "|", size=10, prop=FONT).get_extents().width + s.count(" ") * 0.0
    return _w[s] * pt / 10 * 1.03


def nlines(s, w, pt):
    n, line = 1, ""
    for word in str(s).split():
        t = (line + " " + word).strip()
        if width(t, pt) > w and line: n += 1; line = word
        else: line = t
        extra = int(width(line, pt) // w) if width(line, pt) > w else 0; n += extra
        if extra: line = ""
    return n


fit = []
for f in PT.ALL:
    name = f.__name__
    if name in skipped: continue
    L = PT.LAYOUT[name]; pt, base = SIZE[L["size"]]; widths = []
    for key, head, spec in L["cols"]:
        widths.append(spec * CM if not isinstance(spec, str) else max([width(r[key], pt) for r in L["rows"]] + [width(head, pt)]))
    total = sum(widths) + 2 * L["sep"] * (len(widths) - 1)
    rowlines = lambda vals: max(nlines(v, w, pt) if not isinstance(c[2], str) else 1 for v, w, c in zip(vals, widths, L["cols"]))
    h = base * (rowlines([c[1] for c in L["cols"]]) + sum(rowlines([r[c[0]] for c in L["cols"]]) for r in L["rows"])) + 3 * 6 + 2 * 12 + 9.5 * sum(nlines(n, min(total, WIDTH), 8) for n in L["notes"])
    h += 5 * len({r.get("group") for r in L["rows"]}) if "group" in L["rows"][0] else 0
    pages = h / HEIGHT
    fit.append((name, len(L["rows"]), len(L["cols"]), total / CM, h / CM, "yes" if total <= WIDTH and pages <= 1 else ("no: too wide" if total > WIDTH else f"no: about {int(np.ceil(pages))} pages (longtable)")))
    tx = open(os.path.join(T, name + ".tex")).read()
    span = lambda l: len(re.findall(r"(?<!\\)&", l)) + 1 + sum(int(n) - 1 for n in re.findall(r"\\multicolumn\{(\d+)\}", l))
    bad = [l for l in tx.splitlines() if l.endswith(r"\\") and not l.startswith(r"\caption") and span(l) != len(L["cols"])]
    braces = len(re.findall(r"(?<!\\)\{", tx)) - len(re.findall(r"(?<!\\)\}", tx))
    note(name, not bad and braces == 0 and all(ord(ch) < 128 for ch in tx) and tx.count("$") % 2 == 0 and "|" not in tx.replace(r"\textbar", ""), f"LaTeX structure: {len(bad)} rows with wrong column count, brace balance {braces}")
    codes = re.findall(r"\b(?:E[0-9]b?|P[1-5]|T[0-9]{1,2}|S-A2?|S-B|random-init|Gate \w+)\b", re.sub(r"F1, F2, AFz", "", tx))
    note(name, not codes and "---" not in tx and not re.search(r"[A-Za-z0-9] -- ", tx), f"internal codes or dashes: {codes[:5]}")

print("| table | rows | columns | checks | mismatches | est. width (cm) | est. height (cm) | fits one page, 17.5 cm wide (estimate) |\n|---|---|---|---|---|---|---|---|")
for name, nr, nc, w, h, ok in fit:
    c = RESULT[name]; print(f"| {name} | {nr} | {nc} | {c[0]} | {c[1]} | {w:.1f} | {h:.1f} | {ok} |")
for name, c in RESULT.items():
    for m in c[2][:8]: print("  MISMATCH", name, m)
print("not rebuilt without data/:", skipped or "none")
print("committed table files that differ from a fresh rebuild:", note_det or "none")
sys.exit(1 if note_det or any(c[1] for c in RESULT.values()) else 0)
