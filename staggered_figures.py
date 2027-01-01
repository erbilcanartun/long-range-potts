"""Render the ten-step staggered flow and transition comparisons."""
import csv

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from staggered_scan import COLORS, MODELS, ROOT, STEPS, trajectory


A = 1.5
INK = "#192d40"
STEPS_AXIS = np.arange(STEPS + 1)


def style(axes):
    for ax in axes.flat:
        ax.grid(axis="y", color="#dce5ec", linewidth=.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color("#8da0af")


def finish(fig, title, subtitle, filename):
    fig.text(.055, .958, title, size=19, weight="bold", color=INK, va="top")
    fig.text(.055, .91, subtitle, size=10.5, color=INK, va="top")
    fig.savefig(ROOT / "figures" / filename, dpi=190)
    plt.close(fig)


def histories(j, alternating=False):
    values = {}
    for name, q, ising in MODELS:
        rows = trajectory(q, ising, A, j, "tail", alternating)
        values[name] = np.array(list(rows))
    np.testing.assert_allclose(values["Potts q=2"], values["Ising"], atol=2e-10, rtol=2e-10)
    return values


def all_flows():
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.6), sharex=True)
    fig.subplots_adjust(left=.09, right=.965, top=.835, bottom=.15, hspace=.34, wspace=.25)
    style(axes)
    for ax, j in zip(axes.flat, (2.8, 5., -2.8, -8.), strict=True):
        rows = histories(j)
        for (name, _, ising), color in zip(MODELS, COLORS, strict=True):
            ax.plot(STEPS_AXIS, rows[name][:, 0], color=color,
                    ls="none" if ising else "-", lw=2.1,
                    marker="o" if ising else ".", mfc="white" if ising else color,
                    ms=4 if ising else 5)
        interaction = "Ferromagnetic" if j > 0 else "Uniform antiferromagnetic"
        ax.set_title(f"{interaction}   ·   J = {j:g}", loc="left", weight="bold")
        if j > 0:
            ax.set_yscale("log")
        else:
            ax.axhline(0, lw=.8, color="#7b8a95")
            ax.set_xlabel("RG step")
        ax.set_ylabel(r"$J_1$  (Ising shown as $2K_1$)")
        ax.set_xticks(np.arange(0, STEPS + 1, 2))
    legend = [Line2D([], [], color=color, label=name, lw=2.3 if not ising else 0,
                     marker="o" if ising else None, mfc="white")
              for (name, _, ising), color in zip(MODELS, COLORS, strict=True)]
    fig.legend(handles=legend, loc="lower center", ncol=5, frameon=False,
               bbox_to_anchor=(.5, .03))
    finish(fig, "Ten staggered RG steps",
           r"$a=1.5$   ·   Potts $q=2$–$5$ and independent Ising traces   ·   $J$ denotes the bare nearest bond",
           "staggered_model_flows.png")


