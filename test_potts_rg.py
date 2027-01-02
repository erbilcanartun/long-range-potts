"""Checks against the microscopic trace, Ising spins, and the full distance tree."""
import unittest
from itertools import combinations, product
from math import exp, log
from pathlib import Path

import numpy as np

from potts_rg import (NoTransitionBracket, critical_coupling, flow, kernels, positions,
                      projection, shrinking_flow, step)


def direct_trace(q, bonds, r):
    sites = [-2, 0, 2, 3*r-2, 3*r, 3*r+2]
    matrix = np.zeros((q, q))
    for s in product(range(q), repeat=6):
        energy = sum(bonds[abs(sites[i] - sites[j]) - 1]
                     for i, j in combinations(range(6), 2) if s[i] == s[j])
        winners = []
        for block in (s[:3], s[3:]):
            counts = np.bincount(block, minlength=q)
            winners.append(np.flatnonzero(counts == counts.max()))
        for left, right in product(*winners):
            matrix[left, right] += exp(energy) / (len(winners[0]) * len(winners[1]))
    return log(matrix[0, 0] / matrix[0, 1])


class TestRG(unittest.TestCase):
    def test_geometry(self):
        sites = [site for r in range(12) for site in positions(r+1)[3:]]
        self.assertEqual(len(set(sites)), 36)
        self.assertEqual(positions(1), (1, 3, 5, 4, 6, 8))
        self.assertEqual(positions(2)[3:], (7, 9, 11))

    def test_projection(self):
        for q in (2, 3, 4):
            for cell in product(range(q), repeat=3):
                self.assertAlmostEqual(sum(projection(cell, c) for c in range(q)), 1)
        self.assertEqual(projection((1, 2, 0), 0), 1/3)

    def test_trace(self):
        bonds = np.random.default_rng(81).uniform(-1, 1, 13)
        for q in (2, 3):
            expected = [direct_trace(q, bonds, r) for r in (1, 2, 3)]
            np.testing.assert_allclose(step(bonds, q, 3), expected, atol=1e-13, rtol=0)
            np.testing.assert_allclose(step(np.zeros(13), q, 3), 0, atol=1e-14)

    def test_color_pattern_multiplicities(self):
        # q=6 permits all six microscopic spins to be distinct.
        bonds = np.random.default_rng(25).uniform(-2, 1, 7)
        self.assertAlmostEqual(step(bonds, 6, 1)[0], direct_trace(6, bonds, 1), places=12)
        for q in (8, 64):
            for _, log_weights in kernels(q):
                self.assertAlmostEqual(np.exp(log_weights).sum() / q**4, 1.)
            self.assertAlmostEqual(step(np.zeros(7), q, 1)[0], 0.)

    def test_ising(self):
        for J in (-8, -1, 1, 2.8):
            potts = np.array(list(flow(2, 1.5, J, 12)))
            ising = np.array(list(flow(2, 1.5, J/2, 12, ising=True)))
            np.testing.assert_allclose(potts, 2*ising, atol=1e-11, rtol=1e-11)

    def test_period_two_gauge_equivalence(self):
        for simulate in (flow, shrinking_flow):
            for ising in (False, True):
                positive = simulate(2, 1.5, 3.5, 4, ising=ising)
                alternating = simulate(2, 1.5, -3.5, 4, ising=ising, alternating=True)
                for baseline, neel in zip(positive, alternating, strict=True):
                    signs = np.ones(baseline.size)
                    signs[::2] = -1
                    np.testing.assert_allclose(neel, baseline * signs, atol=1e-12, rtol=1e-12)

    def test_weak_coupling_below_decay_threshold_can_grow(self):
        from potts_rg import growth_crossing

        def trajectory(initial):
            yield [0, initial]
            yield [0, initial * (1.5 if initial > .003 else .4)]

        self.assertAlmostEqual(growth_crossing(trajectory), .003, places=7)

    def test_short_range(self):
        for J in (-4., -1., 1., 4.):
            bonds = np.zeros(16)
            bonds[0] = J
            for _ in range(100):
                bonds[:4] = step(bonds, 2, 4)
            self.assertLess(np.max(abs(bonds)), 1e-9)

    def test_tail_against_six_full_steps(self):
        sizes = [6 * 3**k - 2 for k in range(6, -1, -1)]
        for q in (2, 3):
            for J in (-3., 1., 3.):
                bonds = J * np.arange(1, sizes[0]+1)**(-1.5)
                for size in sizes[1:]:
                    bonds = step(bonds, q, size)
                result = list(flow(q, 1.5, J, 6, 128))[-1]
                np.testing.assert_allclose(result[:4], bonds, atol=5e-4, rtol=0)

    def test_shrinking_range(self):
        rows = list(shrinking_flow(2, 1.5, 2.4))
        self.assertEqual([len(row) for row in rows],
                         [472390, 157462, 52486, 17494, 5830, 1942, 646, 214, 70, 22, 6])
        np.testing.assert_allclose(rows[-1][:2], [18.48660096, .56381946], atol=1e-8)
        with self.assertRaises(NoTransitionBracket):
            critical_coupling(2, .7)

    def test_transition(self):
        for q in (2, 3):
            jc = critical_coupling(q, 1.5)
            if q == 2:
                self.assertAlmostEqual(jc, 2*critical_coupling(2, 1.5, ising=True), places=7)
            low, high = [list(flow(q, 1.5, jc * factor, 192, 128))[-1] for factor in (.99, 1.01)]
            self.assertLess(np.max(abs(low)), 1e-8)
            self.assertGreater(high[1], 100)

    def test_scan_brackets(self):
        table = Path(__file__).parent / "data/critical.csv"
        for row in np.genfromtxt(table, delimiter=",", names=True):
            q, a, jc = int(row["q"]), row["a"], row["Jc"]
            if q == 2:
                self.assertLess(abs(jc - 2 * row["Kc_Ising"]), 2e-8)
            for factor in (.99, 1.01):
                with self.subTest(q=q, a=a, factor=factor):
                    for bonds in flow(q, a, factor * jc, 1024, 128):
                        if np.max(abs(bonds)) < 1e-8 or bonds[1] > 100:
                            break
                    if factor < 1:
                        self.assertLess(np.max(abs(bonds)), 1e-8)
                    else:
                        self.assertGreater(bonds[1], 100)


if __name__ == "__main__":
    unittest.main()
