"""Map the uniform antiferromagnet in the two-cell RG approximation."""
import csv
from itertools import islice
from pathlib import Path

import numpy as np

from potts_rg import flow, shrinking_flow

ROOT = Path(__file__).resolve().parent
COLORS = (2, 3, 4, 5)
EXPONENTS = np.r_[np.linspace(.7, 1, 7), np.linspace(1.05, 3, 40)]
TEMPERATURES = np.geomspace(.02, 4, 40)


def scan():
    rows = []
    scales = (10, 32, 64)
    for q in COLORS:
        for a in EXPONENTS:
            for temperature in TEMPERATURES:
                norms = []
                trajectory = flow(q, a, -1 / temperature, steps=128)
                for n, bonds in enumerate(trajectory):
                    if n in scales:
                        norms.append(np.max(abs(bonds)))
                    if n == 64 and (a <= 1 or norms[-1] < 1e-2):
                        break
                rows.append((q, a, temperature, *norms, n, np.max(abs(bonds)), *bonds[:3]))
        print(f"RG q={q}", flush=True)
    with (ROOT / "data/af_rg.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("q", "a", "T", "norm10", "norm32", "norm64", "steps",
                         "norm_final", "J1", "J2", "J3"))
        writer.writerows(rows)


def controls():
    rows = []
    for q in COLORS:
        for a, temperature in ((.7, .15), (1.05, .05), (1.5, .1), (2.5, .2)):
            initial = -1 / temperature
            direct = list(shrinking_flow(q, a, initial, steps=6))[-1]
            tails = [next(islice(flow(q, a, initial, steps=6, cutoff=cutoff), 6, None))[:6]
                     for cutoff in (64, 128, 256)]
            for cutoff, tail in zip((64, 128, 256), tails, strict=True):
                rows.append((q, a, temperature, cutoff, max(abs(tail - direct))))
    with (ROOT / "data/af_tail_controls.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("q", "a", "T", "cutoff", "max_difference_r1_to_r6_step6"))
        writer.writerows(rows)


if __name__ == "__main__":
    scan()
    controls()
