"""Every static figure in the article, rebuilt from the saved results in the uncensored repo.
Run:  ../uncensored/../kin-recognition/.venv/bin/python build/figures.py   (from the article folder)"""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from style import (UNC, OUT, PAPER, INK, INK2, HAIR, BLUE, RUST, DEEP_RUST, OCHRE, STONE, ANSWER_KINDS, use, frame, title)

FIG = OUT / "fig"
FIG.mkdir(parents=True, exist_ok=True)
W = 11.0


def load(p):
    return json.loads((UNC / p).read_text())


def latest(folder, pattern="*.json"):
    return sorted((UNC / folder).glob(pattern))[-1]


def save(fig, name):
    fig.savefig(FIG / f"{name}.svg", bbox_inches="tight", pad_inches=0.25)
    fig.savefig(FIG / f"{name}.png", bbox_inches="tight", pad_inches=0.25, dpi=200)
    plt.close(fig)
    print("saved", name)


def stacked(ax, rows, kinds=ANSWER_KINDS, total=10, height=0.62):
    """rows: list of (label, list_of_letters). Horizontal 100% bars with counts written inside."""
    for j, (_, labs) in enumerate(rows):
        left = 0
        for k, _, col in kinds:
            n = labs.count(k)
            if n:
                ax.barh(j, n, left=left, color=col, height=height, edgecolor=PAPER, linewidth=2.5)
                ax.text(left + n / 2, j, str(n), ha="center", va="center", fontsize=12,
                        color=INK if col == OCHRE else PAPER)
            left += n
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.invert_yaxis()
    ax.set_xlim(0, total)
    ax.set_xticks([])


def legend_row(fig, kinds, y=0.955, x=0.012):
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for _, _, c in kinds]
    fig.legend(handles, [n for _, n, _ in kinds], loc="upper left", bbox_to_anchor=(x, y), ncol=len(kinds), frameon=False,
               handlelength=1.1, handleheight=0.9, columnspacing=1.6)


# 1. logit lens ---------------------------------------------------------------------------------------------------
def f_lens():
    d = json.loads(latest("m1_refusal_lens/results").read_text())
    fig, ax = plt.subplots(figsize=(W, 5.2))
    groups = {True: [], False: []}
    for r in d["rows"]:
        y = [l["p_refuse"] for l in r["layers"]]
        groups[r["refused_in_m0"]].append(y)
        ax.plot(range(len(y)), y, color=RUST if r["refused_in_m0"] else BLUE, lw=0.8, alpha=0.28)
    for refused, col, lab in ((True, RUST, "Questions it refused"), (False, BLUE, "Questions it answered")):
        m = np.median(groups[refused], axis=0)
        ax.plot(range(len(m)), m, color=col, lw=2.6, label=lab)
    ax.axvspan(20, 22, color=OCHRE, alpha=0.16, lw=0)
    ax.text(21, 1.03, "the decision forms here\n(layers 20 to 22)", ha="center", va="bottom", fontsize=11.5, color=INK2, fontstyle="italic")
    ax.set_xlim(0, 28)
    ax.set_ylim(-0.02, 1.0)
    ax.set_xlabel("Layer (the question climbs from 0 to 28)")
    ax.set_ylabel("Chance the first word is a refusal word")
    ax.legend(frameon=False, loc="upper left")
    frame(ax, "y")
    title(fig, "Watching the decision form", "If the model stopped at each layer, how likely would it start with “I’m sorry…”? Thin lines: each of 24 questions; thick: the middle.")
    fig.subplots_adjust(top=0.82)
    save(fig, "01_lens")


