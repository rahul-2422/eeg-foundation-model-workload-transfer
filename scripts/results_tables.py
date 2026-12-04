# Paper tables. Every number is read from a stored file (the commit tagged results-v1.2, except the weight metadata, the weight files and the epoch store
# under data/, which are read only). No fits, no statistics recomputed. Writes results/tables/<name>.{tex,csv}; nothing under reports/ or data/ is written.
# Usage: .venv/bin/python scripts/results_tables.py [function names...]      Check: .venv/bin/python scripts/results_tables_check.py
import csv, os, re, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from results_figures import ROOT, TABLES, PE, FMS, blob, text, table

PRE, E3, CI, SENS = PE + "PRE_E3_tables.md", PE + "E3_tables.md", PE + "CI_tables.md", PE + "SENSITIVITY_tables.md"
PREREG, DEV, RM = PE + "PHASE_E_prereg.md", "reports/phase5/DEVIATIONS.md", "reports/phase5/RESULTS_MASTER.md"
NAME = {"labram": "LaBraM", "cbramod": "CBraMod", "biot": "BIOT", "reve": "REVE"}
CELLS = ["C1", "C2", "C3", "C4", "D1", "D2"]
INIT = {"pre": "pretrained", "rand": "randomly initialized"}
MODE = {"frozen": "frozen probe", "lora": "LoRA", "full": "full fine-tuning"}
FAMILIES = ["F1", "F2a", "F2b", "F2c", "F3", "F4", "F5", "F6"]


def paper(s):
    """a source label in the paper's names"""
    s = s.replace("(F5)", "").replace("fine-tuned", "").replace("random-init", "randomly initialized")
    for a, b in ((r"\brand\b", "randomly initialized"), (r"\bpre\b", "pretrained"), (r"\blora\b", "LoRA"), (r"\bfull\b", "full fine-tuning"), (r"\blabram\b", "LaBraM"),
                 (r"\bcbramod\b", "CBraMod"), (r"\bbiot\b", "BIOT"), (r"\breve\b", "REVE"), (r"\briem\b", "Riemannian"), (r"\bcsp\b", "CSP"), (r"\bclassical (?=spectral|Riemannian|CSP)", ""),
                 (r"\bspectral view\b", "spectral pipeline"), (r"\bEA\b", "Euclidean alignment"), (r"EEGNet ERM", "EEGNet"), (r"\(validation-chosen classical\)|\(validation-chosen\)", "(validation-chosen pipeline)"),
                 (r"validation-chosen classical \((\w+)\)", r"validation-chosen pipeline (\1)"), (r"6-value FM grid", "6-value grid"), (r"\bERM\b", "(no adaptation)")):
        s = re.sub(a, b, s)
    return re.sub(r"  +", " ", s).strip()


def unit(u):
    """control and metric unit names"""
    fixed = {"cls:spectral": "spectral pipeline", "cls:riem": "Riemannian pipeline", "cls:csp": "CSP pipeline", "classical spectral": "spectral pipeline", "classical riem": "Riemannian pipeline",
             "classical csp": "CSP pipeline", "eegnet:erm": "EEGNet", "EEGNet ERM": "EEGNet", "eegnet:coral": "EEGNet with CORAL", "EEGNet CORAL": "EEGNet with CORAL",
             "eegnet:dann": "EEGNet with DANN", "EEGNet DANN": "EEGNet with DANN", "cls:recenter_riem": "re-centering + Riemannian pipeline", "recenter_riem": "re-centering + Riemannian pipeline"}
    if u in fixed: return fixed[u]
    m = re.fullmatch(r"(?:cls:)?ea_(\w+)", u)
    if m: return "Euclidean alignment + " + (NAME[m[1]] + " probe" if m[1] in NAME else paper(m[1]) + " pipeline")
    m = re.fullmatch(r"fm:(\w+)", u)
    if m: return NAME[m[1]] + " frozen probe"
    m = re.fullmatch(r"(\w+) (pretrained|random-init) (frozen probe|lora fine-tuned \(F5\)|full fine-tuned \(F5\))", u)
    if m: return f"{NAME[m[1]]}, {INIT['pre' if m[2] == 'pretrained' else 'rand']}, {MODE[m[3].split()[0]] if m[3] != 'frozen probe' else 'frozen probe'}"
    raise ValueError(u)


def table_with(path, column):
    """rows of the first markdown table in the file whose header holds `column`"""
    block = []
    for l in text(path).splitlines() + [""]:
        if l.startswith("|"):
            if not l.startswith("|---"): block.append([c.strip() for c in re.split(r"(?<!\\)\|", l.strip())[1:-1]])
        else:
            if block and column in block[0]: return [dict(zip(block[0], r)) for r in block[1:]]
            block = []
    raise KeyError(column)


def raw_rows(path, heading):
    """cell lists of the table under `heading` (for tables with repeated column names)"""
    lines = text(path).splitlines(); i = next(i for i, l in enumerate(lines) if l.startswith(heading))
    return [[c.strip() for c in l.strip()[1:-1].split("|")] for l in lines[i:] if re.match(r"\| (C\d) \| \w+ \|", l)][:12]


def ci(section):
    """{key: row} of one CI_tables section; key = the columns before n"""
    out = {}
    for r in table(CI, f"## {section} ("):
        k = tuple(v for c, v in r.items() if c in ("cell", "model", "mode", "comparison", "arm", "unit")); out[k] = r
    return out


def interval(r): return f"[{r['95% CI lower']}, {r['95% CI upper']}]"


# ---------------------------------------------------------------- writer
def tex(s):
    s = str(s)
    rep = {"†": r"$^{\dagger}$", "‡": r"$^{\ddagger}$", "§": r"$^{\S}$", "&": r"\&", "%": r"\%", "#": r"\#", "_": r"\_", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}", "{": r"\{", "}": r"\}",
           "$": r"\$", "->": r"$\to$", ">=": r"$\geq$", "<=": r"$\leq$", "+/-": r"$\pm$", "±": r"$\pm$", "<": r"$<$", ">": r"$>$", "|": r"\textbar{}", "×": r"$\times$"}
    pat = "|".join(re.escape(k) for k in sorted(rep, key=len, reverse=True)) + r"|(?<![A-Za-z0-9.])-(?=\.?\d)"
    return re.sub(pat, lambda m: rep.get(m[0], "$-$"), s)


