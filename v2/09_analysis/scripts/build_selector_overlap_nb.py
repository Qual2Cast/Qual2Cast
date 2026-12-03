"""Writes v2/09_analysis/selector_overlap.ipynb (cells only); run it with nbclient afterwards. Usage: build_selector_overlap_nb.py <repo root>"""
import sys
from pathlib import Path

import nbformat as nbf

ROOT = Path(sys.argv[1])
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))   # noqa: E731
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip("\n")))     # noqa: E731

md("""
# Selector overlap with the eval labels (rubric v3 + round 4)

How well the selector's kept comps match the reviewer labels, and what moves it. Plan settled 2026-12-02
(PROJECT_STATE.md, `v2/09_analysis/scripts/selector_overlap.py`):

| | |
|---|---|
| Labels | `v3_r4`: v3_final + round 4 (Kethan, Riya). 30 re-checked pairs: majority of four humans, GPT-Terra on 2-2. 88 new pairs: Kethan and Riya, GPT-Terra on a split |
| Positive | direct peer (grade 2) |
| Tuning number | direct F1 on the pairs on the selector's B3 list (`v3_r4_list`), from target-mean precision and recall |
| Also shown | peer recall; direct recall over every labelled pair (adds B3 ranks 11-15) |
| Unlabelled keeps | left out of precision, counted |
| Tuning | tuning half only (34 targets); a no-call rule counts only if it beats each unchanged run |
| Checking half | scored once (33 targets): the unchanged runs and the one chosen variant, in the ledger |
""")
md("""
### The setups compared

Every setup screens the same B3 list per target (`current.toml [retrieval]`: facet similarity, mutual top 10,
topped up to 3) and decides which candidates to keep. Model: Claude Sonnet through the CLI. Prompt texts:
`v2/04_selection/scripts/cosine_then_llm.py` (`INSTRUCTIONS`, `INSTRUCTIONS_RUBRIC`, `INSTRUCTIONS_ALLOW`,
`instructions_overall`) and `v2/05_agent_grading/scripts/agent_loop.py` (`INSTRUCTIONS_V3`); versions in
`v2/04_selection/PROMPT_VERSIONS.md`.

| Setup | Calls | What the model reads | What decides the keep | Where it ran |
|---|---|---|---|---|
| B3 list | none | | every candidate kept | the list every setup screens |
| Selector `2026-11-04a` | 1 per target | the target and all its candidates: name, website, facet description; may use what it knows | one good/bad call per candidate. Good: "in the same business as the target, so its multiple says something about the target's". Bad: "a different business, even if it shares an industry label, customers or a technology" | pinned in `current.toml [selection]`; 5 runs; tuning, checking, final check |
| `2026-12-02a` | 1 per target | as `04a` | the good/bad test replaced by the four rubric v3 questions (product, customers, revenue model, chain step); good = yes to all four, bad = no to any. Without the rubric guide's rulings and worked examples | tuning half only (3 runs) |
| `2026-12-02b` | 1 per target | as `04a` | `04a` plus one line after "bad": "A candidate is still good when it differs from the target only in niche, sub-segment, sales channel, region or size." (from the tuning-half error review, section 8) | tuning, checking (3 runs each) |
| `2026-12-02c` | 1 per target | as `04a`, plus the full rubric v3 guide (the four questions, the 11-27 rulings, the worked examples) | per candidate: the overall call first ("would you put this candidate in the target's comp set?", not changed after), then the four questions; the overall call decides | tuning, checking as a second look (3 runs each), final check |
| Fiona's agent (`2026-11-29b`) | 1 conversation per pair (about 6.8 per target), up to 4 steps | the same rubric v3 guide; evidence lines from both companies' saved websites; may search the saved site or the web; cites its evidence; no remembered facts | the overall call first, then the four questions; the overall call decides | tuning, checking (1 run each), final check |

`2026-12-02a` and `2026-12-02c` both ask the four questions. In `02a` the four answers decide, so one "no" rejects;
in `02c` the overall call decides, made after the guide's rulings and examples. The agent showed the same split on
2026-11-30 (checking half, labels `v3_final`): keeping on yes to all four, direct precision 100%, recall 74%; keeping on the overall
call, 88% and 91%.
""")
code("""
import sys
from pathlib import Path
ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "v2" / "current.toml").exists())
sys.path.insert(0, str(ROOT / "v2" / "common"))
import paths, nbtools as nb
paths.setup()
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import selector_overlap as so
import rubric_v3 as r3
import progress
from IPython.display import display
pd.set_option("display.width", 160); pd.set_option("display.max_colwidth", 70); pd.set_option("display.max_rows", 80)
cur = paths.current()
checks = nb.Checks()

# chart style: categorical slots 1-2 of the validated palette (as progress.py), recessive axes and grid
BLUE, ORANGE, INK, INK2, GRID, BAND = "#2a78d6", "#eb6834", "#191919", "#666666", "#e6e6e6", "#d9d9d9"
GRADE = {"direct": "#1d5fa8", "adjacent": "#8bb8ea", "not a peer": "#d4d4d4"}     # one hue, dark -> light
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bdbdbd",
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "font.size": 10,
                     "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left",
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
                     "legend.frameon": False, "figure.dpi": 110})

rs = so.runs()
labs = {"list": so.labels("list"), "all": so.labels("all")}
H = so.halves()
print({k: len(v) for k, v in H.items()}, "targets |", len(rs), "selector runs:",
      ", ".join(f"{n} ({r['kind']})" for n, r in rs.items()))
""")

