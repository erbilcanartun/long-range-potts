"""Render the Potts and Ising comparison figures from the RG and scan tables."""
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from potts_rg import flow

ROOT = Path(__file__).parent
OUT = ROOT / "figures"
COLORS = ["#206199", "#00877b", "#d06a1b", "#843d80", "#ac3345"]
INK = "#192d40"
A = 1.5


def canvas(title, subtitle, rows=2):
    fig, axes = plt.subplots(rows, 2, figsize=(11, 8 if rows == 2 else 5.5), squeeze=False)
    fig.subplots_adjust(left=.085, right=.977, bottom=.125 if rows == 2 else .19,
                        top=.82 if rows == 2 else .74, wspace=.23, hspace=.39)
    fig.text(.045, .957, title, fontsize=19, weight="bold", va="top")
    fig.text(.045, .892 if rows == 2 else .87, subtitle, fontsize=11, va="top")
    for ax in axes.flat:
        ax.grid(axis="y", color="#dde4ea", linewidth=.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.margins(x=.025)
    return fig, axes


def finish(fig, handles, name):
    fig.legend(handles=handles, loc="lower center", ncol=len(handles),
               frameon=False, bbox_to_anchor=(.5, .01), columnspacing=2)
    fig.savefig(OUT / name, dpi=190)
    plt.close(fig)


def flows(single):
    if single:
        title = "One initial coupling, three distances"
        subtitle = r"$a=1.5$   ·   $|J|=2.8$   ·   $T=1/|J|=0.357$   ·   Open circles show the Ising calculation for $q=2$."
        labels = [r"$r=1$", r"$r=2$", r"$r=3$"]
        values = [2.8]
    else:
        title = "Flows from different starting couplings"
        subtitle = r"$a=1.5$   ·   The upper panels use a logarithmic scale. The lower panels retain the sign of $J_1$."
        values = [.75, 2., 2.8, 4.]
        labels = [rf"$|J|={j:g}$" for j in values]
    fig, axes = canvas(title, subtitle)
    for col, q in enumerate([2, 3]):
        for row, sign in enumerate([1, -1]):
            ax = axes[row, col]
            phase = "Ferromagnetic" if sign == 1 else "Antiferromagnetic"
            ax.set_title(f"{phase}   ·   q = {q}", loc="left", weight="bold", pad=9)
            n = 12 if single or row else 30
            for k, magnitude in enumerate(values):
                initial = sign * magnitude
                curves = np.array(list(flow(q, A, initial, n, 128)))
                if q == 2:
                    spins = 2 * np.array(list(flow(2, A, initial / 2, n, 128, ising=True)))
                    np.testing.assert_allclose(curves, spins, atol=2e-10, rtol=2e-10)
                for index in range(3 if single else 1):
                    color = COLORS[index if single else k]
                    ax.plot(curves[:, index], color=color, lw=2.2, marker="." if q == 3 else None)
                    if q == 2:
                        ax.plot(spins[:, index], ls="none", marker="o", mfc="white",
                                mec=color, mew=1.25, ms=4.6, markevery=2)
            ax.set_xticks(np.arange(0, n+1, 2 if n == 12 else 5))
            ax.set_ylabel(r"$J_r^{(n)}$" if single else r"$J_1^{(n)}$")
            if row == 0:
                ax.set_yscale("log")
                if not single:
                    ax.set_ylim(1e-7, 2e8)
                    ax.set_yticks(10.**np.arange(-6, 9, 3))
            else:
                ax.axhline(0, lw=1, color="#7b8a95")
                ax.set_xlabel("RG step n")
    handles = [Line2D([], [], lw=2.5, color=c, label=l) for c, l in zip(COLORS, labels)]
    handles.append(Line2D([], [], ls="none", marker="o", mec=INK, mfc="white", label=r"Ising $2K_r^{(n)}$"))
    finish(fig, handles, "single_flow.png" if single else "flows.png")


def critical():
    data = np.genfromtxt(ROOT / "data/critical.csv", delimiter=",", names=True)
    fig, axes = canvas("Ferromagnetic transition temperature",
                       r"$T_c=1/J_c$   ·   Two-cell RG, 192 steps, 128 distances   ·   Monte Carlo data from Luijten & Blöte (1997)", 1)
    for col, ax in enumerate(axes[0]):
        ax.set_title("Full scan" if col == 0 else "Summable interactions", loc="left",
                     weight="bold", pad=10)
        for q, color in ((2, COLORS[0]), (3, COLORS[2])):
            series = data[data["q"] == q]
            if col:
                series = series[series["a"] > 1]
            ax.plot(series["a"], series["Tc"], color=color, lw=2.4, label=f"Potts  q = {q}")
            if q == 2:
                ax.plot(series["a"], .5 / series["Kc_Ising"], marker="o", ms=5, ls="none",
                        mec=INK, mfc="white", label=r"Ising $1/(2K_c)$")
        ax.set_xlabel("Decay exponent a")
        ax.set_ylabel(r"$T_c$  (Potts units)")
        if col == 0:
            ax.axvspan(.8, 1., color="#f6ecdf", zorder=-1)
            ax.set_yscale("log")
            # Luijten & Bloete, Phys. Rev. B 56, 8945 (1997), Table II, d=1.
            mc_a = np.array([1.1, 1.2, 1.25, 1.3, 1.4, 1.5])
            mc_k = np.array([.0476168, .0922314, .1141417, .136110, .181150, .229155])
            ax.plot(mc_a, .5 / mc_k, "D", color=COLORS[1], markersize=5,
                    label="Ising MC (Table II)")
            ax.set_ylim(.095, 14)
            ax.set_yticks([.1, .2, .5, 1, 2, 5, 10], ["0.1", "0.2", "0.5", "1", "2", "5", "10"])
            ax.set_xticks(np.arange(.8, 2.01, .2))
        else:
            ax.set_ylim(0, 1.55)
            ax.set_xticks([1.05, 1.2, 1.4, 1.6, 1.8, 2.])
    handles = axes[0, 0].get_legend_handles_labels()[0]
    handles.append(mpl.patches.Patch(color="#f6ecdf", label=r"Formal RG ($a\leq 1$)"))
    finish(fig, handles, "critical_temperature.png")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    mpl.rcParams.update({"text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": "#9cadb8",
                         "xtick.color": INK, "ytick.color": INK, "font.size": 10.5})
    flows(True)
    flows(False)
    critical()
