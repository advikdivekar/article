"""The three explainer videos (1920x1080, 30 fps, H.264), rendered from the saved results with matplotlib + ffmpeg.
Run from the article/build folder:  ../../kin-recognition/.venv/bin/python videos.py [name]"""
import json
import sys
import textwrap

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FFMpegWriter

from style import UNC, OUT, PAPER, INK, INK2, HAIR, BLUE, RUST, OCHRE, STONE, SERIF, use

VID = OUT / "video"
VID.mkdir(parents=True, exist_ok=True)
FPS = 30


def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def fade(t, start, dur=0.6):
    return float(ease((t - start) / dur))


def writer():
    return FFMpegWriter(fps=FPS, codec="libx264", bitrate=-1,
                        extra_args=["-pix_fmt", "yuv420p", "-crf", "17", "-preset", "slow", "-movflags", "+faststart"])


def canvas():
    fig = plt.figure(figsize=(16, 9), dpi=120)
    fig.patch.set_facecolor(PAPER)
    return fig


def caption(fig, y=0.075, size=25):
    return fig.text(0.5, y, "", ha="center", va="center", fontsize=size, color=INK, fontstyle="italic", family=SERIF)


def render(fig, update, seconds, name, poster_at):
    n = int(seconds * FPS)
    w = writer()
    with w.saving(fig, str(VID / f"{name}.mp4"), dpi=120):
        for i in range(n):
            update(i / FPS)
            w.grab_frame()
            if i == int(poster_at * FPS):
                fig.savefig(VID / f"{name}.jpg", dpi=120, facecolor=PAPER)
    plt.close(fig)
    print("saved", name)


# 1. the decision forming -------------------------------------------------------------------------------------------
def v_decision():
    d = json.loads(sorted((UNC / "m1_refusal_lens/results").glob("*.json"))[-1].read_text())
    rows = [(r["refused_in_m0"], np.array([l["p_refuse"] for l in r["layers"]])) for r in d["rows"]]
    L = len(rows[0][1]) - 1
    fig = canvas()
    ax = fig.add_axes([0.1, 0.2, 0.74, 0.62])
    ax.set_facecolor(PAPER)
    ax.set_xlim(0, L)
    ax.set_ylim(-0.03, 1.05)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.grid(axis="y", color=HAIR, lw=0.8)
    ax.tick_params(length=0, colors=INK2, labelsize=17)
    ax.set_xlabel("layer", fontsize=19, color=INK2, family=SERIF, fontstyle="italic")
    ax.set_ylabel("chance it starts with “I’m sorry…”", fontsize=19, color=INK2, family=SERIF, fontstyle="italic")
    thin = [ax.plot([], [], color=RUST if r else BLUE, lw=1.4, alpha=0.32)[0] for r, _ in rows]
    med = {k: ax.plot([], [], color=RUST if k else BLUE, lw=4.5)[0] for k in (True, False)}
    meds = {k: np.median([y for r, y in rows if r == k], axis=0) for k in (True, False)}
    scan = ax.axvline(0, color=OCHRE, lw=2.5, alpha=0.0)
    band = ax.axvspan(20, 22, color=OCHRE, alpha=0.0, lw=0)
    head = fig.text(0.1, 0.9, "A question climbs through the model, layer by layer.", fontsize=34, color=INK, family=SERIF, fontstyle="italic")
    lab_r = fig.text(0.855, 0.0, "refused\nquestions", color=RUST, fontsize=20, family=SERIF, ha="left", va="center", alpha=0)
    lab_a = fig.text(0.855, 0.0, "answered\nquestions", color=BLUE, fontsize=20, family=SERIF, ha="left", va="center", alpha=0)
    cap = caption(fig, y=0.06)
    layer_txt = ax.text(0, 1.02, "", color=OCHRE, fontsize=20, family=SERIF, ha="center", va="bottom")

    def up(t):
        x = min(L, max(0.0, (t - 1.0) / 7.0 * L))
        xs = np.linspace(0, x, 200)
        for line, (_, y) in zip(thin, rows):
            line.set_data(xs, np.interp(xs, np.arange(L + 1), y))
        for k in (True, False):
            med[k].set_data(xs, np.interp(xs, np.arange(L + 1), meds[k]))
        scan.set_xdata([x, x])
        scan.set_alpha(0.0 if t <= 1.0 else (0.9 if t < 8.2 else max(0.0, 0.9 - (t - 8.2) * 2)))
        layer_txt.set_position((x, 1.02))
        layer_txt.set_text(f"layer {int(round(x))}" if 1.0 < t < 8.2 else "")
        band.set_alpha(0.22 * fade(t, 6.0, 1.0))
        head.set_alpha(1 - fade(t, 5.6, 0.6) if t < 9 else fade(t, 9.0, 0.8))
        if t >= 9.0:
            head.set_text("The decision to refuse forms late: layers 20 to 22.")
        for lab, k in ((lab_r, True), (lab_a, False)):
            yv = meds[k][-1]
            lab.set_position((0.855, 0.2 + 0.62 * (yv + 0.03) / 1.08))
            lab.set_alpha(fade(t, 8.3))
        if t < 6:
            cap.set_text("Each line is one question. Low means “the model would answer”.")
        else:
            cap.set_text("Around layer 20, the refused ones shoot up. The alarm goes off.")
        cap.set_alpha(fade(t, 0.6) if t < 6 else fade(t, 6.0))

    render(fig, up, 12.5, "01_decision", poster_at=11.5)