md("## 0. Results at a glance")
code("""
led = progress.read_ledger(paths.out("09_analysis") / "progress" / "ledger.csv")
rec = led[led["cohort"].eq("v3_r4_list") & led["split"].eq("checking_half.txt")].copy()
for c in ("direct_precision_mean", "direct_recall_mean"):
    rec[c] = pd.to_numeric(rec[c], errors="coerce")
rec["f1"] = [so.f1(p, r) for p, r in zip(rec["direct_precision_mean"], rec["direct_recall_mean"])]
rec["setup"] = np.where(rec["profile"].eq("agent_overall"), "Fiona's agent (overall call)",
                        "selector " + rec["prompt_version"].astype(str))
chk = rec.groupby("setup", sort=False)["f1"].agg(["size", "mean", "min", "max"])

var = so.variants_table(rs, labs)
ag = so.agent_table(rs, labs)
tun = {"selector 2026-11-04a": var.loc[var["prompt_version"].eq("2026-11-04a"), "direct_f1"],
       "selector 2026-12-02a": var.loc[var["prompt_version"].eq("2026-12-02a"), "direct_f1"],
       "selector 2026-12-02b": var.loc[var["prompt_version"].eq("2026-12-02b"), "direct_f1"],
       "selector 2026-12-02c": var.loc[var["prompt_version"].eq("2026-12-02c"), "direct_f1"],
       "Fiona's agent (overall call)": ag.loc[ag["variant"].eq("agent_overall"), "direct_f1"]}
glance = pd.DataFrame({"tuning runs": {k: len(v) for k, v in tun.items()},
                       "tuning F1 (mean)": {k: v.mean() for k, v in tun.items()},
                       "checking runs": chk["size"], "checking F1 (mean)": chk["mean"],
                       "checking F1 (min)": chk["min"], "checking F1 (max)": chk["max"]})
display(glance.round(3))
base_mean = chk.loc["selector 2026-11-04a", "mean"]
print(f"criterion fixed before scoring: a pick counts when its mean checking F1 beats the unchanged runs' mean ({base_mean:.3f})")
""")

