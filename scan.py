"""Generate finite-scale critical estimates and numerical sensitivity checks."""
from pathlib import Path
import csv

import numpy as np

from potts_rg import critical_coupling, flow


def scan():
    output = Path(__file__).parent / "data"
    output.mkdir(exist_ok=True)
    exponents = np.r_[np.arange(80, 200, 5), 198, 199, 200] / 100
    rows = []
    af_rows = []
    for a in exponents:
        for q in (2, 3):
            jc = critical_coupling(q, a, decay_threshold=1e-10)
            shorter = critical_coupling(q, a, steps=96, decay_threshold=1e-10)
            smaller = critical_coupling(q, a, cutoff=64, decay_threshold=1e-10)
            ising = critical_coupling(2, a, ising=True, decay_threshold=1e-10) if q == 2 else ""
            rows.append([q, a, jc, 1 / jc, shorter, smaller, ising])
            for initial in (-.75, -2., -2.8, -4., -8., -16.):
                trajectory = np.array(list(flow(q, a, initial, 192, 128)))
                af_rows.append([q, a, initial, np.max(abs(trajectory[96])),
                                np.max(abs(trajectory[192]))])
            print(q, a, jc, shorter, smaller, ising, flush=True)
    with (output / "critical.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["q", "a", "Jc", "Tc", "Jc_n96", "Jc_R64", "Kc_Ising"])
        writer.writerows(rows)
    with (output / "antiferromagnetic.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["q", "a", "J", "max_abs_J_n96", "max_abs_J_n192"])
        writer.writerows(af_rows)


if __name__ == "__main__":
    scan()