def af_examples():
    fig, axes = plt.subplots(1, 3, figsize=(13.4, 5.4), sharex=True)
    fig.subplots_adjust(left=.075, right=.975, top=.763, bottom=.22, wspace=.30)
    style(axes)
    examples = [(False, -1., "Uniform AF", "Decay"),
                (True, -1., "Alternating signs", "Decay"),
                (True, -3.5, "Alternating signs", "Néel growth")]
    for ax, (alternating, j, profile, outcome) in zip(axes, examples, strict=True):
        curves = {}
        for ising in (False, True):
            curves[ising] = np.array(list(trajectory(2, ising, A, j, "tail", alternating)))
        np.testing.assert_allclose(curves[False], curves[True], atol=2e-10, rtol=2e-10)
        for r, color in enumerate(COLORS[:3]):
            ax.plot(STEPS_AXIS, curves[False][:, r], lw=2.3, color=color)
            ax.plot(STEPS_AXIS, curves[True][:, r], ls="none", markevery=2,
                    marker="o", mfc="white", mew=1.1, mec=color, ms=4)
        ax.axhline(0, lw=.8, color="#7b8a95")
        ax.set_title(f"{profile}   ·   {outcome}\n"
                     rf"$J={j:g}$   ·   $T={1/abs(j):.3g}$",
                     loc="left", weight="bold", size=11, linespacing=1.55)
        if outcome == "Néel growth":
            ax.set_yscale("symlog", linthresh=1)
        ax.set_xlabel("RG step")
        ax.set_xticks(np.arange(0, STEPS + 1, 2))
    axes[0].set_ylabel(r"$J_r$  (Ising shown as $2K_r$)")
    fig.legend(handles=[
        *(Line2D([], [], lw=2.5, color=c, label=f"Distance {r}") for r, c in enumerate(COLORS[:3], 1)),
        Line2D([], [], ls="none", marker="o", mfc="white", mec=INK, label="Independent Ising"),
    ], frameon=False, ncol=4, loc="lower center", bbox_to_anchor=(.5, .034))
    finish(fig, "Disorder and Néel growth in the two-state chain",
           r"$a=1.5$   ·   Alternating profile has negative odd bonds and positive even bonds   ·   $T=1/|J|$",
           "staggered_af_examples.png")


def critical():
    with (ROOT / "data/staggered_critical_10.csv").open() as stream:
        table = list(csv.DictReader(stream))
    fig, axes = plt.subplots(2, 1, sharex=True, figsize=(11, 8),
                             gridspec_kw={"height_ratios": [3, 1]})
    ax, delta = axes
    fig.subplots_adjust(left=.102, right=.965, top=.823, bottom=.105, hspace=.13)
    style(axes)
    for (name, _, ising), color in zip(MODELS, COLORS, strict=True):
        rows = [row for row in table if row["model"] == name and row["profile"] == "ferromagnetic"]
        a = np.array([float(row["a"]) for row in rows])
        full, tail = [np.array([float(row[key] or "nan") for row in rows])
                      for key in ("Tc_shrinking", "Tc_tail")]
        ax.plot(a, tail, ls="none" if ising else "-", lw=2.1, color=color,
                marker="x" if ising else None, ms=4, markevery=3 if ising else None)
        if not ising:
            ax.plot(a, full, ls="none", marker="o", color=color, mfc="white", ms=4.5)
            delta.plot(a, 100 * (full / tail - 1), color=color, marker=".", lw=1.25, ms=4)
    for panel in axes:
        panel.axvspan(.7, 1, color="#f4eadd", zorder=-1)
        panel.set_xlim(.7, 2.01)
    ax.set_yscale("log")
    ax.set_ylabel(r"$T_c$  (Potts units)")
    ax.text(.016, .044, "Shaded area shows formal RG at a ≤ 1",
            transform=ax.transAxes, color="#684918", fontsize=9)
    delta.set_ylabel("Relative difference (%)")
    delta.set_xlabel("Interaction-range exponent a")
    delta.axhline(0, color="#6c7d89", lw=.85)
    delta.set_yscale("symlog", linthresh=.003)
    delta.set_xticks(np.arange(7, 21)/10)
    legend = [Line2D([], [], color=color, label=name, lw=0 if ising else 2,
                     marker="x" if ising else None)
              for (name, _, ising), color in zip(MODELS, COLORS, strict=True)]
    legend.append(Line2D([], [], ls="none", marker="o", mfc="white", mec=INK,
                         label="Shrinking range"))
    fig.legend(handles=legend, ncol=6, loc="upper center", frameon=False,
               bbox_to_anchor=(.51, .883), columnspacing=1.35)
    finish(fig, "Critical temperature with two treatments of distant bonds",
           r"10 steps   ·   Lines: power-law tail   ·   Circles: shrinking range   ·   Ising and q=2 Néel line coincide with q=2 FM",
           "staggered_critical_10.png")


if __name__ == "__main__":
    all_flows()
    af_examples()
    critical()