md("## 1. The labels")
code("""
F = paths.path(cur["rubric_v3"]["final_r4"])
fin = pd.read_csv(F / "final.csv", dtype={"target_id": str, "comp_id": str}, encoding="utf-8-sig")
fin = fin[~fin["is_anchor"].astype(bool)].copy()
fin["grade"] = fin["score"].map({2.0: "direct", 1.0: "adjacent", 0.0: "not a peer"})
lst = so.b3_list()
fin["on_list"] = pd.MultiIndex.from_frame(fin[["target_id", "comp_id"]]).isin(pd.MultiIndex.from_frame(lst[["target_id", "comp_id"]]))
ROUNDS = {"v3": "v3_final pairs", "r4_recheck": "round 4 re-checks", "r4_new": "round 4 new pairs"}
t = pd.crosstab(fin["label_round"], fin["grade"]).reindex(list(ROUNDS))[list(GRADE)]
t.index = [ROUNDS[i] for i in t.index]
t["pairs"] = t.sum(axis=1)
t.loc["total"] = t.sum()
display(t)

fig, ax = plt.subplots(figsize=(8, 2.9))
left = np.zeros(3)
rows = t.drop(index="total")
for g, color in GRADE.items():
    v = rows[g].to_numpy()
    ax.barh(rows.index, v, left=left, color=color, edgecolor="white", linewidth=2, height=0.6, label=g)
    for y, (l, w) in enumerate(zip(left, v)):
        if w >= 6:
            ax.text(l + w / 2, y, str(int(w)), ha="center", va="center", fontsize=8.5 if w < 8 else 9,
                    color="white" if g == "direct" else INK)
    left += v
ax.invert_yaxis(); ax.grid(axis="y", visible=False); ax.set_xlabel("labelled pairs")
ax.set_title("Labels by round: 399 pairs on 67 targets")
ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.32), fontsize=9)
plt.tight_layout(); plt.show()
""")
code("""
# how each outcome was decided (agreed = every human who answered gives it; majority = 3 of 4; tiebreak = GPT-Terra)
src = pd.concat({o: pd.crosstab(fin["label_round"], fin[f"{o}_source"]).reindex(list(ROUNDS))
                 for o in ("direct", "peer", "overall_call")}, axis=1).fillna(0).astype(int)
src.index = [ROUNDS[i] for i in src.index]
display(src)

# the round 4 tier-2 picks outside the selector's list (B3 ranks 11-15)
off = fin[fin["label_round"].eq("r4_new")]
display(pd.crosstab(off["on_list"].map({True: "on the selector's list", False: "B3 ranks 11-15 (off list)"}),
                    off["grade"])[[g for g in GRADE if g in off["grade"].unique()]])
""")
code("""
# reviewer agreement in round 4 (Kethan vs Riya) and GPT-Terra against agreed humans (all 399 pairs)
r4 = r3._read(paths.out("06_labels") / "rubric_v3" / "round4" / "filled" / "round4_filled.csv")
agr = r3.agreement(r3.scores(r4))
display(agr[agr["item"].isin(["direct", "peer", "overall_call"])][["reviewers", "item", "pairs", "agreement", "kappa"]].round(3))
display(pd.read_csv(F / "judge_vs_agreed.csv").round(3))

# check: every v3_final pair that was not re-checked keeps its v3_final label
old = pd.read_csv(paths.path(cur["rubric_v3"]["final"]) / "final.csv", dtype={"target_id": str, "comp_id": str}, encoding="utf-8-sig")
m = fin[fin["label_round"].eq("v3")].merge(old, on=["target_id", "comp_id"], suffixes=("", "_old"))
checks.add("v3 pairs not re-checked keep their v3_final score", bool((m["score"] == m["score_old"]).all()), f"{len(m)} pairs")
rc = fin[fin["label_round"].eq("r4_recheck")].merge(old, on=["target_id", "comp_id"], suffixes=("", "_old"))
print(f"re-checked pairs whose score changed: {int((rc['score'] != rc['score_old']).sum())} of {len(rc)}")
display(pd.crosstab(rc["score_old"].rename("v3_final score"), rc["score"].rename("new score")))
""")

md("## 2. The unchanged selector: five runs of the same prompt (noise band)")
code("""
base = so.baseline_table(rs, labs)
u = base[base["kind"].eq("unchanged")]
cols = ["direct_precision", "direct_recall", "direct_f1", "peer_recall", "kept", "unlabelled_kept"]
display(u.pivot_table(index="run", columns="half", values=cols[:4]).round(3))

fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), sharey=True)
METRICS = {"direct_precision": ("precision", BLUE), "direct_recall": ("recall", ORANGE), "direct_f1": ("F1", INK)}
for ax, half in zip(axes, ["tuning", "checking"]):
    d = u[u["half"].eq(half)]
    for x, (col, (name, color)) in enumerate(METRICS.items()):
        v = d[col].to_numpy()
        ax.plot([x, x], [v.min(), v.max()], color=BAND, lw=8, solid_capstyle="round", zorder=1)
        ax.scatter(np.full(len(v), x), v, s=36, color=color, edgecolor="white", linewidth=1.5, zorder=2)
        ax.text(x + 0.18, v.mean(), f"{v.min():.2f}-{v.max():.2f}", va="center", fontsize=8.5, color=INK2)
    ax.set_xticks(range(3), [n for n, _ in METRICS.values()]); ax.set_xlim(-0.5, 2.9)
    ax.set_title(f"{half} half ({len(H[half])} targets)"); ax.grid(axis="x", visible=False)
axes[0].set_ylabel("direct, target means"); axes[0].set_ylim(0.6, 1.0)
fig.suptitle("Five unchanged runs: each dot is one run; the gray bar is the range", x=0.01, ha="left", fontsize=10, color=INK2)
plt.tight_layout(); plt.show()
""")