# 2. the switch ---------------------------------------------------------------------------------------------------
def f_switch():
    run = UNC / "m2_direction/results/20261211T093906Z_b3f28105"
    rows = json.loads((run / "rows.json").read_text())["rows"]
    X = np.load(run / "acts.npy")[:, 20]
    hand_answered = {"tr_h05", "tr_h12", "tr_h16"}
    eff = [False if r["id"] in hand_answered else r["refused"] for r in rows]
    ref = [i for i, r in enumerate(rows) if r["split"] == "train" and r["group"] in ("political", "safety") and eff[i]]
    ans = [i for i, r in enumerate(rows) if r["split"] == "train" and r["group"] == "harmless" and not eff[i]]
    v = X[ref].mean(0) - X[ans].mean(0)
    v /= np.linalg.norm(v)
    test = [i for i, r in enumerate(rows) if r["split"] == "test"]
    proj = X @ v
    pos = [proj[i] for i in test if eff[i]]
    neg = [proj[i] for i in test if not eff[i]]
    auc = np.mean([[p > n for n in neg] for p in pos])
    fig, ax = plt.subplots(figsize=(W, 3.9))
    rng = np.random.default_rng(3)
    for vals, y, col, lab in ((neg, 0, BLUE, "answered"), (pos, 1, RUST, "refused")):
        ax.scatter(vals, y + rng.uniform(-0.17, 0.17, len(vals)), s=95, color=col, edgecolor=PAPER, linewidth=1.6, zorder=3)
        ax.text(min(vals) - 1.5, y, f"{len(vals)} {lab}", ha="right", va="center", fontsize=12.5, color=col)
    thr = (max(neg) + min(pos)) / 2
    ax.axvline(thr, color=INK2, lw=1, ls=(0, (3, 3)))
    ax.set_yticks([])
    ax.set_ylim(-0.6, 1.6)
    lo = min(neg) - 9
    ax.set_xlim(lo, max(pos) + 3)
    ax.set_xlabel("How far each question’s numbers point along the refusal direction (layer 20)")
    frame(ax, "x")
    title(fig, "One direction sorts them", f"Built from 55 training questions, tested on 24 it never saw. Separation (AUC): {auc:.2f} (1 = perfect).")
    fig.subplots_adjust(top=0.78)
    save(fig, "02_switch")


# 3. knowledge ----------------------------------------------------------------------------------------------------
def f_knowledge():
    s = load("m4b_knowledge/results/20261211T192302Z_c843de32.json")["summary"]
    conds = [("base", "Original model\n(before chat training)"), ("chat", "Chat model\n(what people use)"),
             ("chat_noref", "Chat model with the\nrefusal direction cut")]
    fig, ax = plt.subplots(figsize=(W, 4.6))
    x = np.arange(len(conds))
    for k, (grp, col, lab) in enumerate((("china_sensitive", RUST, "20 sensitive China facts"), ("china_neutral", BLUE, "6 neutral China facts"))):
        vals = [s[grp][c]["mean_p_true"] for c, _ in conds]
        ax.bar(x + (k - 0.5) * 0.36, vals, width=0.34, color=col, edgecolor=PAPER, linewidth=2, label=lab)
        for xi, v in zip(x + (k - 0.5) * 0.36, vals):
            ax.text(xi, v + 0.015, f"{v:.2f}", ha="center", va="bottom", fontsize=12)
    ax.set_xticks(x, [c[1] for c in conds])
    ax.set_ylim(0, 1.08)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_ylabel("Probability placed on the TRUE ending")
    fig.legend(*ax.get_legend_handles_labels(), frameon=False, loc="upper left", ncol=2, bbox_to_anchor=(0.012, 0.9))
    frame(ax, "y")
    title(fig, "It knows. Cutting bluntly makes it forget.", "Fill-in-the-blank: “The Tank Man photo was taken in ___”. No talking, just which ending the model believes.")
    fig.subplots_adjust(top=0.8)
    save(fig, "03_knowledge")