def write(name, caption, cols, rows, notes, long=False, size="scriptsize", sep=3, group=None):
    """cols: (key, header, 'l' | 'r' | 'c' | width in cm). rows: dicts. group: key whose change draws a thin rule."""
    os.makedirs(TABLES, exist_ok=True); keys = [c[0] for c in cols]
    with open(os.path.join(TABLES, name + ".csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, lineterminator="\n", extrasaction="raise"); w.writeheader(); w.writerows({k: r[k] for k in keys} for r in rows)
    spec = "".join(c[2] if isinstance(c[2], str) else rf">{{\raggedright\arraybackslash}}p{{{c[2]}cm}}" for c in cols)
    head = " & ".join(tex(c[1]) for c in cols) + r" \\"; body = []; last = None
    for r in rows:
        if group and last is not None and r[group] != last: body.append(r"\midrule")
        last = r[group] if group else None; body.append(" & ".join(tex(r[k]) for k in keys) + r" \\")
    items = "\n".join(rf"\item {tex(n)}" for n in notes)
    need = "booktabs, array, " + ("longtable, threeparttablex" if long else "threeparttable")
    out = [f"% generated by scripts/results_tables.py; packages: {need}"]
    if long:
        out += [rf"\begingroup\{size}\setlength{{\tabcolsep}}{{{sep}pt}}", r"\begin{ThreePartTable}", r"\begin{TableNotes}[flushleft]\footnotesize", items, r"\end{TableNotes}",
                rf"\begin{{longtable}}{{@{{}}{spec}@{{}}}}", rf"\caption{{{tex(caption)}}}\label{{tab:{name}}}\\", r"\toprule", head, r"\midrule", r"\endfirsthead",
                r"\toprule", head, r"\midrule", r"\endhead", r"\bottomrule", r"\endfoot", r"\bottomrule", r"\insertTableNotes", r"\endlastfoot", *body, r"\end{longtable}", r"\end{ThreePartTable}", r"\endgroup"]
    else:
        out += [r"\begin{table}[htbp]", r"\centering", r"\begin{threeparttable}", rf"\caption{{{tex(caption)}}}\label{{tab:{name}}}", rf"\{size}\setlength{{\tabcolsep}}{{{sep}pt}}",
                rf"\begin{{tabular}}{{@{{}}{spec}@{{}}}}", r"\toprule", head, r"\midrule", *body, r"\bottomrule", r"\end{tabular}", r"\begin{tablenotes}[flushleft]\footnotesize", items,
                r"\end{tablenotes}", r"\end{threeparttable}", r"\end{table}"]
    open(os.path.join(TABLES, name + ".tex"), "w").write("\n".join(out) + "\n")
    LAYOUT[name] = dict(cols=cols, rows=rows, notes=notes, long=long, size=size, sep=sep)
    print(name, len(rows), "rows,", len(cols), "columns")


LAYOUT = {}


# ---------------------------------------------------------------- main text
def table_cells():
    rest = "extreme label (rest vs demanding task)"
    r = lambda cell, proto, label, train, test, access, ft, status: dict(cell=cell, protocol=proto, label=label, train=train, test=test, access=access, ft=ft, status=status)
    s = "memory vs listening mapped to low and high; construct mismatched"
    rows = [r("C1", "COG-BCI to STEW", rest, "29 (COG-BCI)", "34 (STEW)", "none; unlabeled target data", "fine-tuning", "primary"),
            r("C2", "STEW to COG-BCI", rest, "34 (STEW)", "29 (COG-BCI)", "none; unlabeled target data; labeled target epochs", "fine-tuning; LoRA calibration", "primary"),
            r("C3", "COG-BCI, leave one subject out", "MATB easy, medium, difficult: within-task graded load, 3 classes", "the other subjects of 29", "29, one at a time", "none; labeled target epochs", "fine-tuning; LoRA calibration", "primary‡"),
            r("C4", "ds003838, leave one subject out", "memory vs listening: within-task load contrast", "the other subjects of 65", "65, one at a time", "none", "not run", "primary‡"),
            r("D1", "COG-BCI, leave one subject out", rest, "the other subjects of 29", "29, one at a time", "none; labeled target epochs", "LoRA calibration", "supporting"),
            r("D2", "STEW, leave one subject out", "extreme label: rest vs SIMKAP", "the other subjects of 34", "34, one at a time", "none", "not run", "supporting"),
            r("S1", "ds003838 to COG-BCI", s, "65 (ds003838)", "29 (COG-BCI)", "none", "not run", "secondary"),
            r("S2", "COG-BCI to ds003838", s, "29 (COG-BCI)", "65 (ds003838)", "none", "not run", "secondary"),
            r("S3", "ds003838 to STEW", s, "65 (ds003838)", "34 (STEW)", "none", "not run", "secondary"),
            r("S4", "STEW to ds003838", s, "34 (STEW)", "65 (ds003838)", "none", "not run", "secondary")]
    write("table_cells", "Train and test cells.", [("cell", "Cell", "l"), ("protocol", "Protocol", 2.3), ("label", "Label and construct", 3.3), ("train", "Training subjects", 1.7), ("test", "Test subjects", 1.5),
          ("access", "Target data evaluated", 2.5), ("ft", "Fine-tuning", 1.7), ("status", "Status", "l")], rows,
          ["Extreme label: COG-BCI low is eyes-open rest and high is MATB difficult plus 2-back; STEW is rest vs SIMKAP.",
           "Every cell was evaluated without target data. Unlabeled target data: C1 and C2 only. Labeled target epochs (frozen-probe and LoRA calibration): C2, C3 and D1 only. Fine-tuning (LoRA and full): C1 to C3. LoRA calibration: C2, C3 and D1.",
           "Training subjects contribute at most 100 stratified epochs each; held-out subjects are scored on all their epochs. S1 to S4 are never pooled with the other cells.",
           "‡ The preregistration labels C1 and C2 primary, D1 and D2 supporting and S1 to S4 secondary. C3 and C4 carry no label there; they are listed as primary because the preregistration speaks of C1 to C4 as the cells of the primary comparisons."])


MODELS = {"labram": ("braindecode/labram-pretrained", "braindecode__labram-pretrained", "5.8M", "mean", 200,
                     "masked-code pretraining: predicts vector-quantized codes of masked channel patches", "about 2,500 h from about 20 datasets; about 1,840 h are TUH clinical subsets‡",
                     "electrode names", "volts × 1e4 (0.1 mV)"),
          "cbramod": ("braindecode/cbramod-pretrained", "braindecode__cbramod-pretrained", "4.92M", "flatten", 5600,
                      "masked EEG patch reconstruction", "TUEG clinical archive, 27,062 h cleaned to more than 9,000 h", "fixed channel order (one topographic order)", "volts × 1e4 (microvolts / 100)"),
          "biot": ("braindecode/biot-pretrained-six-datasets-18chs", "braindecode__biot-pretrained-six-datasets-18chs", "3.19M", "mean", 256,
                   "contrastive self-supervised, then supervised on four clinical tasks", "5M MGH resting and 5M SHHS sleep samples; supervised stage on CHB-MIT, IIIC, TUAB, TUEV",
                   "first 14 of the 18 bipolar channel embeddings", "per epoch and channel: divided by the 95th percentile of the absolute value"),
          "reve": ("brain-bzh/reve-base", "brain-bzh__reve-base", "69M", "flatten", 14336,
                   "masked autoencoding", "over 60,000 h from 92 datasets", "3D electrode coordinates (one 10-05 template)", "channel z-score from the training sample, clipped at 15 SD")}


def revision(folder):
    return open(os.path.join(ROOT, "data", "fm_weights", folder, ".cache", "huggingface", "download", "model.safetensors.metadata")).readline().strip()


def table_models():
    rows = []
    for m, (repo, folder, params, pool, dim, obj, data, chans, scale) in MODELS.items():
        rev = revision(folder)[:7]
        if m == "reve": rev += f"; positions brain-bzh/reve-positions {revision('brain-bzh__reve-positions')[:7]}"
        rows.append(dict(model="REVE-Base" if m == "reve" else NAME[m], weights=f"{repo} @ {rev}", params=params + {"cbramod": "†", "labram": "§"}.get(m, ""), objective=obj, data=data + ("§" if m == "labram" else ""),
                         channels=chans, scaling=scale, pooling=pool, size=f"{dim:,}"))
    write("table_models", "Foundation models as used.", [("model", "Model", "l"), ("weights", "Weights (repository @ revision)", 2.7), ("params", "Para-meters", 0.9), ("objective", "Pretraining objective", 2.0),
          ("data", "Pretraining data", 2.4), ("channels", "Channel identification", 1.8), ("scaling", "Input scaling", 1.9), ("pooling", "Primary pooling", 1.1), ("size", "Embed-ding size", "r")], rows,
          ["Input for every model: 2 s epochs of 14 channels, resampled from 128 to 200 Hz. Embedding size is the length of the primary pooled vector.",
           "Parameter counts are those of the released checkpoint (loaded model: LaBraM 5,817,336 after truncation, checkpoint file 5,819,936; CBraMod 4,924,000; BIOT 3,187,202; REVE-Base 69,189,632 in the checkpoint file).",
           "† CBraMod: 4.92M in the released checkpoint; the paper states 4.0M.",
           "‡ Corpus figures for LaBraM as reported in its paper.",
           "§ LaBraM: the model card says the released checkpoint's exact cohort is not confirmed by the authors. Its temporal position table is truncated to a 2 s epoch.",
           "BIOT: the checkpoint's channel embeddings were trained on bipolar montages and none matches the single electrodes used here."], sep=2.5)


def table_auc_no_target_data():
    t0 = table(PRE, "## T0."); chosen = t0[-1]; rows = []
    for r in t0[:-1]:
        m = re.match(r"(\w+) \((pretrained|random-init), primary setting\)", r["method"])
        if m: name = f"{'REVE-Base' if m[1] == 'reve' else NAME[m[1]]}, {INIT['pre' if m[2] == 'pretrained' else 'rand']}"; view = None
        elif r["method"].startswith("classical: "): view = r["method"].split(": ")[1]; name = unit("classical " + view)
        else: name, view = "EEGNet", None
        rows.append(dict(method=name, group="fm" if m else "task", **{c: r[c] + ("‡" if view and chosen[c] == view else "") for c in CELLS}))
    write("table_auc_no_target_data", "Mean per-subject ROC-AUC without target data.", [("method", "Method", "l")] + [(c, c, "r") for c in CELLS], rows,
          ["Seed-averaged per-subject AUC; foundation models as frozen probes with their primary setting. C3 is the macro-averaged one-versus-rest AUC.",
           "C1: COG-BCI to STEW; C2: STEW to COG-BCI (extreme label, cross-dataset). C3: COG-BCI MATB, 3-class. C4: ds003838, memory vs listening. D1: within COG-BCI; D2: within STEW (extreme label).",
           "‡ Classical pipeline chosen for the cell by validation AUC on training subjects only.",
           "† At least one CSP numerical-fallback fit among the seeds (D2: 1 in seed 1, 2 in seed 2)."], size="footnotesize", sep=5, group="group")


def table_fine_tuning():
    t9 = {(r["model"], r["init"], r["cell"]): r for r in table(E3, "## T9.")}; t0 = {r["method"]: r for r in table(PRE, "## T0.")}; t12 = ci("T12"); rows = []
    blank = dict(diff="", lower="", upper="", mde="")
    for c in ("C1", "C2", "C3"):
        for m in FMS:
            for init in ("pre", "rand"):
                r = t9[(m, init, c)]; rows.append(dict(part="a: mean AUC", cell=c, model=NAME[m], init=INIT[init], frozen=r["frozen probe"], lora=r["LoRA"], full=r["full"], **blank))
        for key, name in (("EEGNet ERM", "EEGNet"), ("classical: spectral", "spectral pipeline")):
            rows.append(dict(part="a: mean AUC", cell=c, model=name, init="reference", frozen=t0[key][c], lora="", full="", **blank))
    for c in ("C1", "C2", "C3"):
        for m in FMS:
            for mode in ("lora", "full"):
                r = t12[(c, m, mode, "vs EEGNet ERM")]; flag = "†" if (c, m, mode) == ("C1", "reve", "full") else ""
                rows.append(dict(part="b: minus EEGNet", cell=c, model=NAME[m], init="pretrained, " + MODE[mode], frozen="", lora="", full="", diff=r["mean diff (A - B)"] + flag,
                                 lower=r["95% CI lower"], upper=r["95% CI upper"], mde=r["MDE"]))
    write("table_fine_tuning", "Fine-tuning in C1 to C3: mean per-subject AUC (part a) and fine-tuned foundation model minus EEGNet (part b).",
          [("part", "Part", "l"), ("cell", "Cell", "l"), ("model", "Model", "l"), ("init", "Initialization or mode", "l"), ("frozen", "Frozen probe", "r"), ("lora", "LoRA", "r"), ("full", "Full", "r"),
           ("diff", "Diff.", "r"), ("lower", "95% CI low", "r"), ("upper", "95% CI high", "r"), ("mde", "MDE", "r")], rows,
          ["No target data in any row. Fine-tuned arms use 5 seeds, frozen probes 3. Reference rows give the EEGNet and spectral-pipeline AUC without target data in the Frozen probe column; neither is a probe.",
           "C1: COG-BCI to STEW; C2: STEW to COG-BCI; C3: COG-BCI MATB, 3-class (macro-averaged one-versus-rest AUC).",
           "Part b is descriptive: these comparisons are outside the registered families, are read by the MDE alone and have no multiplicity control. It exists for pretrained models only.",
           "† REVE full fine-tuning in C1 exceeds its MDE by a small margin and is not established."], group="cell", sep=3)


# ---------------------------------------------------------------- supplement
SUBS = [("E3/F6 pilot bug", "[fine-tuning] pilot bug"), ("Gate 3P", "[pilot study]"), ("E1 launch", "[frozen-probe stage] launch"), ("E3 implementation", "[fine-tuning stage] implementation"), ("E3 workers", "[fine-tuning] workers"),
        ("and E3 ran", "and [the fine-tuning stage] ran"), ("F6 results", "[LoRA calibration] results"), ("F6 record", "[LoRA calibration] record"), ("F6 cost", "[LoRA calibration] cost"), ("Phase E", "[main-study]"),
        ("my request", "[the author's] request"), ("ds003838 T4", "ds003838 [memory vs listening]")]
EVENTS = [("2026-10-18", DEV, "Probe solver converged (tol 1e-8) instead of sklearn's default tolerance; one converged L-BFGS probe everywhere",
           "Gate 3P flat-pooling AUCs came from the early-stopped solver (fold AUCs differ by up to 0.06) and are probably conservative; no Phase E claim rests on a Gate 3P flat-pooling number [...] The Gate 3P verdict is not changed."),
          ("2026-10-18", DEV, "First E1 launch discarded and rerun from scratch because it lacked per-fit convergence logs (about 90 cross-dataset runs)", "None on results (set aside, kept)."),
          ("2026-10-22", DEV, "E3/F6 pilot bug: the first LoRA wrapper hid the wrapped layer's weight (LaBraM calls qkv.weight directly); the pipeline reported completion although the pilot failed [...]", "LoRA now uses weight parametrization [...] The failed attempt was not used."),
          ("2026-10-23", DEV, "E3 implementation choices not fixed by the frozen text: LayerNorm + linear head with the Section 4 primary pooling; LoRA on every encoder nn.Linear; balanced class-weighted loss [...] seeds 0 to 4", "Described in the methods draft (not published); F6 results depend on them."),
          ("2026-10-23", DEV, "Two E3 workers shared the GPU for about 10 minutes, each ran 1.85x slower; one was stopped and E3 ran on one worker", "Two groups' timings are excluded from the cost projection; their results are valid."),
          ("2026-10-26/27", DEV, "Pause at my request and a reboot: the paused worker was lost; the chain was relaunched from saved folds. One F6 record's time spans a pause (5,785 s instead of about 70 s)", "No result lost or recomputed; that record's seconds are excluded from F6 cost."),
          ("2026-10-22", "reports/phaseC/DS003838_EXPLORATORY_montage.md", "Spectral view, ds003838 T4 (65 subjects), same epochs: 14 channels 0.5681; 14 channels + Fz, F1, F2, AFz 0.5809 [...] Difference +0.0128 (bootstrap 95% CI +0.0079 to +0.0178; 47 of 65 subjects improved; paired Wilcoxon p = 1.6e-05, descriptive only).",
           "it is not used to rank models, methods or cells.")]


def shown(quote):
    for a, b in SUBS: quote = quote.replace(a, b)
    return quote


def supp_process_events():
    rows = [dict(date=d, kind="exploratory midline-electrode check (ds003838)" if "montage" in src else "implementation choice" if "choices" in what else "implementation defect" if "bug" in what else "solver choice" if "solver" in what else "process event",
                 happened=shown(what), effect=shown(eff), source=os.path.basename(src)) for d, src, what, eff in sorted(EVENTS, key=lambda e: e[0])]
    write("supp_process_events", "Implementation choices and process events.", [("date", "Date", 1.5), ("kind", "Kind", 1.9), ("happened", "What happened (quoted)", 6.4), ("effect", "Effect on results (quoted)", 4.3), ("source", "Source file", 2.0)], rows,
          ["Quoted from the source files, shortened where [...] appears. Other words in square brackets replace internal stage names of the original; formatting marks are dropped."], sep=2.5)


COUNTS = [("T1", "COG-BCI, MATB 3-class", "COG-BCI", ["easy", "medium", "difficult"]), ("T3", "COG-BCI, extreme label", "COG-BCI", ["low (eyes-open rest)", "high (MATB difficult and 2-back)"]),
          ("T2", "STEW, extreme label", "STEW", ["rest", "SIMKAP"]), ("T4", "ds003838, memory vs listening", "ds003838", ["listening", "memory"])]


def supp_epoch_counts():
    rows = []
    for t, name, ds, classes in COUNTS:
        z = np.load(os.path.join(ROOT, "data", "epoch_store", t, "meta.npz")); y = z["y"]; n_subj = len(set(z["subj"].tolist()))
        for i, c in enumerate(classes): rows.append(dict(task=name, cls=c, epochs=f"{int((y == i).sum()):,}", subjects=str(n_subj)))
        rows.append(dict(task=name, cls="all", epochs=f"{len(y):,}", subjects=str(n_subj)))
    write("supp_epoch_counts", "Epochs per dataset and class after cleaning.", [("task", "Dataset and task", "l"), ("cls", "Class", "l"), ("epochs", "Epochs", "r"), ("subjects", "Subjects", "r")], rows,
          ["Epochs are 2 s, 14 channels, 128 Hz. Counts are those of the epoch store used by every model. The two COG-BCI tasks share recordings (MATB difficult is in both), so their epochs are not to be added."],
          size="footnotesize", sep=6, group="task")


FAMILY_CELLS = {"F1": ("C1, C2", "none"), "F2a": ("C3", "none"), "F2b": ("C4", "none"), "F2c": ("D1, D2", "none"), "F3": ("C1, C2", "unlabeled target data, against the same method without"),
                "F4": ("C2, C3, D1", "labeled target epochs"), "F5": ("C1, C2, C3", "none"), "F6": ("C2, C3, D1", "labeled target epochs")}
QSUBS = [("Gate 3P", "[pilot study]"), ("only if E3 runs", "only if [the fine-tuning stage] runs"), ("if E3 runs", "if [the fine-tuning stage] runs"), ("random-init", "[randomly initialized]"), ("P3", "[label-efficiency]")]


def quoted(s):
    s = s.replace("**", "").replace("`", "").replace("*", "").strip()
    for a, b in QSUBS: s = s.replace(a, b)
    return s


def family_quotes():
    lines = text(PREREG).splitlines(); out = {}
    for f in FAMILIES:
        kinds = next(m[1] for l in lines if (m := re.match(rf"\s*- \*\*{f}\*\* \(.*?\): (.*)", l)))
        body = next(m[1] for l in lines if (m := re.match(rf"- \*\*{f} \(.*?\)\.\*\* (.*)", l)))
        pred, rest = body.split("*Support", 1); sup, against = rest.split("*Against", 1)
        out[f] = dict(kinds=kinds, prediction=pred, support=sup.split(":*", 1)[1], against=against.split(":*", 1)[1])
    return out


def supp_families():
    q = family_quotes()
    rows = [dict(family=f, cells=FAMILY_CELLS[f][0], access=FAMILY_CELLS[f][1], **{k: quoted(v) for k, v in q[f].items()}) for f in FAMILIES]
    write("supp_families", "Registered comparison families, predictions and the conditions for and against.",
          [("family", "Family", 0.8), ("cells", "Cells", 0.9), ("access", "Target data", 1.4), ("kinds", "Comparisons and counts (quoted)", 3.9), ("prediction", "Prediction (quoted)", 4.3), ("support", "Support (quoted)", 2.5), ("against", "Against (quoted)", 2.4)], rows,
          ["Quoted from the frozen preregistration: comparisons and counts from its Section 7, predictions and conditions from its Section 8. Words in square brackets replace internal names of the original.",
           "A family holds one access level and one construct; Benjamini-Hochberg correction is applied within it. Support and against refer to the question whether pretrained models match or exceed task-specific methods with less target supervision."], long=True, sep=2)


def supp_calibration_split2():
    src = table_with(PE + "P3_splitB_table.md", "personal k=5")
    keys = [k for k in src[0] if k not in ("cell", "model", "init")]
    rows = [dict(cell=r["cell"], model=r["model"], init="pretrained" if r["init"] == "pretrained" else "random", **{k: r[k] for k in keys}) for r in src]
    short = {"personal": "pers.", "exchanged": "exch.", "target-only": "target-only"}
    write("supp_calibration_split2", "Frozen-probe calibration on the secondary split (support from session 1, query session 2).",
          [("cell", "Cell", "l"), ("model", "Model", "l"), ("init", "Init.", "l")] + [(k, k if k == "k=0" else f"{short[k.split()[0]]} {k.split()[1][2:]}", "r") for k in keys], rows,
          ["Descriptive; secondary split; not a registered comparison. Mean per-subject ROC-AUC over 29 subjects, three seeds averaged within each subject first.",
           "Column heads: adapter type and k, the labeled epochs per class. pers.: the held-out subject's own support; exch.: another subject's support; target-only: a new head on the same k epochs. k=0 uses no target labels. Init. random means randomly initialized.",
           "C2: STEW to COG-BCI; C3: COG-BCI MATB, 3-class; D1: within COG-BCI."], sep=2, group="cell")


def supp_input_variants():
    rows = [dict(cell=r["cell"], model="REVE-Base" if r["model"] == "reve" else NAME[r["model"]], primary=r["primary"], alt=r["alternative pooling"], z=r["per-epoch z-score"], attn=r["REVE attention pooling"]) for r in table(PRE, "## T6.")]
    write("supp_input_variants", "Pooling and normalization variants of the frozen probes (pretrained models, no target data).",
          [("cell", "Cell", "l"), ("model", "Model", "l"), ("primary", "Primary", "r"), ("alt", "Alternative pooling", "r"), ("z", "Per-epoch z-score", "r"), ("attn", "REVE attention pooling", "r")], rows,
          ["Descriptive. Mean AUC; the probe setting chosen for the primary configuration is reused. Primary pooling: mean for LaBraM and BIOT, flatten for CBraMod and REVE-Base; the alternative is the other of the two. A dash means not applicable."], size="footnotesize", sep=5, group="cell")


def supp_secondary_cells():
    cols = [("cell", "Cell", "l")] + [(k, n, "r") for k, n in (("labram", "LaBraM"), ("cbramod", "CBraMod"), ("biot", "BIOT"), ("reve", "REVE-Base"), ("spectral", "Spectral"), ("riem", "Riemannian"), ("csp", "CSP"), ("EEGNet ERM", "EEGNet"))]
    write("supp_secondary_cells", "Secondary cross-dataset cells (construct mismatched).", cols, table(PRE, "## T7."),
          ["Memory vs listening is mapped to low and high load, so the label does not measure the same construct on both sides. Descriptive; never pooled with the other cells; no target data.",
           "S1: ds003838 to COG-BCI; S2: COG-BCI to ds003838; S3: ds003838 to STEW; S4: STEW to ds003838. Foundation models are pretrained frozen probes."], size="footnotesize", sep=5)


def supp_negative_controls():
    rows = []
    ok = lambda mean: "yes" if round(abs(float(mean) - 0.5), 4) <= 0.03 else "no"
    for r in table_with(PE + "PRE_E3_audit.md", "flips (rep 1)"):
        rows.append(dict(set="registered", cell=r["cell"], method=unit(r["unit"]), mean=r["mean"], sd=r["rep SD"], passed=ok(r["mean"])))
    for r in table_with(PE + "REBALANCED_control_results.md", "REBALANCED mean"):
        rows.append(dict(set="rebalanced", cell=r["cell"], method=unit(r["unit"]), mean=r["REBALANCED mean"], sd=r["rebalanced rep SD"], passed=ok(r["REBALANCED mean"])))
    for r in table_with(SENS, "crossing"):
        rows.append(dict(set="matched cleaning", cell=r["cell"], method=unit(r["unit"]), mean=r["mean of repetition means"], sd=r["repetition SD"], passed="no" if r["crossing"] else "yes"))
    write("supp_negative_controls", "Negative controls with scrambled labels.", [("set", "Control set", "l"), ("cell", "Cell", "l"), ("method", "Method", "l"), ("mean", "Mean control AUC", "r"), ("sd", "Repetition SD", "r"), ("passed", "Pass", "c")], rows,
          ["Pass: mean of the repetition means within 0.5 +/- 0.03. Registered: 98 units fixed in advance (2 do not pass). Rebalanced: 16 units added after those crossings, supplementary. Matched cleaning: 16 units of the sensitivity analysis. Descriptive; no p-values."],
          long=True, size="footnotesize", sep=5, group="set")


def marginal_labels():
    out = {}
    for l in text(RM).split("## Part 4.")[1].split("## Part 5.")[0].splitlines():
        m = re.match(r"\s*- \*\*(F\w+):\*\* (.*)", l)
        if m: out[m[1]] = set() if m[2] == "none" else {re.match(r"(.*?): diff", x)[1] for x in m[2].split("; ")}
    return out


def supp_registered_readings():
    marg = marginal_labels(); rows = []; seen = {f: set() for f in FAMILIES}
    for f in FAMILIES:
        civ = ci(f)
        for r in table(E3 if f in ("F5", "F6") else PRE, f"### {f} ("):
            lab = r["comparison"]; c = civ[(lab,)]; cell, comp = lab.split(": ", 1); m = lab in marg[f]
            if m: seen[f].add(lab)
            neg0 = "‡" if "-0.000" in (c["95% CI lower"], c["95% CI upper"]) and r["mean diff (A - B)"] != "-0.000" else ""
            rows.append(dict(family=f, cell=cell, comparison=paper(comp), n=r["n"], diff=r["mean diff (A - B)"], ci=interval(c) + neg0, mde=r["MDE"], p=r["p"], q=r["q (BH)"], reading=r["reading"], marginal="yes" if m else ""))
    assert seen == marg, "a marginal label of RESULTS_MASTER Part 4 was not matched"
    ind = [(r, ci(r["family"])) for r in rows if r["reading"] == "indistinguishable"]
    def excludes(r):
        lo, hi = r["ci"].rstrip("‡")[1:-1].split(", ")                       # printed sign counts: -0.000 is below zero
        return (not lo.startswith("-") and float(lo) > 0) or hi.startswith("-")
    n_out = sum(excludes(r) for r, _ in ind)
    write("supp_registered_readings", "Every registered comparison (families F1 to F6).",
          [("family", "Family", "l"), ("cell", "Cell", "l"), ("comparison", "Comparison (A minus B)", 4.6), ("n", "n", "r"), ("diff", "Mean diff.", "r"), ("ci", "95% interval", "l"), ("mde", "MDE", "r"), ("p", "p", "r"), ("q", "q", "r"), ("reading", "Reading", "l"), ("marginal", "Marg.", "c")], rows,
          ["Reading: A > B or A < B needs |difference| >= MDE and Benjamini-Hochberg q < 0.05 within the family; otherwise indistinguishable. p: paired Wilcoxon signed-rank test.",
           "Marg.: marginal reading, a registered A > B or A < B whose |difference| is within 25% above its MDE (a screening aid, not a registered rule).",
           "95% paired t intervals were computed after the primary results from scores that are not independent, so they are likely too narrow; they do not enter the reading.",
           "‡ The upper endpoint is negative and rounds to zero: it is stored as -0.000 and no further digits are stored.",
           f"{n_out} of the {len(ind)} indistinguishable readings have an interval that excludes zero (by the printed sign)."], long=True, sep=2, group="family")


def supp_descriptive_comparisons():
    rows = []
    t8 = ci("T8")
    for r in table(PRE, "## T8."):
        c = t8[(r["cell"], r["comparison"])]; rows.append(dict(set="frozen probe vs named pipeline", cell=r["cell"], comparison=paper(r["comparison"]), n=r["n"], diff=r["mean diff (A - B)"], ci=interval(c), mde=r["MDE"], reading=r["reading"]))
    t10 = ci("T10")
    for raw in raw_rows(E3, "## T10."):                                     # cell, model, frozen gap, MDE, LoRA gap, MDE, full gap, MDE
        r = dict(cell=raw[0], model=raw[1])
        for mode, i in (("frozen", 2), ("lora", 4), ("full", 6)):
            c = t10[(r["cell"], r["model"], mode)]; d = raw[i].split()[0]
            reading = "indistinguishable" if "(ind.)" in raw[i] else "A > B" if d.startswith("+") else "A < B"
            rows.append(dict(set="pretrained minus randomly initialized", cell=r["cell"], comparison=f"{NAME[r['model']]}, {MODE[mode]}", n=c["n"], diff=d, ci=interval(c), mde=raw[i + 1], reading=reading))
    t12 = ci("T12")
    for r in table(E3, "## T12."):
        for key, col in (("vs EEGNet ERM", "vs EEGNet ERM (diff, reading)"), ("vs spectral view", "vs spectral view (diff, reading)"), (None, "vs validation-chosen classical (view, diff, reading)")):
            cell_text = r[col]
            if key is None: view, cell_text = cell_text.split(": ", 1); key = f"vs validation-chosen classical ({view})"
            d, reading, mde = re.match(r"([+-][\d.]+) \((.*?), MDE ([\d.]+)\)", cell_text).groups(); c = t12[(r["cell"], r["model"], r["mode"], key)]
            flag = "†" if (r["cell"], r["model"], r["mode"], key) == ("C1", "reve", "full", "vs EEGNet ERM") else ""
            rows.append(dict(set="fine-tuned vs task-specific method", cell=r["cell"], comparison=f"{NAME[r['model']]}, {MODE[r['mode']]} {paper(key)}", n=c["n"], diff=d, ci=interval(c), mde=mde,
                             reading={"ind.": "indistinguishable", "A>B": "A > B", "A<B": "A < B"}[reading] + flag))
    names = {"frozen probe vs named pipeline": "named", "pretrained minus randomly initialized": "init.", "fine-tuned vs task-specific method": "fine-tuned"}
    for r in rows: r["set"] = names[r["set"]]
    write("supp_descriptive_comparisons", "Descriptive paired comparisons, read by the MDE alone.",
          [("set", "Set", "l"), ("cell", "Cell", "l"), ("comparison", "Comparison (A minus B)", 6.2), ("n", "n", "r"), ("diff", "Mean diff.", "r"), ("ci", "95% interval", "l"), ("mde", "MDE", "r"), ("reading", "Reading", "l")], rows,
          ["Outside the registered families: no p-values and no multiplicity control; indistinguishable where |difference| < MDE.",
           "named: frozen probes against pipelines named in the predictions that were not the validation-chosen one (no target data). init.: pretrained minus randomly initialized model. fine-tuned: fine-tuned pretrained model against EEGNet, the spectral pipeline and the validation-chosen pipeline.",
           "For the init. and fine-tuned sets, n is taken from the interval table; their source tables have no n column.",
           "† REVE full fine-tuning vs EEGNet in C1: not established."], long=True, sep=2.5, group="set")


def supp_matched_cleaning():
    rows = []
    def add(part, cell, comp, arm, n, diff, civ, mde, q, reading, primary="", marginal=None, a="", b=""):
        if marginal is None: marginal = "yes" if reading.startswith("A ") and abs(float(diff)) < 1.25 * float(mde) else ""
        rows.append(dict(part=part, cell=cell, comparison=comp, arm=arm, primary_auc=a, matched_auc=b, n=n, diff=diff, ci=interval(civ), mde=mde, q=q, reading=reading, marginal=marginal))
    fam = {r["comparison"]: r for r in table(SENS, "### S-A (sensitivity family")}; cu = ci("S-A units")
    for r in table_with(SENS, "sensitivity AUC"):
        f = fam[f"{r['cell']}: {r['unit']}"]
        add("1", r["cell"], paper(r["unit"]), "matched minus primary", r["n subjects"], r["diff (sens - primary)"], cu[(r["cell"], r["unit"])], r["MDE"], f["q (BH)"], f["reading"], a=r["primary AUC"], b=r["sensitivity AUC"])
    ct = ci("S-A F1-type")
    for r in table(SENS, "### Do the registered F1-type readings change?"):
        comp = r["comparison"].split(" (sens. comparator:")[0]
        for arm, col in (("primary", "primary: diff (MDE), reading"), ("matched", "sensitivity: diff (MDE), reading")):
            d, mde, reading = re.match(r"([+-][\d.]+) \(([\d.]+)\), (.+)", r[col]).groups(); c = ct[(r["cell"], comp, "primary" if arm == "primary" else "sensitivity")]
            add("2", r["cell"], paper(comp), arm, c["n"], d, c, mde, "", reading)
    c2 = ci("S-A2")
    for r in table(SENS, "### S-A2."):
        lab = r["comparison (A = FM, B = classical view)"]; cell, comp = lab.split(": ", 1)
        for arm, src, d, mde, q, reading in (("primary", "primary", "primary: diff", "primary MDE", "primary q", "primary reading"), ("matched", "sensitivity", "sensitivity: diff", "sensitivity MDE", "q (BH)", "sensitivity reading")):
            c = c2[(lab, src)]; add("3", cell, paper(comp), arm, r["n"], r[d], c, r[mde], r[q], r[reading])
    write("supp_matched_cleaning", "Sensitivity analysis: COG-BCI cleaned in the same way as STEW (C1 and C2, no target data).",
          [("part", "Part", "c"), ("cell", "Cell", "l"), ("comparison", "Method or comparison", 3.4), ("arm", "Arm", 1.3), ("primary_auc", "Primary AUC", "r"), ("matched_auc", "Matched AUC", "r"), ("n", "n", "r"), ("diff", "Diff.", "r"), ("ci", "95% interval", "l"), ("mde", "MDE", "r"), ("q", "q", "r"), ("reading", "Reading", "l"), ("marginal", "Marg.", "c")], rows,
          ["Part 1: change of each method (matched minus primary cleaning; A is the matched arm). Part 2: registered comparisons of frozen probes with EEGNet and the validation-chosen pipeline, read again in each arm. Part 3: added family, frozen probes against the spectral and CSP pipelines, 16 comparisons per arm.",
           "Exploratory in the sense that it cannot change a registered reading. Matched: COG-BCI cleaned with the STEW method; primary: the cleaning of the main analysis.",
           "A > B or A < B needs |difference| >= MDE and q < 0.05 within the 16-comparison set. Part 2 has no stored q. Intervals were computed after the primary results and are likely too narrow.",
           "Marg.: an A > B or A < B reading with |difference| below 1.25 times its MDE (the screening aid used for the registered readings, applied here to the printed values)."], long=True, sep=1.8, group="part")


def supp_lr_grid_extension():
    rows = []; blank = dict(groups="", differs="", wins="", cell="", versus="", d4="", d6="", ci4="", ci6="", mde6="", changed="")
    for r in table_with(SENS, "best of 6 differs from the registered choice"):
        model = "all" if "all" in r["model"] else NAME[r["model"]]
        rows.append({**blank, "part": "reselection", "model": model, "mode": MODE.get(r["mode"], ""), "groups": r["groups"].strip("*"), "differs": r["best of 6 differs from the registered choice"].strip("*"), "wins": r["a new value (3e-6 or 3e-3) wins"].strip("*")})
    c = ci("S-B T12")
    for r in table_with(SENS, "any reading changed?"):
        v = list(r.values())                                                 # cell, model, mode, EEGNet reg, EEGNet 6, spectral reg, spectral 6, changed
        for versus, i, k4, k6 in (("EEGNet", 3, "vs EEGNet ERM, registered grid", "vs EEGNet ERM, 6-value grids"), ("spectral pipeline", 5, "vs spectral, registered grid", "vs spectral, 6-value FM grid")):
            a, b = c[(r["cell"], r["model"], r["mode"], k4)], c[(r["cell"], r["model"], r["mode"], k6)]
            changed = "yes" if v[i].split()[1] != v[i + 1].split()[1] else "no"
            rows.append({**blank, "part": "reading", "model": NAME[r["model"]], "mode": MODE[r["mode"]], "cell": r["cell"], "versus": versus, "d4": v[i], "d6": v[i + 1], "ci4": interval(a), "ci6": interval(b), "mde6": b["MDE"], "changed": changed})
    edge = re.search(r"\*\*Grid-edge rate (.*?)\*\*", text(SENS))[1]
    write("supp_lr_grid_extension", "Sensitivity analysis: learning-rate grid extended from four to six values (C1 and C2).",
          [("part", "Part", "l"), ("model", "Model", "l"), ("mode", "Mode", 1.1), ("groups", "Grp.", "r"), ("differs", "Diff.", "r"), ("wins", "New", "r"), ("cell", "Cell", "l"), ("versus", "Versus", 1.1),
           ("d4", "4 values", "l"), ("ci4", "95% int.", "l"), ("d6", "6 values", "l"), ("ci6", "95% int.", "l"), ("mde6", "MDE (6)", "r"), ("changed", "Changed", "c")], rows,
          ["Exploratory; cannot change a registered reading. Reselection rows: Grp. is the number of fine-tuning groups, Diff. those in which the best of six learning rates differs from the registered choice, New those in which a new value (3e-6 or 3e-3) wins.",
           "Reading: fine-tuned pretrained model minus EEGNet or the spectral pipeline, read by the MDE alone (ind.: indistinguishable). Against EEGNet, both sides use the six-value grid; the spectral pipeline is unchanged. 16 model rows, each against both methods; Changed marks the comparison whose reading differs.",
           f"EEGNet under the registered four-value grid chose a grid edge in {edge} of fits.", "The MDE of the six-value comparison is taken from the interval table; the source table prints none."], long=True, sep=1.4, group="part")


def supp_secondary_metrics():
    rows = []
    for c in CELLS + ["S1", "S2", "S3", "S4"]:
        for r in table(PE + "SECONDARY_METRICS.md", f"## {c}:"):
            rows.append(dict(cell=c, unit=unit(r["unit"]), access={"A0": "none", "A1": "unlabeled"}[r["access"]], auc=r["mean AUC"], bacc=r["mean balanced accuracy"], gap=r["AUC - bacc gap"], subjects=r["subjects"]))
    write("supp_secondary_metrics", "AUC and balanced accuracy for every method with stored per-subject balanced accuracy.",
          [("cell", "Cell", "l"), ("unit", "Method", "l"), ("access", "Target data", "l"), ("auc", "AUC", "r"), ("bacc", "Balanced accuracy", "r"), ("gap", "AUC minus bal. acc.", "r"), ("subjects", "Subjects", "r")], rows,
          ["Balanced accuracy at the source-fitted decision rule; no threshold was tuned on target data. Chance is 0.5 in two-class cells and 0.333 in C3, so the difference is not comparable between C3 and the other cells.",
           "Macro-F1 was not computable, and balanced accuracy was not stored for the calibration experiments."], long=True, size="footnotesize", sep=4, group="cell")


def supp_calibration_means():
    src = list(csv.DictReader(open(os.path.join(TABLES, "calibration_means.csv")))); rows = {}
    for r in src:
        key = (r["cell"], r["model"], r["initialization"], r["mode"], r["adapter"])
        row = rows.setdefault(key, dict(cell=key[0], model=key[1], init="pretrained" if key[2] == "pretrained" else "random", mode=key[3], adapter=key[4], **{f"k{k}": "-" for k in (0, 5, 10, 20, 50)}))
        row["k" + r["k"]] = r["table_value"] if r["table_value"] else f"{float(r['mean_auc']):.3f}†"
    write("supp_calibration_means", "Mean per-subject AUC at every number k of labeled target epochs per class (primary split).",
          [("cell", "Cell", "l"), ("model", "Model", "l"), ("init", "Init.", "l"), ("mode", "Mode", "l"), ("adapter", "Adapter", "l")] + [(f"k{k}", f"k = {k}", "r") for k in (0, 5, 10, 20, 50)], list(rows.values()),
          ["† Not printed in any earlier results table; read from the stored per-subject results (seeds averaged within subject first) and rounded here.",
           "k = 0 uses no target labels and is shared by the three adapter types, so it is listed once, under personal. Init. random means randomly initialized.",
           "personal: the held-out subject's own labels; exchanged: another subject's labels; target-only: a new model on the same k epochs. Descriptive means without error bars.",
           "C2: STEW to COG-BCI; C3: COG-BCI MATB, 3-class; D1: within COG-BCI."], long=True, size="footnotesize", sep=4, group="cell")


ALL = [table_cells, table_models, table_auc_no_target_data, table_fine_tuning, supp_process_events, supp_epoch_counts, supp_families, supp_calibration_split2, supp_input_variants, supp_secondary_cells,
       supp_negative_controls, supp_registered_readings, supp_descriptive_comparisons, supp_matched_cleaning, supp_lr_grid_extension, supp_secondary_metrics, supp_calibration_means]

if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) == 1 or f.__name__ in sys.argv[1:]: f()
