"""Extend the uniform antiferromagnetic survey to higher q."""
import argparse
import csv
from pathlib import Path

import numpy as np

from potts_rg import flow, shrinking_flow


ROOT = Path(__file__).resolve().parent
Q_VALUES = (*range(6, 17), 20, 24, 32, 48, 64)
EXPONENTS = (.70, .74, .8, .9, 1., 1.01, 1.05, 1.1, 1.2, 1.35, 1.5, 1.65,
             1.8, 2., 2.25, 2.5, 2.75, 3., 3.5, 4., 5.)
TEMPERATURES = np.geomspace(1e-5, 8., 37)


def write_data(name, headings, data):
    with (ROOT / "data" / name).open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(headings)
        writer.writerows(data)


def rg_scan():
    rows = []
    for q in Q_VALUES:
        for a in EXPONENTS:
            for temperature in TEMPERATURES:
                for n, bonds in enumerate(flow(q, a, -1/temperature, steps=128)):
                    norm = np.max(abs(bonds))
                    if n == 10:
                        norm10 = norm
                    if n >= 10 and norm < 1e-10:
                        break
                rows.append((q, a, temperature, norm10, n, norm, *bonds[:3]))
        print(f"High-q RG  q={q}", flush=True)
    write_data("af_high_q_rg.csv",
               ("q", "a", "T", "norm10", "steps", "norm_final", "J1", "J2", "J3"), rows)

    controls = []
    for q in (6, 16, 32, 64):
        for a, temperature in ((.74, 1e-5), (1.01, 1e-4), (1.5, .02), (3., .25)):
            start = -1/temperature
            shrinking = list(shrinking_flow(q, a, start, steps=5))[-1]
            for cutoff in (128, 256):
                tail = list(flow(q, a, start, steps=5, cutoff=cutoff))[-1][:6]
                controls.append((q, a, temperature, cutoff, max(abs(tail - shrinking))))
    write_data("af_high_q_tail_controls.csv",
               ("q", "a", "T", "cutoff", "max_difference_r1_to_r6_step5"), controls)


def cold_controls():
    rows = []
    for q in (6, 16, 32, 64):
        for a in (.74, 1.01, 1.5, 3.):
            temperature = 1e-5
            initial = -1/temperature
            exact = list(shrinking_flow(q, a, initial, steps=8))[-1]
            for cutoff in (128, 512, 2048):
                for n, bonds in enumerate(flow(q, a, initial, steps=64, cutoff=cutoff)):
                    if n == 8:
                        difference = max(abs(bonds[:6] - exact))
                rows.append((q, a, temperature, cutoff, max(abs(exact)),
                             difference, max(abs(bonds))))
    write_data("af_high_q_cold_controls.csv",
               ("q", "a", "T", "cutoff", "shrinking_norm_step8",
                "max_difference_r1_to_r6_step8", "tail_norm_step64"), rows)


def formal_controls():
    rows = []
    for q in (2, 3, 6, 8, 16, 32, 64):
        marginal_a = 2 * np.log1p(1/q) / np.log(3)
        for a in (.7 * marginal_a, 1.3 * marginal_a):
            for temperature in (.02, .2, 2.):
                for n, bonds in enumerate(flow(q, a, -1/temperature, steps=2400)):
                    if n == 2000:
                        earlier = bonds
                rows.append((q, a, temperature, *bonds[:3], max(abs(bonds)), max(abs(bonds - earlier))))
    write_data("af_formal_tail_controls.csv",
               ("q", "a", "T", "J1", "J2", "J3", "norm2400", "change_since_2000"), rows)


def mc_temperatures(q, a):
    gap_scale = (q - 1.)**(-a) + (q + 1.)**(-a) - 2 * q**(-a)
    return np.geomspace(.35 * gap_scale, .3, 32)


def mc_scan():
    from concurrent.futures import ProcessPoolExecutor
    from functools import partial
    from af_monte_carlo import interactions, run_point, sample

    cases = [(q, 1.5, periods) for q in (6, 8, 12, 16) for periods in (8, 16, 32)]
    cases += [(q, 1.1, periods) for q in (8, 16) for periods in (8, 16, 32)]
    cases += [(q, 1.5, periods) for q in (24, 32) for periods in (4, 8, 16)]
    tasks = [(q, a, periods, mc_temperatures(q, a)) for q, a, periods in cases]
    sample(interactions(12, 1.5), 6, np.array([.1, .2]), 1, False, 2, 1, 2, 1)
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = [row for task_rows in pool.map(partial(run_point, record_local_swaps=True), tasks)
                for row in task_rows]
    write_data("af_high_q_structure_factor.csv",
               ("q", "a", "N", "T", "S_q", "S_q_se", "R_q", "peak_mode", "S_max", "S_zero",
                "S_q_hot_start", "S_q_ordered_start", "min_swap", "min_adjacent_swap"), rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("method", choices=("rg", "controls", "mc"))
    args = parser.parse_args()
    if args.method == "rg":
        rg_scan()
    elif args.method == "controls":
        cold_controls()
        formal_controls()
    else:
        mc_scan()
