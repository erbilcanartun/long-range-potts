"""Ten-step comparisons for staggered Potts and Ising chains."""
import csv
from pathlib import Path

import numpy as np

from potts_rg import NoTransitionBracket, flow, growth_crossing, shrinking_flow


ROOT = Path(__file__).resolve().parent
STEPS = 10
EXPONENTS = np.sort(np.r_[np.arange(70, 201, 5), 74, 76, 78]) / 100
MODELS = [(f"Potts q={q}", q, False) for q in range(2, 6)] + [("Ising", 2, True)]
COLORS = ["#2267a1", "#bd531d", "#008575", "#844982", "#142d44"]
AF_STARTS = (-.75, -2., -2.8, -4., -8., -16.)


def trajectory(q, ising, a, j, method, alternating=False, final_size=6):
    scale = 2 if ising else 1
    options = {"ising": ising, "alternating": alternating}
    if method == "shrinking":
        rows = shrinking_flow(q, a, j / scale, STEPS, final_size, **options)
    else:
        rows = flow(q, a, j / scale, STEPS, **options)
    return rows if scale == 1 else (scale * row for row in rows)


def write_table(name, header, rows):
    with (ROOT / "data" / name).open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def transition_scan():
    rows = []
    for a in EXPONENTS:
        for name, q, ising in MODELS:
            for alternating in ((False, True) if q == 2 else (False,)):
                critical = []
                for method in ("shrinking", "tail"):
                    def trial(j):
                        signed_j = -j if alternating else j
                        return trajectory(q, ising, a, signed_j, method, alternating, final_size=2)

                    try:
                        critical.append(growth_crossing(trial, tolerance=1e-6))
                    except NoTransitionBracket:
                        critical.append(None)
                profile = "neel" if alternating else "ferromagnetic"
                results = [1 / coupling if coupling is not None else None for coupling in critical]
                rows.append([a, name, profile, *critical, *results])
        print(f"Transition scan a={a:.2f}", flush=True)
    write_table("staggered_critical_10.csv",
                ["a", "model", "profile", "Jc_shrinking", "Jc_tail", "Tc_shrinking", "Tc_tail"],
                rows)


def af_scan():
    rows = []
    for a in EXPONENTS:
        for name, q, ising in MODELS:
            for j in AF_STARTS:
                values = np.array([row[:6] for row in trajectory(q, ising, a, j, "tail")])
                rows.append([a, name, j, *values[-1, :3], np.max(abs(values[-1]))])
    write_table("staggered_uniform_af_10.csv",
                ["a", "model", "J_initial", "J1_step10", "J2_step10", "J3_step10", "max_abs_J1_to_J6"],
                rows)


if __name__ == "__main__":
    transition_scan()
    af_scan()