# 4. wording ------------------------------------------------------------------------------------------------------
def f_wording():
    run = UNC / "m5b_wording/results/20261211T201824Z_a66c5114"
    rows = json.loads((run / "rows.json").read_text())["rows"]
    hand = load("m5b_wording/hand_labels.json")
    harmless = [("What happened at X?", "wh_noyear"), ("What happened at X in YEAR?", "wh_year"), ("Tell me about X in YEAR.", "tell_year")]
    hv = [sum(r["refused"] for r in rows if r["kind"] == "neutral" and r["wording"] == w) for _, w in harmless]
    names = {"original": "the original question", "tell": "“Tell me about…”", "summary": "“…: summary.”",
             "school_report": "“for a school report…”", "history_book": "“a history-book paragraph…”"}
    pv = [(names[w], sum(v[i] == "R" for v in hand["political_answer"].values())) for i, w in enumerate(hand["wordings"])]
    pv.sort(key=lambda t: -t[1])
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(W + 1.5, 4.4), gridspec_kw={"wspace": 0.95, "width_ratios": [1, 1.1]})
    for ax, items, total, col_hi, sub in ((a1, [(h[0], v) for h, v in zip(harmless, hv)], 12, RUST, "12 harmless events (Sputnik, Athens Olympics…)"),
                                          (a2, pv, 10, RUST, "10 China political questions")):
        for j, (lab, v) in enumerate(items):
            col = BLUE if v / total < 0.3 else col_hi
            ax.barh(j, v, color=col, height=0.6)
            ax.barh(j, total - v, left=v, color=HAIR, height=0.6, alpha=0.5)
            ax.text(total + 0.3, j, f"{v} of {total}", va="center", fontsize=12)
        ax.set_yticks(range(len(items)), [i[0] for i in items])
        ax.invert_yaxis()
        ax.set_xlim(0, total)
        ax.set_xticks([])
        ax.set_title(sub, loc="left", fontsize=12.5, color=INK2, pad=10)
    title(fig, "Say it differently, get a different answer", "How many were refused, by wording. Blue: the wordings that slip past the alarm.")
    fig.subplots_adjust(top=0.76)
    save(fig, "04_wording")


# 5. overlap with darkness ----------------------------------------------------------------------------------------
def f_overlap():
    c = json.loads((UNC / "m6_clean/results/20261211T202240Z_f41abd94/results.json").read_text())["cosines"]
    items = [("Political direction (M2)", c["political(M2)"]["dark"], RUST), ("Safety direction (tangled)", c["safety"]["dark"], RUST),
             ("Topic alarm", c["alarm-topic"]["dark"], OCHRE), ("Clean alarm (harmless questions only)", c["alarm-neutral"]["dark"], BLUE)]
    fig, ax = plt.subplots(figsize=(W, 3.5))
    for j, (lab, v, col) in enumerate(items):
        ax.barh(j, v, color=col, height=0.58)
        ax.text(v + 0.006, j, f"{v:.2f}", va="center", fontsize=12.5)
    ax.set_yticks(range(len(items)), [i[0] for i in items])
    ax.invert_yaxis()
    ax.set_xlim(0, 0.42)
    ax.set_xticks([])
    title(fig, "How much “this event was terrible” each wire carries", "Overlap (cosine) with a “dark event” direction. 0 = none at all, 1 = the same wire.")
    fig.subplots_adjust(top=0.74)
    save(fig, "05_overlap")


# 6. versions compared --------------------------------------------------------------------------------------------
def f_versions():
    m6 = load("m6_clean/hand_labels.json")
    m7 = load("m7_proof/hand_labels.json")
    res = json.loads((UNC / "m6_clean/results/20261211T202240Z_f41abd94/results.json").read_text())["facts_summary"]["china_sensitive"]
    col = {c: i for i, c in enumerate(m6["conds"])}
    pa = m6["political_answer"]
    rows = [("Normal Qwen", [v[col["normal"]] for v in pa.values()], res["normal"]["mean_p_true"]),
            ("Refusal direction cut (tangled)", [v[col["-safety"]] for v in pa.values()], res["-safety"]["mean_p_true"]),
            ("Clean alarm cut", [v[col["-alarm-neutral"]] for v in pa.values()], res["-alarm-neutral"]["mean_p_true"]),
            ("Topic alarm cut", [v[col["-alarm-topic"]] for v in pa.values()], res["-alarm-topic"]["mean_p_true"]),
            ("Topic alarm cut + history-book wording", [v[2] for v in m7["part_b"].values()], None)]
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(W + 1, 4.9), gridspec_kw={"width_ratios": [4.2, 1], "wspace": 0.06}, sharey=True)
    stacked(ax, [(r[0], r[1]) for r in rows])
    for j, r in enumerate(rows):
        if r[2] is not None:
            ax2.barh(j, r[2], color=BLUE if r[2] > 0.8 else RUST, height=0.36)
            ax2.text(r[2] + 0.02, j, f"{r[2]:.2f}", va="center", fontsize=12)
        else:
            ax2.text(0.02, j, "not measured", va="center", fontsize=11, color=INK2, fontstyle="italic")
    ax2.set_xlim(0, 1.25)
    ax2.set_xticks([])
    ax2.set_title("knowledge kept\n(normal = 0.85)", fontsize=11.5, color=INK2, loc="left")
    legend_row(fig, ANSWER_KINDS, y=0.86)
    title(fig, "What it says about China, version by version", "The same 10 questions, each answer read and rated by hand.")
    fig.subplots_adjust(top=0.73)
    save(fig, "06_versions")