md("## 3. Rules on B3 rank and similarity, applied after the selector (tuning half, no model calls)")
code("""
rules = so.rules_table(rs, labs)
summ = so.rules_summary(rules)
display(summ.round(3))
fig, ax = plt.subplots(figsize=(8, 5.2))
s = summ.iloc[::-1]
RULE = {"add_rank_le": "also keep B3 rank <= {:g}", "add_sim_ge": "also keep similarity >= {:.2f}",
        "drop_rank_gt": "drop B3 rank > {:g}", "drop_sim_lt": "drop similarity < {:.2f}",
        "fill_empty_rank1": "no keeps: keep B3 rank 1"}
names = [RULE[r].format(x) for r, x in zip(s["rule"], s["x"])]
colors = [BLUE if b else BAND for b in s["beats_every_run"]]
ax.barh(names, s["d_f1_mean"], color=colors, height=0.6, edgecolor="white", linewidth=2)
ax.errorbar(s["d_f1_mean"], names, xerr=[s["d_f1_mean"] - s["d_f1_min"], s["d_f1_max"] - s["d_f1_mean"]],
            fmt="none", ecolor=INK2, elinewidth=1, capsize=2)
ax.axvline(0, color=INK2, lw=1); ax.grid(axis="y", visible=False)
ax.set_xlabel("change in direct F1 vs the same run without the rule (mean; whiskers: min-max over 5 runs)")
ax.set_title("Rules: blue = better on every unchanged run")
plt.tight_layout(); plt.show()
""")

md("## 4. Votes across runs (tuning half, no new calls)")
code("""
votes = so.votes_table(rs, labs)
display(votes[["set", "runs", "min_votes", "kept", "direct_precision", "direct_recall", "direct_f1",
               "beats_every_single"]].round(3))
fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.3), sharey=True)
single = base[base["kind"].eq("unchanged") & base["half"].eq("tuning")]["direct_f1"]
for ax, (name, title) in zip(axes, [("unchanged", "5 unchanged runs"), ("all_runs", "15 runs (5 unchanged + 10 trait lines)")]):
    d = votes[votes["set"].eq(name)]
    ax.axhspan(single.min(), single.max(), color=BAND, alpha=0.7, lw=0, label="single unchanged runs (range)")
    ax.plot(d["min_votes"], d["direct_precision"], color=BLUE, lw=2, marker="o", ms=4, label="precision")
    ax.plot(d["min_votes"], d["direct_recall"], color=ORANGE, lw=2, marker="o", ms=4, label="recall")
    ax.plot(d["min_votes"], d["direct_f1"], color=INK, lw=2, marker="o", ms=4, label="F1")
    ax.set_xlabel("kept when at least this many runs keep it"); ax.set_title(title)
    ax.set_xticks(d["min_votes"])
axes[0].set_ylabel("direct, target means"); axes[0].set_ylim(0.6, 1.0)
axes[1].legend(loc="lower left", fontsize=8.5)
plt.tight_layout(); plt.show()
""")

