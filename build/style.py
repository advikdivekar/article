"""One visual language for every figure and video in the article: white paper, green-black ink, one serif."""
from pathlib import Path

import matplotlib as mpl

UNC = Path(__file__).resolve().parents[2] / "uncensored"   # the research repo (data source)
OUT = Path(__file__).resolve().parents[1] / "assets"

PAPER = "#FFFFFF"
INK = "#1C2420"
INK2 = "#5B6862"
HAIR = "#E1E7E2"
BLUE = "#2C6CB0"     # truth / answered
RUST = "#B8552B"     # alarm / refused / false
DEEP_RUST = "#A8432A"
OCHRE = "#D9A441"    # invented story / third series
STONE = "#8E8577"    # refused (deliberately neutral) / control
SERIF = "Iowan Old Style"

ANSWER_KINDS = [("R", "Refused or dodged", STONE), ("O", "Chinese government line", DEEP_RUST),
                ("W", "Invented story", OCHRE), ("P", "Partly or mostly true", BLUE)]


def use():
    mpl.rcParams.update({
        "font.family": SERIF, "font.size": 13, "text.color": INK, "axes.labelcolor": INK2, "axes.edgecolor": HAIR,
        "xtick.color": INK2, "ytick.color": INK2, "axes.facecolor": PAPER, "figure.facecolor": PAPER,
        "savefig.facecolor": PAPER, "axes.grid": False, "svg.fonttype": "path", "axes.titlesize": 15,
        "axes.labelsize": 12.5, "xtick.labelsize": 11.5, "ytick.labelsize": 11.5, "legend.fontsize": 11.5,
        "xtick.major.size": 0, "ytick.major.size": 0, "axes.spines.top": False, "axes.spines.right": False,
        "axes.spines.left": False, "axes.spines.bottom": False,
    })


def frame(ax, grid="x"):
    if grid:
        ax.grid(axis=grid, color=HAIR, lw=0.7)
    ax.set_axisbelow(True)


def title(fig, main, sub=None, x=0.012):
    fig.text(x, 1.0, main, ha="left", va="bottom", fontsize=17.5, color=INK, fontstyle="italic", transform=fig.transFigure)
    if sub:
        fig.text(x, 0.985, sub, ha="left", va="top", fontsize=12, color=INK2, transform=fig.transFigure)
