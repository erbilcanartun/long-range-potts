"""Plot AF flow strength and size scaling of microscopic correlations."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
INK = "#1a2e43"
COLORS = ["#20689e", "#007f79", "#c26423", "#814779", "#b73652"]


def read(path):
    return np.genfromtxt(ROOT / "data" / path, names=True, delimiter=",")


def heading(fig, title, subtitle):
    fig.text(.055, .963, title, va="top", size=20, weight="bold", color=INK)
    fig.text(.055, .906, subtitle, va="top", size=10.5, color=INK)


def rg_map():
    table = read("af_rg.csv")
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.6), sharex=True, sharey=True)
    fig.subplots_adjust(left=.085, right=.873, top=.825, bottom=.145, wspace=.16, hspace=.26)
    heading(fig, "Uniform antiferromagnetic Potts chain",
            r"Staggered two-cell RG   ·   $J_r=-r^{-a}/T$   ·   64 transformations with a power-law tail")
    for q, ax in zip(range(2, 6), axes.flat, strict=True):
        data = table[table["q"] == q]
        a, temperature = np.unique(data["a"]), np.unique(data["T"])
        values = np.log10(data["norm64"].reshape(len(a), len(temperature)).T.clip(1e-12))
        im = ax.pcolormesh(a, temperature, values, shading="auto", cmap="cividis", vmin=-12, vmax=0)
        ax.axvspan(.7, 1., facecolor="none", hatch="///", edgecolor="#d1cacc", lw=0)
        ax.axvline(1, lw=1, color="white", alpha=.8)
        ax.set_yscale("log")
        ax.set_xlim(.7, 3)
        ax.set_ylim(.02, 4)
        ax.set_title(rf"$q={q}$", loc="left", weight="bold", size=12)
        ax.set_yticks([.02, .05, .1, .2, .5, 1, 2, 4], ["0.02", "0.05", "0.1", "0.2", "0.5", "1", "2", "4"])
        ax.spines[["top", "right"]].set_visible(False)
    for ax in axes[1]:
        ax.set_xlabel("Interaction exponent a")
    for ax in axes[:, 0]:
        ax.set_ylabel("Temperature T")
    bar = fig.colorbar(im, cax=fig.add_axes([.905, .209, .019, .555]), ticks=range(-12, 1, 2))
    bar.set_label(r"$\log_{10}(\max_r |J_r^{(64)}|)$")
    fig.text(.055, .046, "Hatching marks the formal recursion at a ≤ 1. "
             r"In the sampled $a>1$ region all flows reach $10^{-2}$ or lower by step 128.",
             size=10, color=INK)
    fig.savefig(ROOT / "figures/af_rg_map.png", dpi=190)
    plt.close(fig)


def scaling():
    table = read("af_structure_factor.csv")
    fig, axes = plt.subplots(2, 4, figsize=(14.1, 7), sharex=True, sharey="row")
    fig.subplots_adjust(left=.081, right=.976, top=.807, bottom=.13, wspace=.16, hspace=.16)
    heading(fig, "Does antiferromagnetic order survive as the chain grows?",
            r"Periodic-chain Monte Carlo at $a=1.5$   ·   Colors in each panel run from shorter to longer rings")
    for q, column in zip(range(2, 6), axes.T, strict=True):
        data = table[(table["a"] == 1.5) & (table["q"] == q)]
        top, bottom = column
        for color, n in zip(COLORS, np.unique(data["N"])):
            series = data[data["N"] == n]
            top.errorbar(series["T"], series["S_q"]/n, series["S_q_se"]/n, color=color,
                         marker=".", ms=4.5, lw=1.55, label=f"{int(n)}")
            bottom.plot(series["T"], series["R_q"], color=color, marker=".", ms=4.5, lw=1.55)
        top.set_title(rf"$q={q}$", loc="left", weight="bold", pad=7)
        top.set_yscale("log")
        top.set_ylim(.0015, 1.35)
        top.legend(title="N", frameon=False, loc="upper right", fontsize=8, labelspacing=.15, ncol=2)
        bottom.axhline(0, lw=.85, color="#81939c")
        bottom.axhline(.5, lw=.85, ls=":", color="#81939c")
        bottom.set_ylim(-.17, 1.09)
        bottom.set_xlabel("Temperature T")
        for ax in column:
            ax.spines[["top", "right"]].set_visible(False)
            ax.set_xscale("log")
            ax.set_xticks([.02, .05, .1, .2, .5, 1., 2.], ["0.02", "0.05", "0.1", "0.2", "0.5", "1", "2"])
            ax.set_xlim(.019, 2.3)
            ax.grid(axis="y", color="#dfe7ed", linewidth=.8)
            ax.set_axisbelow(True)
    axes[0, 0].set_ylabel(r"$S(2pi/q)/N$")
    axes[1, 0].set_ylabel(r"Correlation ratio $R_q$")
    fig.text(.055, .035, r"Error bars show block standard errors. The dotted $R_q=0.5$ guide tracks a finite-size crossover.",
             size=9.5, color=INK)
    fig.savefig(ROOT / "figures/af_size_scaling.png", dpi=190)
    plt.close(fig)


if __name__ == "__main__":
    rg_map()
    scaling()