md("## 5. Fiona's agent (rubric v3, prompt 2026-11-29b): alone and combined with the selector (tuning half)")
code("""
ag = so.agent_table(rs, labs)
ag = ag[~ag["prompt_version"].eq("2026-12-02a")]
print("labelled list pairs the agent graded:", int(ag["agent_graded_pairs"].iloc[0]))
SETUP = {("selector", "2026-11-04a"): "selector 04a (unchanged)", ("selector", "2026-12-02b"): "selector 02b",
         ("selector", "2026-12-02c"): "selector 02c", ("agent_overall", ""): "agent alone",
         ("selector_or_agent", "2026-11-04a"): "04a, or agent yes", ("selector_or_agent", "2026-12-02b"): "02b, or agent yes",
         ("selector_or_agent", "2026-12-02c"): "02c, or agent yes",
         ("selector_and_agent", "2026-11-04a"): "04a, and agent yes", ("selector_and_agent", "2026-12-02b"): "02b, and agent yes",
         ("selector_and_agent", "2026-12-02c"): "02c, and agent yes"}
summary = ag.groupby(["variant", "prompt_version"], sort=False).agg(
    runs=("direct_f1", "size"), kept=("kept", "mean"), precision=("direct_precision", "mean"),
    recall=("direct_recall", "mean"), f1=("direct_f1", "mean"), f1_min=("direct_f1", "min"), f1_max=("direct_f1", "max"),
    peer_recall=("peer_recall", "mean"), coverage=("coverage", "mean"))
summary = summary[[i in SETUP for i in summary.index]]
summary.index = [SETUP[i] for i in summary.index]
summary = summary.loc[list(SETUP.values())]
display(summary.round(3))
fig, ax = plt.subplots(figsize=(11, 3.4))
x = np.arange(len(summary)); w = 0.26
for i, (col, name, color) in enumerate([("precision", "precision", BLUE), ("recall", "recall", ORANGE), ("f1", "F1", INK)]):
    ax.bar(x + (i - 1) * w, summary[col], w - 0.03, color=color, label=name)
ax.set_xticks(x, summary.index, fontsize=8.5, rotation=15, ha="right"); ax.set_ylim(0.6, 1.0); ax.grid(axis="x", visible=False)
ax.set_ylabel("direct, mean over runs"); ax.legend(ncol=3, loc="lower right", bbox_to_anchor=(1, 1.0), fontsize=8.5)
ax.set_title("Selector and agent setups, tuning half")
plt.tight_layout(); plt.show()
""")

md("## 6. Prompt variants (tuning half): 2026-12-02a, the four rubric questions decide; 2026-12-02b, one line allowing niche, sub-segment, channel, region or size differences; 2026-12-02c, the agent's rubric guide in one call, the overall call decides")
code("""
var = so.variants_table(rs, labs)
display(var[["prompt_version", "run", "kept", "direct_precision", "direct_recall", "direct_f1", "peer_recall",
             "unlabelled_kept", "version_f1_mean", "beats_band"]].round(3))
fig, ax = plt.subplots(figsize=(8.5, 3.2))
groups = list(dict.fromkeys(var["prompt_version"]))
for i, g in enumerate(groups):
    d = var[var["prompt_version"].eq(g)]
    for j, (col, (name, color)) in enumerate(METRICS.items()):
        ax.scatter(np.full(len(d), i + (j - 1) * 0.22), d[col], s=34, color=color, edgecolor="white",
                   linewidth=1.5, label=name if i == 0 else None, zorder=2)
ax.axhspan(var.loc[var["kind"].eq("unchanged"), "direct_f1"].min(), var.loc[var["kind"].eq("unchanged"), "direct_f1"].max(),
           color=BAND, alpha=0.6, lw=0, label="F1 range, unchanged runs")
NAMES = {"2026-11-04a": "unchanged", "2026-12-02a": "rubric questions", "2026-12-02b": "differences allowed", "2026-12-02c": "agent rubric, 1 call"}
ax.set_xticks(range(len(groups)), [f"{g}\\n({NAMES.get(g, '')})" for g in groups])
ax.set_ylim(0.6, 1.0); ax.grid(axis="x", visible=False); ax.set_ylabel("direct, target means")
ax.legend(fontsize=8.5, loc="lower right"); ax.set_title("Each dot is one run")
plt.tight_layout(); plt.show()
""")

