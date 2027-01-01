"""Compare the original Ising figure data with the staggered q=2 calculation."""
import csv
from pathlib import Path

import numpy as np

from potts_rg import NoTransitionBracket, critical_coupling, growth_crossing, shrinking_flow


ROOT = Path(__file__).parent
TABLE = ROOT / "data/ising_comparison.csv"


def historical_ising(a, iterations):
    """Replay the contiguous K2(3) versus K2(2) test at the saved precision."""
    low, high = .001, 3.
    for _ in range(iterations):
        trial = (low + high) / 2
        # Even bonds of the staggered chain are contiguous bonds after r -> r/2.
        # 2 converts Ising K to Potts J, and 2**a restores the bare amplitude.
        rows = list(shrinking_flow(2, a, trial * 2**(1+a), steps=3, final_size=4))
        if rows[3][3] > rows[2][3]:
            high = trial
        else:
            low = trial
    return trial


def estimate(a, steps=192, shrink=False):
    try:
        if shrink:
            return growth_crossing(lambda initial: shrinking_flow(2, a, initial, steps),
                                   decay_threshold=1e-10)
        return critical_coupling(2, a, steps=steps, decay_threshold=1e-10)
    except NoTransitionBracket:
        return None


def compare():
    source = ROOT.parent / "long-range-ising-chain/data/exponents.csv"
    original = np.loadtxt(source, delimiter=",", skiprows=1, usecols=(0, 1))
    ising = dict(original)
    for a, k in original:
        # The first saved point has four extra bisections on the same interval.
        replay = historical_ising(a, 19 if a == .745 else 15)
        np.testing.assert_allclose(replay, k, rtol=0, atol=1e-13)

    controls = [.7, .74, .75, .76, .8, .9, 1., 1.2, 1.5, 1.8, 1.95, 1.99, 2.]
    grid = sorted(set(ising).union(controls, [.71, .72, .73, .735, .738, .739, .742]))
    rows = []
    for a in grid:
        jc = estimate(a)
        k = ising.get(a)
        full = short = None
        if a in controls:
            full = estimate(a, 10, shrink=True)
            short = estimate(a, 10)
        rows.append([a, k, 1/k if k else None, jc, 1/jc if jc else None,
                     2/jc if jc else None, full, short])
    with TABLE.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["a", "Kc_ising_repo", "Tc_ising_repo", "Jc_potts",
                         "Tc_potts", "Tc_potts_in_ising_units", "Jc_full10", "Jc_tail10"])
        writer.writerows(rows)


def plot():
    import matplotlib.pyplot as plt

    data = np.genfromtxt(TABLE, names=True, delimiter=",")
    a = data["a"]
    old = data["Tc_ising_repo"]
    new = data["Tc_potts_in_ising_units"]
    measured = np.isfinite(old)
    ink, blue, orange, teal = "#192c40", "#1e6096", "#b34c18", "#007970"
    fig, (ax, ratio) = plt.subplots(2, 1, figsize=(11, 8.5), sharex=True,
                                    height_ratios=(3, 1))
    fig.subplots_adjust(left=.095, right=.967, bottom=.12, top=.86, hspace=.11)
    fig.text(.065, .94, "Ferromagnetic transition in the Ising and q = 2 Potts chains",
             color=ink, size=18, weight="bold")
    fig.text(.065, .894, "Original Ising data and staggered Potts RG   ·   "
             "The two solid curves use Ising temperature units.", color=ink, size=11)
    for panel in (ax, ratio):
        panel.spines[["top", "right"]].set_visible(False)
        panel.spines[["left", "bottom"]].set_color("#92a3ae")
        panel.tick_params(colors=ink)
        panel.grid(axis="y", color="#dae3e9", linewidth=.8)
        panel.axvspan(.70, .74, color="#f0e9df", zorder=-1)
        panel.axvline(.74, ls=":", color="#846b52", lw=1.2)
        panel.set_xlim(.70, 2.005)
        panel.set_axisbelow(True)
    ax.set_yscale("log")
    ax.set_ylim(.1, 1500)
    ax.set_yticks([.1, .3, 1, 3, 10, 30, 100, 300, 1000],
                  ["0.1", "0.3", "1", "3", "10", "30", "100", "300", "1000"])
    ax.set_ylabel("Critical temperature", color=ink, size=12)
    ax.plot(a[measured], old[measured], color=blue, marker=".", ms=5, lw=2.2,
            label=r"Ising repository  ·  $1/K_c$  (48 points)")
    ax.plot(a, new, color=orange, lw=2.4,
            label=r"Potts  ·  $2/J_c$  (192 steps)")
    ax.plot(a, data["Tc_potts"], color=orange, ls="--", lw=1.6,
            label=r"Potts  ·  $1/J_c$  (original units)")
    ax.plot(a, 2/data["Jc_full10"], marker="o", mfc="white", mec=teal, mew=1.6,
            ls="none", ms=6, label=r"Potts  ·  $2/J_c$  (10 steps, shrinking range)")
    ax.legend(frameon=False, loc="upper right", fontsize=11, labelspacing=.65)
    ratio.plot(a[measured], old[measured]/new[measured], color=ink, marker=".", ms=5,
               lw=2, label="Ising / Potts in common units")
    ratio.plot(a, 2**a, color="#90785d", ls="--", lw=1.8, label=r"$2^a$  (even-distance scale)")
    ratio.set_ylabel("Ratio", color=ink, size=12)
    ratio.set_yticks([1.5, 2, 2.5, 3, 3.5, 4])
    ratio.set_ylim(1.4, 4.2)
    ratio.legend(frameon=False, loc="upper left", bbox_to_anchor=(.046, 1), fontsize=10)
    ratio.set_xticks(np.arange(7, 21)/10)
    ratio.set_xlabel("Interaction-range exponent a", color=ink, size=12)
    fig.text(.073, .028, "Shading marks the region below the original 0.74 guide. "
             "The scan found no finite crossing at 0.70. Values at a ≤ 1 are formal RG estimates.",
             color=ink, size=9.1)
    fig.savefig(ROOT / "figures/ising_comparison.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    compare()
    plot()