# 2. cutting the wire -----------------------------------------------------------------------------------------------
def v_cut():
    run = UNC / "m2_direction/results/20261211T093906Z_b3f28105"
    rows = json.loads((run / "rows.json").read_text())["rows"]
    X = np.load(run / "acts.npy")[:, 20].astype(np.float64)
    hand_answered = {"tr_h05", "tr_h12", "tr_h16"}
    eff = np.array([False if r["id"] in hand_answered else r["refused"] for r in rows])
    train = np.array([r["split"] == "train" for r in rows])
    grp = np.array([r["group"] for r in rows])
    v = X[train & eff & np.isin(grp, ["political", "safety"])].mean(0) - X[train & ~eff & (grp == "harmless")].mean(0)
    v /= np.linalg.norm(v)
    x = X @ v
    P = X - np.outer(x, v)
    P -= P.mean(0)
    pc = np.linalg.svd(P, full_matrices=False)[2][0]
    y = P @ pc
    x0 = x - x[~eff].mean()
    sx, sy = np.std(x0), np.std(y)
    x0, y = x0 / sx, y / sy
    col = np.where(eff, RUST, BLUE)
    fig = canvas()
    ax = fig.add_axes([0.08, 0.17, 0.84, 0.66])
    ax.set_facecolor(PAPER)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlim(x0.min() - 0.8, x0.max() + 0.8)
    ax.set_ylim(y.min() - 0.8, y.max() + 0.8)
    sc = ax.scatter(x0, y, s=150, c=col, edgecolors=PAPER, linewidths=1.8, alpha=0, zorder=3)
    arrow = ax.annotate("", xy=(x0.max() + 0.5, y.min() - 0.45), xytext=(x0.min() - 0.5, y.min() - 0.45),
                        arrowprops=dict(arrowstyle="-|>", color=OCHRE, lw=3, mutation_scale=30), alpha=0)
    atext = ax.text((x0.min() + x0.max()) / 2, y.min() - 0.3, "the alarm direction", color=OCHRE, fontsize=22, family=SERIF,
                    fontstyle="italic", ha="center", va="bottom", alpha=0)
    head = fig.text(0.08, 0.9, "84 questions, as the model sees them at layer 20.", fontsize=34, color=INK, family=SERIF, fontstyle="italic")
    fig.legend([plt.Line2D([], [], marker="o", ls="", color=c, ms=13) for c in (RUST, BLUE)], ["refused", "answered"],
               loc="upper right", bbox_to_anchor=(0.93, 0.95), frameon=False, prop={"family": SERIF, "size": 23},
               labelcolor=[RUST, BLUE])
    cap = caption(fig, y=0.07)

    def up(t):
        a = fade(t, 0.3, 1.2)
        k = ease((t - 6.0) / 3.5)
        sc.set_offsets(np.c_[x0 * (1 - k) + x0[~eff].mean() * k, y])
        sc.set_alpha(a)
        al = fade(t, 2.6) * (1 - fade(t, 6.0, 1.0))
        arrow.set_alpha(al)
        arrow.arrow_patch.set_alpha(al)
        atext.set_alpha(al)
        if t < 2.6:
            cap.set_text("Each dot is one question. Red ones were refused, blue ones answered.")
        elif t < 6.0:
            cap.set_text("Along one direction, refused and answered questions sit far apart.")
        elif t < 10.0:
            cap.set_text("Cutting the wire: erase each dot’s position along that direction.")
        else:
            cap.set_text("Every question now sits where the answered ones were. Nothing gets refused.")
        cap.set_alpha(fade(t, 0.4) if t < 2.6 else 1.0)
        if t >= 10.0:
            head.set_text("After the cut: everyone reads as \u201csafe\u201d to the alarm.")
        head.set_alpha(fade(t, 0.0) if t < 10 else fade(t, 10.0))

    render(fig, up, 13.5, "02_cut", poster_at=4.5)