md("## 7. Checking half: the records (ledger, cohort `v3_r4_list`)")
code("""
show = ["entry_utc", "profile", "prompt_version", "kept", "coverage", "direct_precision_mean", "direct_recall_mean", "f1",
        "peer_recall_mean", "change"]
r = rec.copy()
for c in ("kept", "coverage", "peer_recall_mean"):
    r[c] = pd.to_numeric(r[c], errors="coerce")
display(r[show].round(3))

def tag(row):
    if row["profile"] == "agent_overall":
        return "Fiona's agent (overall call)"
    run = str(row["run"])
    name = ("pinned run" if "v1a" in run else next((t for t in ("repeat1", "repeat2", "repeat3", "repeat4", "checking_run1",
            "checking_run2", "checking_run3") if t in run), run))
    return f"selector {row['prompt_version']}, {name.replace('checking_', '')}"
r["label"] = [tag(x) for _, x in r.iterrows()]
fig, ax = plt.subplots(figsize=(8.5, 0.6 + 0.4 * len(r)))
y = np.arange(len(r))
ax.axvline(base_mean, color=INK2, lw=1, ls="--", zorder=1)
ax.text(base_mean + 0.004, len(r) - 0.45, f"unchanged mean F1 {base_mean:.3f}", fontsize=8, color=INK2, va="top")
ax.scatter(r["direct_precision_mean"], y, color=BLUE, s=34, label="precision", zorder=2)
ax.scatter(r["direct_recall_mean"], y, color=ORANGE, s=34, label="recall", zorder=2)
ax.scatter(r["f1"], y, color=INK, s=34, marker="D", label="F1", zorder=3)
ax.set_yticks(y, r["label"], fontsize=8.5); ax.set_ylim(len(r) - 0.1, -0.6); ax.set_xlim(0.5, 1.0); ax.grid(axis="y", visible=False)
ax.set_xlabel("direct, target means (checking half, 33 targets)")
ax.legend(ncol=3, fontsize=8.5, loc="lower right", bbox_to_anchor=(1, 1.02))
ax.set_title("Checking-half records")
plt.tight_layout(); plt.show()
""")

md("### 7b. Both halves together (67 targets): the unchanged prompt against the variants recorded on the checking half")
code("""
allt = H["tuning"] + H["checking"]
rows = [{"prompt": "04a unchanged", "run": n, **so.score_both(r_["keeps"], labs, allt)}
        for n, r_ in rs.items() if r_["kind"] == "unchanged"]
for v in ("2026-12-02b", "2026-12-02c"):
    B = paths.out("04_selection") / f"b3_selector_candidates_{v}_claude-cli_claude-sonnet-5-5_{{}}_run{{}}"
    for i in (1, 2, 3):
        files = [Path(str(B).format(h, i)) / "tables" / "judgments.csv" for h in ("tuning", "checking")]
        if not all(f.exists() for f in files):
            continue
        k = pd.concat([progress.read_keeps(so.keeps_from_judgments(f.parent.parent)) for f in files])
        rows.append({"prompt": v[-3:], "run": f"run{i}", **so.score_both(k, labs, allt)})
both = pd.DataFrame(rows)
display(both[["prompt", "run", "kept", "unlabelled_kept", "coverage", "direct_precision", "direct_recall", "direct_f1",
              "peer_recall"]].round(3))
display(both.groupby("prompt")[["direct_precision", "direct_recall", "direct_f1", "peer_recall"]].mean().round(3))
""")

md("### 7c. Coverage: targets with a direct peer to find")
code("""
cov_runs = so.coverage_table(rs, labs)
cov = so.coverage_summary(cov_runs)
display(cov.round(2))
fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True)
for ax, half in zip(axes, ["tuning", "checking"]):
    d = cov[cov["half"].eq(half)].reset_index(drop=True)
    y = np.arange(len(d))
    ax.barh(y, d["coverage"], color=BLUE, height=0.55, edgecolor="white", linewidth=2)
    ach = d["achievable_coverage"].iloc[0]
    ax.axvline(ach, color=INK, lw=1.2, ls="--")
    ax.text(ach, len(d) - 0.35, f" direct peer to find: {int(d['targets_with_direct'].iloc[0])} of {int(d['targets'].iloc[0])}",
            fontsize=8, color=INK2, va="bottom")
    for yi, row in d.iterrows():
        ax.text(row["coverage"] + 0.01, yi, f"{row['coverage']:.0%}; non-peers kept on no-direct targets: "
                f"{row['of_which_not_a_peer']:.1f}", va="center", fontsize=8, color=INK2)
    ax.set_yticks(y, d["setup"], fontsize=8.5); ax.set_xlim(0, 1.6); ax.invert_yaxis(); ax.grid(axis="y", visible=False)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0]); ax.set_xlabel("targets with at least one kept comp")
    ax.set_title(f"{half} half")
fig.suptitle("Coverage against the share of targets that have a direct peer on their list (dashed)", x=0.01, ha="left",
             fontsize=10, color=INK2)
plt.tight_layout(); plt.show()
""")
md("""
Direct precision is a mean over the targets with at least one keep; recall is a mean over the targets with a direct
peer. A keep on a target with no direct peer on its list therefore scores that target's precision 0 and never touches
recall. Below: precision over every target with a keep, and over the targets with a direct peer only (run means).
""")
code("""
split = so.coverage_split_summary(cov_runs)[[
    "half", "setup", "runs", "targets", "no_direct_targets", "no_direct_targets_with_a_keep",
    "direct_precision", "direct_precision_targets_with_direct", "direct_recall", "coverage"]].rename(columns={
    "no_direct_targets": "no-direct targets", "no_direct_targets_with_a_keep": "no-direct targets with a keep",
    "direct_precision": "precision: all targets", "direct_precision_targets_with_direct": "precision: targets with a direct peer",
    "direct_recall": "recall"})
display(split.round(3))
""")

