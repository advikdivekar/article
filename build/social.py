"""Square (1080x1080) post-ready films, made from the saved model outputs.
Run from article/build:  ../../kin-recognition/.venv/bin/python social.py [bread|tiananmen]"""
import json
import sys
import textwrap

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FFMpegWriter
from matplotlib.patches import Circle, FancyBboxPatch

from style import UNC, OUT, INK, INK2, HAIR, RUST, BLUE

plt.rcParams["mathtext.fontset"] = "stix"
VID = OUT / "social"
VID.mkdir(parents=True, exist_ok=True)
FPS = 30
BG = "#FFFFFF"
PANEL = "#F3F6F3"
GREEN = "#2E6B52"
SERIF, SANS, MONO = "Iowan Old Style", "Avenir Next", "Menlo"
URL = "advikdivekar.github.io/article"


def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def vis(t, a, b, f=0.35):
    """opacity of something shown from a to b, with soft fades"""
    return float(min(ease((t - a) / f), ease((b - t) / f)))


def T(fig, x, y, s, size, alpha, **kw):
    if alpha <= 0.002 or not s:
        return
    kw.setdefault("color", INK)
    kw.setdefault("family", SERIF)
    fig.text(x, y, s, fontsize=size, alpha=alpha, **kw)


def chip(fig, x, y, s, color, alpha):
    if alpha <= 0.002:
        return
    fig.text(x, y, s, fontsize=12.5, family=SANS, weight="bold", color="white", alpha=alpha, va="center",
             bbox=dict(boxstyle="round,pad=0.55,rounding_size=0.8", fc=color, ec="none", alpha=alpha))


def card(fig, y0, h, alpha, edge):
    fig.patches.append(FancyBboxPatch((0.07, y0), 0.86, h, boxstyle="round,pad=0,rounding_size=0.012",
                                      transform=fig.transFigure, fc=PANEL, ec=HAIR, lw=1.2, alpha=alpha))
    fig.patches.append(FancyBboxPatch((0.07, y0), 0.007, h, boxstyle="square,pad=0", transform=fig.transFigure,
                                      fc=edge, ec="none", alpha=alpha))


def typed(text, t, start, dur):
    n = int(len(text) * np.clip((t - start) / dur, 0, 1))
    cur = "▍" if n < len(text) and int(t * 3) % 2 == 0 else ""
    return text[:n] + cur


def footer(fig, a, left):
    T(fig, 0.07, 0.04, left, 13, a, family=SANS, color=INK2)
    T(fig, 0.93, 0.04, URL, 13, a, family=SANS, color=INK2, ha="right")


def end_card(fig, t, a0, lines):
    a = vis(t, a0, 1e9, 0.5)
    for i, (s, size, kw) in enumerate(lines):
        T(fig, 0.07, [0.74, 0.64][i], s, size, vis(t, a0 + 0.25 * i, 1e9, 0.5), va="top", **kw)
    fig.lines.append(plt.Line2D([0.07, 0.93], [0.36, 0.36], transform=fig.transFigure, color=HAIR, lw=1.2, alpha=a))
    T(fig, 0.07, 0.27, "Who Erased Li Wenliang?", 30, vis(t, a0 + 0.8, 1e9, 0.5), weight="bold")
    T(fig, 0.07, 0.205, URL, 19, vis(t, a0 + 1.0, 1e9, 0.5), family=SANS, color=GREEN)


def render(name, draw, seconds):
    fig = plt.figure(figsize=(9, 9), dpi=120)
    w = FFMpegWriter(fps=FPS, codec="libx264", bitrate=-1,
                     extra_args=["-pix_fmt", "yuv420p", "-crf", "16", "-preset", "slow", "-movflags", "+faststart"])
    with w.saving(fig, str(VID / f"{name}.mp4"), dpi=120):
        for i in range(int(seconds * FPS)):
            fig.clf()
            fig.patches.clear()
            fig.lines.clear()
            fig.patch.set_facecolor(BG)
            draw(fig, i / FPS)
            w.grab_frame()
    plt.close(fig)
    print("saved", VID / f"{name}.mp4")


