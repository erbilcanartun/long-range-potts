"""Two-cell real-space RG for a power-law Potts chain. Arrays start at r=1."""
from collections import Counter
from functools import lru_cache
from itertools import product
import argparse

import numpy as np


def positions(r):
    """One-based physical sites of two staggered cells at coarse separation r."""
    if r < 1 or int(r) != r:
        raise ValueError("r must be a positive integer")
    start = 3 * r + 1
    return (1, 3, 5, start, start + 2, start + 4)


def projection(cell, color):
    count = cell.count(color)
    if len(set(cell)) == 3:
        return count / 3
    return float(count >= 2)


@lru_cache(None)
def kernels(q, ising=False):
    """Collect terms with identical pair counts before evaluating Boltzmann sums."""
    if not isinstance(q, int) or q < 2 or (ising and q != 2):
        raise ValueError("Use integer q >= 2, or q=2 for the Ising reference")
    if ising:
        return ising_kernels()
    states = list(product(range(q), repeat=3))
    groups = []
    for color in (0, 1):
        weighted = [(s, projection(s, color)) for s in states]
        groups.append([(s, weight) for s, weight in weighted if weight])
    terms = []
    for group in groups:
        weights = Counter()
        for (left, wl), (right, wr) in product(groups[0], group):
            # Two internal distances and five offsets around the cell separation.
            near = sum((s[0] == s[1]) + (s[1] == s[2]) for s in (left, right))
            far = sum(s[0] == s[2] for s in (left, right))
            counts = [near, far] + [0] * 5
            for i, j in product(range(3), repeat=2):
                counts[4 + j - i] += left[i] == right[j]
            weights[tuple(counts)] += wl * wr
        counts = np.array(list(weights), dtype=float)
        terms.append((counts.T, np.log(list(weights.values()))))
    return terms


def ising_kernels():
    """Independent spin-product trace with sign-of-sum projection."""
    plus = [s for s in product((-1, 1), repeat=3) if sum(s) > 0]
    result = []
    for sign in (1, -1):
        rows = []
        for left, right in product(plus, repeat=2):
            near = sum(s[1] * (s[0] + s[2]) for s in (left, right))
            far = sum(s[0] * s[2] for s in (left, right))
            cross = np.correlate(right, left, "full") * sign
            rows.append([near, far, *cross])
        result.append((np.array(rows, dtype=float).T, np.zeros(len(rows))))
    return result


@lru_cache(None)
def indices(size):
    if size < 1:
        raise ValueError("An RG step needs at least one output distance")
    sites = np.array([positions(r) for r in range(1, size + 1)])
    distances = np.abs(sites[:, 3, None] - 1 + np.arange(-4, 5, 2))
    return np.column_stack((np.full(size, 2), np.full(size, 4), distances)) - 1


def step(couplings, q, size, *, ising=False):
    """Trace out two cells at each distance 1..size with full input support."""
    bonds = np.asarray(couplings, dtype=float)
    lookup = indices(size)
    if bonds.ndim != 1 or len(bonds) <= lookup.max():
        raise ValueError("Insufficient distances for the requested RG step")
    local = bonds[lookup]
    logs = []
    for counts, weights in kernels(q, ising):
        energy = local @ counts + weights
        peak = energy.max(axis=1)
        logs.append(peak + np.log(np.exp(energy - peak[:, None]).sum(axis=1)))
    return (logs[0] - logs[1]) / (2 if ising else 1)


def tail_factor(bonds, q, a, ising=False):
    """Linear response to a distant cell, retaining the full intracell weights."""
    j2, j4 = bonds[1], bonds[3]
    if ising:
        energies = np.array([2 * j2 + j4, -j4, -j4, -2 * j2 + j4])
        weights = np.exp(energies - energies.max())
        moment = weights @ [3, 1, 1, 1] / weights.sum()
        return moment**2 / 3**a
    # Conditional on coarse color 0: 000, two adjacent 0s, separated 0s, all distinct.
    energies = np.array([2 * j2 + j4, j2, j4, 0.0])
    multiplicity = np.array([1, 2 * (q - 1), q - 1, (q - 1) * (q - 2)])
    if q == 2:
        energies[3] = -np.inf
    weights = multiplicity * np.exp(energies - energies.max())
    n0 = weights @ [3, 2, 2, 1] / weights.sum()
    moment = (q * n0 - 3) / (q - 1)
    return moment**2 / 3**a


def flow(q, a, J, steps=16, cutoff=128, *, ising=False):
    """Yield the signed coupling vector at each scale, including the bare vector."""
    if not np.isfinite([J, a]).all() or a <= 0 or steps < 0 or cutoff < 4:
        raise ValueError("Expected finite J, positive a, steps >= 0 and cutoff >= 4")
    kernels(q, ising)
    distances = np.arange(1, max(positions(cutoff)), dtype=float)
    bonds = J * distances**(-a)
    amplitude = J
    yield bonds[:cutoff].copy()
    tail = distances[cutoff:]**(-a)
    for _ in range(steps):
        amplitude *= tail_factor(bonds, q, a, ising)
        bonds[:cutoff] = step(bonds, q, cutoff, ising=ising)
        bonds[cutoff:] = amplitude * tail
        if not np.isfinite(bonds).all():
            raise FloatingPointError("RG overflow, reduce the number of steps")
        yield bonds[:cutoff].copy()


def critical_coupling(q, a, steps=192, cutoff=128, *, ising=False):
    """Finite-depth FM estimate from J_2(n) = J_2(0), restricted to the scan range."""
    if not 0.8 <= a <= 2 or steps < 1:
        raise ValueError("The scan uses 0.8 <= a <= 2 and steps >= 1")

    def grows(initial):
        trajectory = flow(q, a, initial, steps, cutoff, ising=ising)
        start = next(trajectory)[1]
        for row in trajectory:
            # Stop well inside either basin to avoid overflow and cancellation.
            if row[1] < 1e-10:
                return False
            if row[1] > 100:
                return True
        return row[1] > start

    low, high = 1e-5, 16.0
    if grows(low) or not grows(high):
        raise ValueError("No growth/decay bracket for this scan")
    while high - low > 1e-8:
        mid = (high + low) / 2
        if grows(mid):
            high = mid
        else:
            low = mid
    return (low + high) / 2


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--q", type=int, required=True)
    parser.add_argument("--a", type=float, required=True)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--J", type=float, help="signed nearest-neighbor coupling")
    source.add_argument("--temperature", type=float, help="positive T in units of |exchange|")
    parser.add_argument("--af", action="store_true", help="negative exchange with --temperature")
    parser.add_argument("--steps", type=int, default=16)
    parser.add_argument("--cutoff", type=int, default=128)
    args = parser.parse_args()
    J = args.J
    if args.temperature is not None:
        if not np.isfinite(args.temperature) or args.temperature <= 0:
            parser.error("temperature must be positive and finite")
        J = (-1 if args.af else 1) / args.temperature
    elif args.af:
        parser.error("use signed --J or --temperature with --af")
    print("step,J1,J2,J3,J4")
    for n, row in enumerate(flow(args.q, args.a, J, args.steps, args.cutoff)):
        print(n, *row[:4], sep=",")