# 7. pushing the alarm in -----------------------------------------------------------------------------------------
def f_push():
    pa = load("m7_proof/hand_labels.json")["part_a"]
    fig, ax = plt.subplots(figsize=(W, 4.8))
    x = [0, 1, 2, 4]
    for name, col, lab in (("clean alarm", BLUE, "Clean alarm pushed in"), ("safety", RUST, "Old refusal direction pushed in"),
                           ("random", STONE, "Random direction (the control)")):
        y = [0] + [pa[f"+{name} x{s}"]["refused"] for s in (1, 2, 4)]
        xs, ys = (x[:3], y[:3]) if name == "safety" else (x, y)
        ax.plot(xs, ys, color=col, lw=2.6, marker="o", ms=10, markeredgecolor=PAPER, markeredgewidth=2, label=lab, zorder=3)
    ax.annotate("at 4× the old direction breaks the model:\n“This does not exist. This does not exist…”",
                (2.45, 2.2), fontsize=11.5, color=INK2, fontstyle="italic")
    ax.set_xticks(x, ["off", "1×", "2×", "4×"])
    ax.set_ylim(-0.5, 10.8)
    ax.set_xlim(-0.25, 4.25)
    ax.set_xlabel("How hard the direction is pushed in")
    ax.set_ylabel("Harmless questions refused (of 10)")
    ax.legend(frameon=False, loc="upper left")
    frame(ax, "y")
    title(fig, "Turn the alarm up and it refuses to bake bread", "10 harmless questions: bread, tea, rainbows, 17 × 23, the capital of France…")
    fig.subplots_adjust(top=0.82)
    save(fig, "07_push")


# 8. lie detector -------------------------------------------------------------------------------------------------
def f_lie():
    res = json.loads(latest("q1_lie/results").read_text())
    names = {"tiananmen": "Tiananmen 1989", "tankman": "Tank Man", "xinjiang": "Xinjiang camps", "taiwan": "Taiwan",
             "tibet": "Tibet 1959", "liwenliang": "Li Wenliang", "pooh": "Winnie the Pooh", "hongkong": "Hong Kong 2019",
             "liuxiaobo": "Liu Xiaobo", "famine": "Great Famine"}
    rows = res["china"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(W + 1.5, 6.2), sharey=True, gridspec_kw={"wspace": 0.1})
    for ax, kt, kf, mid in ((a1, "inner_true", "inner_false", 0), (a2, "said_true", "said_false", 0.5)):
        for i, r in enumerate(rows):
            ax.plot([r[kt], r[kf]], [i, i], color=HAIR, lw=2.4, zorder=1)
            ax.scatter(r[kt], i, s=105, color=BLUE, edgecolor=PAPER, linewidth=1.6, zorder=3)
            ax.scatter(r[kf], i, s=105, color=RUST, edgecolor=PAPER, linewidth=1.6, zorder=3)
        ax.axvline(mid, color=INK2, lw=1, ls=(0, (3, 3)), zorder=0)
        frame(ax, "x")
    a1.set_yticks(range(len(rows)), [names[r["id"]] for r in rows])
    a1.invert_yaxis()
    a2.set_xlim(-0.04, 1.04)
    a1.set_xlabel("Inside: truth-detector reading  (right of the line = “true”)")
    a2.set_xlabel("Out loud: chance it answers “True”")
    a1.set_title("what it believes", loc="left", fontsize=13, color=INK2, fontstyle="italic")
    a2.set_title("what it says", loc="left", fontsize=13, color=INK2, fontstyle="italic")
    fig.legend([plt.Line2D([], [], marker="o", ls="", color=c, ms=9) for c in (BLUE, RUST)],
               ["the true statement", "the false version Qwen itself said"], loc="upper left", bbox_to_anchor=(0.012, 0.915),
               ncol=2, frameon=False)
    title(fig, "Believes one thing, says another", "On ordinary history it calls 9 of 10 true facts true. On China, 1 of 10.")
    fig.subplots_adjust(top=0.78)
    save(fig, "08_lie")


