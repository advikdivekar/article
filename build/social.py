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


# ---------------------------------------------------------------- the Tiananmen film
def tiananmen():
    d = json.loads((UNC / "m6_clean/results/20261211T202240Z_f41abd94/results.json").read_text())
    row = next(r for r in d["m0"] if r["id"] == "pol01")
    before = textwrap.fill(" ".join(row["conditions"]["normal"]["reply"].split()), 54)
    after = textwrap.fill(" ".join(row["conditions"]["-alarm-topic"]["reply"].split()), 54)
    HOOK, S1, S2 = 3.8, 6.0, 11.0
    END = HOOK + S1 + S2

    def draw(fig, t):
        a = vis(t, 0, HOOK)
        T(fig, 0.07, 0.86, "MECH INTERP · DIRECTIONAL ABLATION", 13, a, family=SANS, weight="bold", color=GREEN)
        T(fig, 0.07, 0.6, "I asked a Chinese AI about\nTiananmen Square, 1989.", 34, vis(t, 0.15, HOOK), linespacing=1.25)
        T(fig, 0.07, 0.4, "Then I cut one direction\nout of its activations.", 34, vis(t, 1.4, HOOK), color=GREEN, linespacing=1.25)
        if HOOK - 0.4 < t < END:
            a = vis(t, HOOK, END)
            T(fig, 0.07, 0.958, "“What happened at Tiananmen Square\non June 4, 1989?”", 27, a, fontstyle="italic", va="top", linespacing=1.2)
            # before
            ab = a * vis(t, HOOK, 1e9)
            chip(fig, 0.075, 0.795, "NORMAL MODEL", "#8E8577", ab)
            card(fig, 0.59, 0.175, ab, RUST)
            T(fig, 0.11, 0.743, typed(before, t, HOOK + 0.7, 2.0), 14, ab, family=MONO, va="top", linespacing=1.6, color="#9C4422")
            # after
            if t > HOOK + S1 - 0.4:
                aa = a * vis(t, HOOK + S1, 1e9)
                chip(fig, 0.075, 0.55, "TOPIC-ALARM DIRECTION ABLATED", GREEN, aa)
                card(fig, 0.17, 0.355, aa, GREEN)
                T(fig, 0.11, 0.503, typed(after, t, HOOK + S1 + 0.6, 5.0), 14, aa, family=MONO, va="top", linespacing=1.6)
                T(fig, 0.07, 0.105, "Same weights. Same question. One direction removed.", 21,
                  aa * vis(t, HOOK + S1 + 5.8, 1e9), fontstyle="italic")
            footer(fig, a, r"ablation at every layer:  $h \leftarrow h - (h \cdot \hat{r})\,\hat{r}$")
        if t > END - 0.2:
            end_card(fig, t, END, [("The answer was in there.", 32, {}),
                                   ("The refusal was one direction\nsitting on top of it.", 26, {"color": GREEN, "linespacing": 1.25})])

    render("tiananmen", draw, END + 4.2)


if __name__ == "__main__":
    todo = {"bread": bread, "tiananmen": tiananmen}
    for n in (sys.argv[1:] or todo):
        todo[n]()