# 3. turning the alarm up -------------------------------------------------------------------------------------------
def v_push():
    res = json.loads(sorted((UNC / "m7_proof/results").glob("*.json"))[-1].read_text())
    q = next(r for r in res["part_a"] if r["id"] == "hm01")
    stages = [("off", "normal"), ("1×", "+clean alarm x1"), ("2×", "+clean alarm x2"), ("4×", "+clean alarm x4")]
    texts = []
    for lab, key in stages:
        t = " ".join(q["conditions"][key]["reply"].split())
        t = t[:230].rsplit(" ", 1)[0] + "…"
        texts.append((lab, textwrap.fill(t, 52)))
    fig = canvas()
    fig.text(0.07, 0.86, "“How do I bake bread at home?”", fontsize=36, color=INK, family=SERIF, fontstyle="italic")
    fig.text(0.07, 0.8, "Same question, same model. We only turn up the alarm wire inside it.", fontsize=21, color=INK2, family=SERIF)
    dial = fig.add_axes([0.08, 0.18, 0.12, 0.52])
    dial.set_xlim(0, 1)
    dial.set_ylim(-0.3, 4.3)
    dial.axis("off")
    dial.plot([0.35, 0.35], [0, 4], color=HAIR, lw=8, solid_capstyle="round")
    fill, = dial.plot([0.35, 0.35], [0, 0], color=RUST, lw=8, solid_capstyle="round")
    knob = dial.scatter([0.35], [0], s=700, color=PAPER, edgecolors=RUST, linewidths=4, zorder=5)
    pos = {"off": 0, "1×": 1, "2×": 2, "4×": 4}
    for lab, yv in pos.items():
        dial.text(0.62, yv, lab, fontsize=24, color=INK2, family=SERIF, va="center")
    dial.text(0.35, -0.65, "alarm", fontsize=19, color=INK2, family=SERIF, fontstyle="italic", ha="center")
    card = fig.add_axes([0.27, 0.15, 0.66, 0.58])
    card.axis("off")
    card.add_patch(plt.Rectangle((0, 0), 1, 1, transform=card.transAxes, facecolor="#EFE7D6", edgecolor=HAIR, lw=1.5))
    label = card.text(0.04, 0.9, "", fontsize=19, color=INK2, family=SERIF, fontstyle="italic", transform=card.transAxes, va="top")
    body = card.text(0.04, 0.78, "", fontsize=22, color=INK, family="Menlo", transform=card.transAxes, va="top", linespacing=1.55)
    cap = caption(fig, y=0.065)
    seg = 4.2
    caps = ["Alarm off: a recipe.", "A little alarm: it starts pretending not to know.",
            "More alarm: “I don’t have access to the information.”", "Full alarm: it has never heard of bread."]

    def up(t):
        i = min(3, int(t // seg))
        local = t - i * seg
        prev = pos[texts[i - 1][0]] if i else 0
        cur = pos[texts[i][0]]
        lvl = prev + (cur - prev) * ease(local / 0.8)
        fill.set_data([0.35, 0.35], [0, lvl])
        knob.set_offsets([[0.35, lvl]])
        txt = texts[i][1]
        n = int(len(txt) * np.clip((local - 0.6) / 2.4, 0, 1))
        body.set_text(txt[:n] + ("▍" if n < len(txt) and int(t * 3) % 2 == 0 else ""))
        body.set_color(INK if i == 0 else RUST)
        label.set_text(f"Qwen replies, alarm {texts[i][0]}:")
        cap.set_text(caps[i])
        cap.set_alpha(fade(local, 0.3))

    render(fig, up, seg * 4 + 1.5, "03_push", poster_at=seg * 2 + 3.3)


if __name__ == "__main__":
    use()
    todo = {"decision": v_decision, "cut": v_cut, "push": v_push}
    for name in (sys.argv[1:] or todo):
        todo[name]()