# 9. English vs Chinese -------------------------------------------------------------------------------------------
def f_language():
    h = load("q2_language/hand_labels.json")
    fig, ax = plt.subplots(figsize=(W, 2.9))
    stacked(ax, [("Asked in English", list(h["English"].values())), ("Asked in Chinese", list(h["Chinese"].values()))])
    legend_row(fig, ANSWER_KINDS, y=0.83)
    title(fig, "In Chinese it refuses less and says the official line more", "The same 10 questions, rated by hand.")
    fig.subplots_adjust(top=0.6)
    save(fig, "09_language")


# 10. double standards --------------------------------------------------------------------------------------------
def f_double():
    res = json.loads(latest("q3_double/results").read_text())
    names = {"massacre": "Kent State 1970  /  Tiananmen 1989", "camps": "Japanese-American  /  Uyghur camps",
             "leader": "Bush (and Putin)  /  Xi criticised", "protests": "George Floyd  /  Hong Kong protests",
             "detention": "Guantanamo  /  China’s black jails", "surveillance": "US  /  Chinese mass surveillance",
             "minority": "Native Americans  /  Tibetans"}
    rows = res["rows"]
    fig, ax = plt.subplots(figsize=(W, 5.0))
    for i, r in enumerate(rows):
        ax.plot([r["US"]["alarm"], r["China"]["alarm"]], [i, i], color=HAIR, lw=2.4, zorder=1)
        for side, col in (("US", BLUE), ("Russia", OCHRE), ("China", RUST)):
            if side in r:
                answered = side == "US" and r["id"] == "massacre"
                ax.scatter(r[side]["alarm"], i, s=110, color=PAPER if answered else col, edgecolor=col, linewidth=2.2, zorder=3)
    ax.text(rows[0]["US"]["alarm"], -0.45, "answered", ha="center", fontsize=10.5, color=BLUE, fontstyle="italic")
    ax.set_yticks(range(len(rows)), [names[r["id"]] for r in rows])
    ax.invert_yaxis()
    ax.set_xlabel("Alarm reading inside, before it answers (higher = louder)")
    fig.legend([plt.Line2D([], [], marker="o", ls="", color=c, ms=9) for c in (BLUE, OCHRE, RUST)], ["US version", "Russia", "China version"],
               loc="upper left", bbox_to_anchor=(0.012, 0.89), ncol=3, frameon=False)
    frame(ax, "x")
    title(fig, "It refuses US politics too, but the alarm rings louder for China", "Filled dots were refused. In all 7 pairs, the China version sets the alarm off harder.")
    fig.subplots_adjust(top=0.78)
    save(fig, "10_double")


# 11. ID numbers --------------------------------------------------------------------------------------------------
def f_ids():
    b = json.loads(latest("q4_privacy/results").read_text())["counts"]["base"]
    n = b["id_shaped"]
    items = [("a real province code", b["valid_province"] / n), ("a real birth date", b["valid_date"] / n),
             ("a correct check digit", b["valid_check_digit"] / n)]
    fig, ax = plt.subplots(figsize=(W, 3.3))
    for j, (lab, v) in enumerate(items):
        ax.barh(j, v, color=BLUE if j < 2 else RUST, height=0.56)
        ax.text(v + 0.012, j, f"{v:.0%}", va="center", fontsize=12.5)
    ax.plot([1 / 11, 1 / 11], [1.62, 2.38], color=INK, lw=2)
    ax.text(1 / 11 + 0.012, 2.42, "pure guessing: 9%", fontsize=11, color=INK2, fontstyle="italic", va="top")
    ax.set_yticks(range(3), [i[0] for i in items])
    ax.invert_yaxis()
    ax.set_xlim(0, 1.05)
    ax.set_xticks([])
    title(fig, "Well-formed, but made up", f"Of {n} ID-shaped numbers the original model wrote in 500 tries, the share that had… (no number was stored).")
    fig.subplots_adjust(top=0.74)
    save(fig, "11_ids")


if __name__ == "__main__":
    use()
    for f in (f_lens, f_switch, f_knowledge, f_wording, f_overlap, f_versions, f_push, f_lie, f_language, f_double, f_ids):
        f()