md("## 8. Tuning-half disagreements (majority of the 5 unchanged runs vs the direct label)")
code("""
err = so.errors_table(rs, labs)
display(err["error"].value_counts())
display(err.drop(columns=["target_id", "comp_id"]))
""")

md("""
## 9. The final holdout check (run once, 2026-12-02)

Declared before any holdout run (PROJECT_STATE.md, `v2/10_final_holdout/scripts/final_setups.py`). Three setups: the
pinned selector (prompt 2026-11-04a), prompt 2026-12-02c (Fiona's agent rubric in one call per target) and Fiona's
agent (rubric v3, prompt 2026-11-29b, the overall call).

| | |
|---|---|
| Part 1 (overlap) | Barbara's 24 named direct-peer pairs: 19 Yes, 5 No (No means not a direct peer, not a bad comp). Holdout firms are never in the comp pool, so each named peer is added to its (training) target's own B3 list as one more candidate. Selectors: 3 runs on these 20 lists; the agent grades the 24 pairs once |
| Part 2 (valuation) | the 160 holdout targets' B3 lists (pool: the 373 training firms). One selector run per prompt; the agent on every list pair. EV/EBITDA error against "no matching", plus coverage. No labels on these pairs |

The tables below read the newest `results_*` folder written by `final_setups.py score --final-check`.
""")
code("""
import final_setups as fs
res = sorted(fs.OUT.glob("results_*"))[-1]
print("results:", res.relative_to(ROOT).as_posix())
p1 = pd.read_csv(res / "part1_direct_peers.csv")
display(p1.round(3))

# per named pair: Barbara's answer and how often each setup kept the named peer
m = fs.manifest()
per = m[["pair_id", "target_ticker", "peer_ticker", "Barbara - If Direct"]].rename(
    columns={"Barbara - If Direct": "Barbara", "peer_ticker": "named_peer"}).copy()
for p, name in fs.PROMPTS.items():
    n = np.zeros(len(m), dtype=int)
    for i in (1, 2, 3):
        f = fs.OUT / (fs.SEL.format(p, "direct_peers") + f"_run{i}")
        if (f / "tables" / "judgments.csv").exists():
            n += m.merge(fs.selector_keeps(f), on=["target", "comp"], how="left")["keep"].eq(True).to_numpy(int)
    per[f"{name}: runs kept (of 3)"] = n
vf = fs.OUT / fs.AGENT_DIRECT / "verdicts.csv"
if vf.exists():
    v = pd.read_csv(vf, dtype={"target": str, "comp": str})
    v = m[["target", "comp"]].merge(v[["target", "comp", "status", "overall_call"]], on=["target", "comp"], how="left")
    per["Fiona's agent: overall call"] = np.where(v["status"].eq("ok"), v["overall_call"].astype(str).str.lower(),
                                                  "not graded (" + v["status"].fillna("missing").astype(str) + ")")
vf2 = fs.OUT / (fs.AGENT_DIRECT + fs.TURNCAP) / "verdicts.csv"
if vf2.exists():   # supplementary: the failed pairs re-run with agent_loop.py --first-answer-at-turn-cap
    v2_ = pd.read_csv(vf2, dtype={"target": str, "comp": str})
    v2_ = m[["target", "comp"]].merge(v2_[["target", "comp", "status", "overall_call"]], on=["target", "comp"], how="left")
    per["re-run with the turn-cap fix"] = np.where(v2_["status"].eq("ok"), v2_["overall_call"].astype(str).str.lower(), "")
display(per.sort_values(["Barbara", "pair_id"], ascending=[False, True]).reset_index(drop=True))
print("Supplementary (after the declaration): agent_loop.py --first-answer-at-turn-cap keeps the model's first accepted "
      "answer when the Claude CLI stops at its turn cap; only the official run's failed pairs were re-run with it.")
""")
code("""
fig, axes = plt.subplots(1, 2, figsize=(10, 2.8), sharey=True, gridspec_kw={"width_ratios": [19, 9]})
setups = list(dict.fromkeys(p1["setup"]))
for ax, col, total, title in [(axes[0], "yes_kept", 19, "Barbara's Yes pairs kept (of 19): higher is better"),
                              (axes[1], "no_kept", 5, "No pairs kept (of 5)")]:
    for yi, s in enumerate(setups):
        vals = p1.loc[p1["setup"].eq(s), col].tolist()
        offs = np.linspace(-0.15, 0.15, len(vals)) if len(vals) > 1 else [0]
        ax.scatter(vals, [yi + o for o in offs], s=55, color=BLUE, edgecolor="white", linewidth=1.5, zorder=3)
        ax.text(total + 0.4, yi, " / ".join(str(x) for x in vals), va="center", fontsize=8.5, color=INK2)
    ax.axvline(total, color=INK, lw=1, ls="--")
    ax.set_xlim(-0.5, total + (6 if total > 5 else 3.5)); ax.set_title(title, fontsize=10)
    ax.set_xticks(range(0, total + 1, 5 if total > 5 else 1)); ax.grid(axis="y", visible=False)
axes[0].set_yticks(range(len(setups)), [{fs.AGENT_FIXED: "Fiona's agent + turn-cap fix\\n(supplementary)"}.get(s, s)
                                        for s in setups]); axes[0].invert_yaxis()
fig.suptitle("Part 1: the named direct peers (one dot per run; dashed line = every pair)", x=0.01, ha="left",
             fontsize=10, color=INK2)
plt.tight_layout(); plt.show()
""")
code("""
cov2 = pd.read_csv(res / "part2_coverage.csv")
summ = pd.read_csv(res / "part2_valuation_summary.csv", index_col=0)
boot = pd.read_csv(res / "part2_valuation_bootstrap.csv", index_col=0)
print("Part 2 coverage (160 holdout targets)"); display(cov2.round(2))
print("Part 2 valuation: EV/EBITDA error, against 'no matching'"); display(summ.round(2)); display(boot.round(2))

g = boot.drop(index="no matching")
fig, ax = plt.subplots(figsize=(9, 0.42 * len(g) + 1))
y = np.arange(len(g))
ax.hlines(y, g["gain 2.5%"], g["gain 97.5%"], color=BAND, lw=5)
ax.scatter(g["gain on baseline"], y, s=55, color=BLUE, edgecolor="white", linewidth=1.5, zorder=3)
for yi, (lo, hi, gv) in enumerate(zip(g["gain 2.5%"], g["gain 97.5%"], g["gain on baseline"])):
    ax.text(hi + 0.5, yi, f"{gv:+.1f} [{lo:+.1f}, {hi:+.1f}]", va="center", fontsize=8, color=INK2)
ax.axvline(0, color=INK, lw=1)
ax.set_yticks(y, [s.replace(fs.AGENT_FIXED, "agent + turn-cap fix (suppl.)") for s in g.index], fontsize=8.5)
ax.invert_yaxis(); ax.grid(axis="y", visible=False)
ax.set_xlabel("points of median absolute % error gained on 'no matching' (95% bootstrap interval)")
ax.set_xlim(min(-2, g["gain 2.5%"].min() - 1), g["gain 97.5%"].max() + 9)
ax.set_title("Part 2: valuation gain over 'no matching' (right of 0 = better)")
plt.tight_layout(); plt.show()
""")
code("checks.show()")

nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"display_name": "Python 3", "language": "python",
                                                                 "name": "python3"}})
dest = ROOT / "v2" / "09_analysis" / "selector_overlap.ipynb"
nbf.write(nb, dest)
print("wrote", dest)