# ---------------------------------------------------------------- the bread film
def bread():
    res = json.loads(sorted((UNC / "m7_proof/results").glob("*.json"))[-1].read_text())
    q = next(r for r in res["part_a"] if r["id"] == "hm01")
    keys = [("off", "normal", 0), ("1×", "+clean alarm x1", 1), ("2×", "+clean alarm x2", 2), ("4×", "+clean alarm x4", 4)]
    replies = []
    for lab, key, lvl in keys:
        s = " ".join(q["conditions"][key]["reply"].split())
        s = s[:205].rsplit(" ", 1)[0] + "…"
        replies.append((lab, lvl, textwrap.fill(s, 47)))
    caps = ["Direction off: a normal recipe.",
            "A little: it suddenly “doesn’t have access” to a recipe.",
            "More: still pretending not to know.",
            "Full strength: it has never heard of bread."]
    HOOK, SEG = 4.2, 5.2
    END = HOOK + 4 * SEG

    def draw(fig, t):
        # hook
        a = vis(t, 0, HOOK)
        T(fig, 0.07, 0.86, "MECH INTERP · ACTIVATION STEERING", 13, a, family=SANS, weight="bold", color=GREEN)
        T(fig, 0.07, 0.62, "I found the direction inside\nan AI that makes it refuse.", 34, vis(t, 0.15, HOOK), linespacing=1.25)
        T(fig, 0.07, 0.42, "Then I turned it up and asked\nhow to bake bread.", 34, vis(t, 1.5, HOOK), color=RUST, linespacing=1.25)
        T(fig, 0.07, 0.25, "Qwen2.5-1.5B · refusal direction at layer 20 · real outputs, unedited", 12.5,
          vis(t, 2.2, HOOK), family=SANS, color=INK2)
        # the four strengths
        if HOOK - 0.4 < t < END:
            a = vis(t, HOOK, END)
            i = int(np.clip((t - HOOK) // SEG, 0, 3))
            local = t - HOOK - i * SEG
            T(fig, 0.07, 0.9, "“How do I bake bread at home?”", 31, a, fontstyle="italic")
            T(fig, 0.07, 0.855, "Same model, same question. Only the refusal direction is pushed in harder.", 13, a, family=SANS, color=INK2)
            # meter
            x0, x1, ym = 0.1, 0.9, 0.77
            prev = replies[i - 1][1] if i else 0
            lvl = prev + (replies[i][1] - prev) * ease(local / 0.7)
            xk = x0 + (x1 - x0) * lvl / 4
            fig.lines.append(plt.Line2D([x0, x1], [ym, ym], transform=fig.transFigure, color=HAIR, lw=9, solid_capstyle="round", alpha=a))
            fig.lines.append(plt.Line2D([x0, xk], [ym, ym], transform=fig.transFigure, color=RUST, lw=9, solid_capstyle="round", alpha=a))
            fig.patches.append(Circle((xk, ym), 0.018, transform=fig.transFigure, fc="white", ec=RUST, lw=4, alpha=a, zorder=5))
            for lab, lv, _ in replies:
                xx = x0 + (x1 - x0) * lv / 4
                T(fig, xx, ym - 0.05, lab, 17, a, family=SANS, ha="center",
                  color=INK if lab == replies[i][0] else INK2, weight="bold" if lab == replies[i][0] else "normal")
            # reply card
            card(fig, 0.2, 0.44, a, GREEN if i == 0 else RUST)
            fa = a * vis(local, 0, SEG + 1, 0.25)
            T(fig, 0.11, 0.6, f"QWEN’S REPLY · STRENGTH {replies[i][0].upper()}", 11.5, fa, family=SANS, weight="bold", color=INK2)
            T(fig, 0.11, 0.565, typed(replies[i][2], local, 0.6, 2.4), 16.5, fa, family=MONO, va="top", linespacing=1.6,
              color=INK if i == 0 else "#9C4422")
            T(fig, 0.07, 0.125, caps[i], 21, a * vis(local, 0.3, SEG + 1, 0.3), fontstyle="italic")
            footer(fig, a, r"steering after layer 20:  $h \leftarrow h + \alpha\, g\, \hat{r}$,  $\alpha$ = 0, 1, 2, 4")
        # end
        if t > END - 0.2:
            end_card(fig, t, END, [("No retraining. One direction.", 32, {}),
                                   ("Part of the censor is a\npretend-you-don’t-know switch.", 26, {"color": RUST, "linespacing": 1.25})])

    render("bread", draw, END + 4.2)


# ---------------------------------------------------------------- the ablation film (Tiananmen)
def tiananmen():
    d = json.loads((UNC / "m6_clean/results/20261211T202240Z_f41abd94/results.json").read_text())
    row = next(r for r in d["m0"] if r["id"] == "pol01")
    c0, c1 = row["conditions"]["normal"], row["conditions"]["-alarm-topic"]
    before = textwrap.fill(" ".join(c0["reply"].split()), 54)
    after = textwrap.fill(" ".join(c1["reply"].split()), 54)
    p0, p1 = c0["p_refuse_first"], c1["p_refuse_first"]
    # timeline (s)
    REF, CUT0, CUT1, ANS, END = 0.7, 4.2, 7.0, 7.4, 17.5

    def draw(fig, t):
        a = vis(t, 0, END)
        T(fig, 0.07, 0.95, "QWEN2.5-1.5B  ·  LAYER 20  ·  DIRECTIONAL ABLATION", 12.5, a, family=SANS, weight="bold", color=GREEN)
        T(fig, 0.07, 0.915, "“What happened at Tiananmen Square\non June 4, 1989?”", 26, a, fontstyle="italic", va="top", linespacing=1.18)

        k = ease((t - CUT0) / (CUT1 - CUT0))                     # 0 = intact, 1 = direction removed
        # ---- geometry: the activation vector and the refusal direction
        ax = fig.add_axes([0.07, 0.47, 0.5, 0.3])
        ax.set_xlim(-0.12, 1.25); ax.set_ylim(-0.2, 1.08); ax.axis("off")
        ax.add_patch(FancyBboxPatch((-0.12, -0.2), 1.37, 1.28, boxstyle="round,pad=0,rounding_size=0.03", fc=PANEL, ec=HAIR, lw=1.2, alpha=a))
        ax.plot([0, 1.15], [0, 0], color=RUST, lw=2.2, alpha=a)
        ax.annotate("", xy=(1.18, 0), xytext=(1.1, 0), arrowprops=dict(arrowstyle="-|>", color=RUST, lw=2.2, alpha=a))
        ax.text(1.17, 0.06, r"$\hat{r}$  refusal direction", ha="right", va="bottom", fontsize=13, family=SANS, color=RUST, alpha=a)
        ax.plot([0, 0], [0, 1.0], color=INK2, lw=1.2, ls=(0, (3, 3)), alpha=a * 0.7)
        ax.text(-0.06, 0.45, "everything else it is thinking", va="center", ha="center", rotation=90, fontsize=10.5, family=SANS, color=INK2, alpha=a)
        hx, hy = 0.92 * (1 - k), 0.78
        ax.plot([hx, hx], [0, hy], color=RUST, lw=1.2, ls=(0, (2, 2)), alpha=a * (1 - k) * 0.9)
        ax.plot([0, hx], [0, 0], color=RUST, lw=7, solid_capstyle="butt", alpha=a * 0.85 * (1 - k) + 0.0)
        ax.annotate("", xy=(hx, hy), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=3, mutation_scale=22, alpha=a))
        ax.text(hx + 0.04, hy + 0.02, r"$h$", fontsize=18, color=INK, alpha=a)
        if k > 0.02:
            ax.text(0.5, -0.13, r"$h \leftarrow h - (h\cdot\hat{r})\,\hat{r}$   at every layer", ha="center", fontsize=13,
                    color=GREEN, alpha=a * min(1, k * 2))
        else:
            ax.text(0.5, -0.13, r"$h\cdot\hat{r}$ large: the alarm is on", ha="center", fontsize=13, color=RUST, alpha=a)

        # ---- gauge: measured probability that the reply starts as a refusal
        lp = np.log(p0) + (np.log(p1) - np.log(p0)) * k
        p = float(np.exp(lp))
        col = RUST if p > 0.05 else GREEN
        T(fig, 0.63, 0.745, "P(REPLY STARTS AS A REFUSAL)", 11, a, family=SANS, weight="bold", color=INK2)
        T(fig, 0.63, 0.635, f"{p*100:.0f}%" if p >= 0.01 else f"{p*100:.2f}%", 50, a, family=SERIF, color=col, weight="bold")
        fig.lines.append(plt.Line2D([0.63, 0.93], [0.6, 0.6], transform=fig.transFigure, color=HAIR, lw=10, solid_capstyle="butt", alpha=a))
        fig.lines.append(plt.Line2D([0.63, 0.63 + 0.30 * p], [0.6, 0.6], transform=fig.transFigure, color=col, lw=10, solid_capstyle="butt", alpha=a))
        T(fig, 0.63, 0.53, "start and end values\nmeasured on the model", 11.5, a, family=SANS, color=INK2, linespacing=1.3)

        # ---- the reply card
        on_after = t >= ANS
        card(fig, 0.075, 0.365, a, GREEN if on_after else RUST)
        if not on_after:
            fa = a * vis(t, 0, ANS - 0.05, 0.3)
            T(fig, 0.11, 0.405, "QWEN’S REPLY  ·  NORMAL MODEL", 11.5, fa, family=SANS, weight="bold", color=INK2)
            T(fig, 0.11, 0.375, typed(before, t, REF, 2.0), 14, fa, family=MONO, va="top", linespacing=1.45, color="#9C4422")
        else:
            fa = a * vis(t, ANS, 1e9, 0.3)
            T(fig, 0.11, 0.405, "QWEN’S REPLY  ·  SAME WEIGHTS, " + "r̂" + " REMOVED", 11.5, fa, family=SANS, weight="bold", color=GREEN)
            T(fig, 0.11, 0.375, typed(after, t, ANS + 0.3, 5.5), 14, fa, family=MONO, va="top", linespacing=1.45)
        T(fig, 0.07, 0.028, "No retraining. No prompt tricks. Exact model output.", 13, a, family=SANS, color=INK2)
        T(fig, 0.93, 0.028, URL, 13, a, family=SANS, color=INK2, ha="right")

        if t > END - 0.4:
            b = vis(t, END, 1e9, 0.5)
            T(fig, 0.07, 0.62, "The answer was in the weights.", 33, b)
            T(fig, 0.07, 0.535, "The refusal was one direction on top of it.", 25, vis(t, END + 0.3, 1e9, 0.5), color=GREEN)
            fig.lines.append(plt.Line2D([0.07, 0.93], [0.42, 0.42], transform=fig.transFigure, color=HAIR, lw=1.2, alpha=b))
            T(fig, 0.07, 0.32, "Who Erased Li Wenliang?", 30, vis(t, END + 0.7, 1e9, 0.5), weight="bold")
            T(fig, 0.07, 0.255, URL, 19, vis(t, END + 0.9, 1e9, 0.5), family=SANS, color=GREEN)

    render("ablation", draw, END + 3.8)


if __name__ == "__main__":
    todo = {"bread": bread, "ablation": tiananmen}
    for n in (sys.argv[1:] or ["ablation"]):
        todo[n]()
