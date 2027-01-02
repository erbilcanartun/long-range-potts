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


def temperature_comparison():
    fm = np.genfromtxt(ROOT / "data/staggered_critical_10.csv", names=True,
                       delimiter=",", dtype=None, encoding="utf-8")
    af = read("af_structure_factor.csv")
    fig, (critical, crossover) = plt.subplots(1, 2, figsize=(11.4, 5.6))
    fig.subplots_adjust(left=.082, right=.971, top=.765, bottom=.18, wspace=.25)
    heading(fig, "Transition and crossover temperatures in the Potts chain",
            r"$q=2,3,4,5$   ·   Staggered RG and periodic-chain Monte Carlo   ·   $T$ in units of $|J|$")

    for q, color in zip(range(2, 6), COLORS[:4], strict=True):
        data = fm[(fm["model"] == f"Potts q={q}") & (fm["profile"] == "ferromagnetic")]
        critical.plot(data["a"], data["Tc_tail"], color=color, lw=2.2, marker=".",
                      ms=4, label=rf"$q={q}$")

        ring = af[(af["q"] == q) & (af["N"] == 48*q)]
        for a in np.unique(ring["a"]):
            points = ring[ring["a"] == a]
            ratio = points["R_q"]
            crossings = np.flatnonzero((ratio[:-1] >= .5) & (ratio[1:] < .5))
            if len(crossings) == 1:
                i = crossings[0]
                temperature = np.interp(.5, ratio[i:i+2][::-1], points["T"][i:i+2][::-1])
                crossover.plot(a, temperature, marker="o", color=color, ms=7)

    critical.set_title("Ferromagnetic transition", loc="left", weight="bold")
    critical.set_ylabel(r"Critical temperature $T_c$")
    critical.set_yscale("log")
    critical.axvspan(.7, 1, color="#efe6d7", zorder=-1)
    critical.set_xlim(.7, 2.02)
    critical.set_xticks([.7, 1., 1.25, 1.5, 1.75, 2.])
    critical.text(.025, .04, r"Formal RG at $a\leq1$", transform=critical.transAxes,
                  fontsize=9, color="#705334")

    crossover.set_title("Uniform antiferromagnet", loc="left", weight="bold")
    crossover.set_ylabel(r"Crossover temperature $T_*$ at $R_q=0.5$")
    crossover.set_ylim(0, .29)
    crossover.set_xlim(1., 3.11)
    crossover.set_xticks([1.1, 1.5, 2., 3.])
    crossover.text(.035, .955, r"No finite $T_c$ detected   ·   $N=48q$",
                   transform=crossover.transAxes, va="top", size=10, color=INK)
    crossover.text(.035, .43, r"$q=4,5$ stayed below $R_q=0.5$ on this grid.",
                   transform=crossover.transAxes, fontsize=9, color=INK)

    for ax in (critical, crossover):
        ax.set_xlabel("Interaction exponent a")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#dfe7ed", linewidth=.8)
        ax.set_axisbelow(True)
    fig.legend(*critical.get_legend_handles_labels(), loc="upper center",
               bbox_to_anchor=(.52, .863), ncol=4, frameon=False)
    fig.text(.055, .049, "Left  10 RG steps with a power-law tail.   "
             "Right  Points interpolate crossings in the sampled temperature range.", color=INK, size=9.5)
    fig.savefig(ROOT / "figures/tc_vs_a_by_q.png", dpi=190)
    plt.close(fig)


def antiferromagnetic_tc():
    data = read("af_rg.csv")
    sampled = data[(data["a"] > 1) & np.isin(data["q"], [2, 3, 4, 5])]
    a_min, a_max = sampled["a"].min(), sampled["a"].max()
    t_min, t_max = sampled["T"].min(), sampled["T"].max()

    fig, ax = plt.subplots(figsize=(7.1, 4.6), layout="constrained")
    ax.fill_between([a_min, a_max], t_min, t_max, color="#dcebee", zorder=0)
    ax.set_xlim(1, 3.07)
    ax.set_ylim(.014, 5.7)
    ax.set_yscale("log")
    ax.set_yticks([.02, .05, .1, .2, .5, 1., 2., 4.],
                  ["0.02", "0.05", "0.1", "0.2", "0.5", "1", "2", "4"])
    ax.set_xticks([1., 1.5, 2., 2.5, 3.])
    ax.set_xlabel(r"Interaction exponent $a$")
    ax.set_ylabel(r"Temperature $T$ (in units of $|J|$)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#a1bac3", linewidth=.7, alpha=.45)
    ax.text(.5, .56, r"No finite $T_c$ detected", ha="center", va="center",
            transform=ax.transAxes, size=15, weight="bold", color=INK)
    ax.text(.5, .47, r"$q=2,3,4,5$", ha="center", va="center",
            transform=ax.transAxes, size=12, color=INK)
    ax.text(.5, .23, "Shaded area shows the RG scan range", ha="center", va="center",
            transform=ax.transAxes, size=9.5, color=INK)
    fig.savefig(ROOT / "figures/af_tc_vs_a.png", dpi=190)
    plt.close(fig)


if __name__ == "__main__":
    rg_map()
    scaling()
    temperature_comparison()
    antiferromagnetic_tc()
