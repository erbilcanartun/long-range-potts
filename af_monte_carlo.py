"""Independent finite-size test of the classical uniform AF chain."""
import csv
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
from numba import njit
from scipy.special import zeta


ROOT = Path(__file__).resolve().parent
Q_VALUES = (2, 3, 4, 5)
EXPONENTS = (1.1, 1.5, 2., 3.)
PERIODS = (12, 24, 48)
TEMPERATURES = np.geomspace(.055, 2.2, 28)
COLD_TEMPERATURES = np.r_[np.geomspace(.02, .055, 13)[:-1], TEMPERATURES]
BURN, BLOCKS, BLOCK_LENGTH, THIN = 2400, 8, 600, 12


def interactions(length, a):
    """Periodize the entire potential, discarding the constant self-image energy."""
    separation = np.arange(1, length) / length
    image_sum = np.r_[0., (zeta(a, separation) + zeta(a, 1 - separation)) / length**a]
    sites = np.arange(length)
    return image_sum[(sites[:, None] - sites[None, :]) % length]


@njit(cache=True)
def transpose_segment(weights, spins, fields, q, beta):
    """Swap two colors on a random interval. Only bonds crossing its ends change."""
    length = len(spins)
    if q >= 6:
        first = np.random.randint(length)
        width = np.random.randint(2, max(3, length // 5))
        if np.random.random() < .75:
            # The chosen adjacent pair is inside the interval. Its unordered
            # color pair is the same in the reverse proposal.
            site = (first + np.random.randint(width - 1)) % length
            color_a, color_b = spins[site], spins[(site + 1) % length]
            if color_a == color_b:
                return 0.
        else:
            color_a = np.random.randint(q)
            color_b = (color_a + np.random.randint(1, q)) % q
    else:
        color_a = np.random.randint(q)
        color_b = (color_a + np.random.randint(1, q)) % q
        first = np.random.randint(length)
        width = np.random.randint(2, max(3, length // 5))
    delta_e = 0.
    for i in range(width):
        site = (first + i) % length
        old = spins[site]
        if old != color_a and old != color_b:
            continue
        new = color_a + color_b - old
        for j in range(width, length):
            other = (first + j) % length
            if spins[other] == new:
                delta_e += weights[site, other]
            elif spins[other] == old:
                delta_e -= weights[site, other]
    if delta_e > 0 and np.random.random() >= np.exp(-beta * delta_e):
        return 0.
    for i in range(width):
        site = (first + i) % length
        old = spins[site]
        if old == color_a or old == color_b:
            new = color_a + color_b - old
            spins[site] = new
            fields[old] -= weights[site]
            fields[new] += weights[site]
    return delta_e


@njit(cache=True)
def sample(weights, q, temperatures, seed, ordered, burn, blocks, block_length, thin):
    """Metropolis sweeps, with neighboring-temperature swaps each sweep."""
    np.random.seed(seed)
    length = len(weights)
    replicas = len(temperatures)
    beta = 1 / temperatures
    spins = np.empty((replicas, length), dtype=np.uint8)
    fields = np.zeros((replicas, q, length))
    energies = np.zeros(replicas)
    for replica in range(replicas):
        for i in range(length):
            spins[replica, i] = i % q if ordered else np.random.randint(q)
        for i in range(length):
            color = spins[replica, i]
            fields[replica, color] += weights[i]
        for i in range(length):
            energies[replica] += fields[replica, spins[replica, i], i] / 2

    positions = np.arange(replicas)
    swaps = np.zeros(replicas - 1)
    snapshots = np.empty((blocks * (block_length // thin), replicas, length), dtype=np.uint8)
    for sweep in range(burn + blocks * block_length):
        for k in range(replicas):
            replica = positions[k]
            for _ in range(length):
                i = np.random.randint(length)
                old = spins[replica, i]
                new = (old + np.random.randint(1, q)) % q
                delta_e = fields[replica, new, i] - fields[replica, old, i]
                if delta_e <= 0 or np.random.random() < np.exp(-beta[k] * delta_e):
                    spins[replica, i] = new
                    fields[replica, old] -= weights[i]
                    fields[replica, new] += weights[i]
                    energies[replica] += delta_e
            for _ in range(length // 4):
                i = np.random.randint(length)
                j = (i + 1) % length
                old, new = spins[replica, i], spins[replica, j]
                if old == new:
                    continue
                delta_e = (fields[replica, new, i] - fields[replica, old, i]
                           + fields[replica, old, j] - fields[replica, new, j] - 2 * weights[i, j])
                if delta_e <= 0 or np.random.random() < np.exp(-beta[k] * delta_e):
                    spins[replica, i], spins[replica, j] = new, old
                    fields[replica, old] += weights[j] - weights[i]
                    fields[replica, new] += weights[i] - weights[j]
                    energies[replica] += delta_e
            energies[replica] += transpose_segment(
                weights, spins[replica], fields[replica], q, beta[k])

        for k in range(sweep % 2, replicas - 1, 2):
            left, right = positions[k], positions[k + 1]
            log_ratio = (beta[k] - beta[k + 1]) * (energies[left] - energies[right])
            if log_ratio >= 0 or np.random.random() < np.exp(log_ratio):
                positions[k], positions[k + 1] = right, left
                if sweep >= burn:
                    swaps[k] += 1
        if sweep >= burn and (sweep - burn) % thin == 0:
            index = (sweep - burn) // thin
            for k in range(replicas):
                snapshots[index, k] = spins[positions[k]]
    return snapshots, swaps / (blocks * block_length / 2)


def structure_factor(spins, q):
    length = spins.shape[-1]
    power = sum(abs(np.fft.rfft(spins == color, axis=-1))**2 for color in range(q))
    power[..., 0] -= length**2 / q
    return power * q / (length * (q - 1))


def run_point(task, *, record_local_swaps=False):
    q, a, periods, temperatures = task
    length = q * periods
    weights = interactions(length, a)
    duration = 2 if q == 2 and periods >= 96 else 1
    blocks = []
    swap_rates = []
    for start in (False, True):
        seed = 50203 + 2 * (10000*q + 100*int(round(a*10)) + periods) + int(start)
        snapshots, swaps = sample(weights, q, temperatures, seed, start, BURN * duration,
                                  BLOCKS, BLOCK_LENGTH * duration, THIN)
        power = structure_factor(snapshots, q)
        blocks.append(power.reshape(BLOCKS, -1, *power.shape[1:]).mean(axis=1))
        swap_rates.append(swaps)
    data = np.array(blocks)
    mean = data.mean(axis=(0, 1))
    stderr = data.reshape(-1, *mean.shape).std(axis=0, ddof=1) / np.sqrt(2 * BLOCKS)
    # At q=2 k0 is Nyquist, so the two side bins have identical power.
    right = min(periods + 1, length - periods - 1)
    peak = mean[:, periods]
    side = (mean[:, periods - 1] + mean[:, right]) / 2
    hot, cold = data.mean(axis=1)[:, :, periods]
    rows = []
    least_swap = np.min(swap_rates, axis=0)
    for k, temperature in enumerate(temperatures):
        row = (q, a, length, temperature, peak[k], stderr[k, periods],
               1 - side[k]/peak[k], np.argmax(mean[k, 1:])+1,
               mean[k, 1:].max(), mean[k, 0], hot[k], cold[k], least_swap.min())
        if record_local_swaps:
            row += (least_swap[max(0, k-1):k+1].min(),)
        rows.append(row)
    print(f"MC q={q}, a={a:g}, N={length}, swap={least_swap.min():.2f}", flush=True)
    return rows


def scan():
    tasks = [(q, a, periods, COLD_TEMPERATURES if q >= 3 and a == 1.5 else TEMPERATURES)
             for q, a, periods in product(Q_VALUES, EXPONENTS, PERIODS)]
    # Larger Ising rings resolve the drift of the apparently ordered crossover.
    longer_temperatures = TEMPERATURES[TEMPERATURES >= .10]
    tasks += [(2, 1.5, periods, longer_temperatures) for periods in (96, 192)]
    tasks += larger_three_color_tasks()
    # Compile before workers start so the shared cache is ready.
    sample(interactions(6, 1.5), 2, TEMPERATURES[:2], 1, False, 2, 1, 2, 1)
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = [row for task_rows in pool.map(run_point, tasks) for row in task_rows]
    with (ROOT / "data/af_structure_factor.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("q", "a", "N", "T", "S_q", "S_q_se", "R_q", "peak_mode", "S_max", "S_zero",
                         "S_q_hot_start", "S_q_ordered_start", "min_swap"))
        writer.writerows(rows)


def larger_three_color_tasks():
    temperatures = COLD_TEMPERATURES[(COLD_TEMPERATURES >= .025) & (COLD_TEMPERATURES <= .6)]
    return [(3, 1.5, periods, temperatures) for periods in (96, 192)]


if __name__ == "__main__":
    scan()
