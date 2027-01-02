# Long-range Potts chain

This study uses the Niemeyer–van Leeuwen two-cell approximation for a one-dimensional chain with q colors and no vacancies. With each pair counted once,

$$
-\beta H=\sum_{i<j} J |i-j|^{-a}\delta_{s_i,s_j}.
$$

Positive J favors equal colors. Negative J penalizes equal colors at **every** separation. In units of the magnitude of the exchange, $T=1/|J|$. The ferromagnetic phase boundary uses $T_c=1/J_c$.

## Run

From the repository root, use Python 3 with NumPy and Matplotlib. A flow prints the initial row and the first four couplings after each step. The Python generator returns all explicit distances, with index zero corresponding to distance one.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python potts_rg.py --q 2 --a 1.5 --J 2.8 --steps 12
.venv/bin/python potts_rg.py --q 3 --a 1.5 --temperature 0.5 --af --steps 12
.venv/bin/python scan.py
.venv/bin/python figures.py
.venv/bin/python -m unittest -v
```

The scan writes [ferromagnetic estimates](data/critical.csv) and [antiferromagnetic flow norms](data/antiferromagnetic.csv). The figure script reads the first table and regenerates the trajectories. The tests include the brackets of the checked-in critical table.

## Results

At $a=1.5$, the initial coupling $J=2.8$ lies between the two estimated critical couplings. For q=2, the interaction grows. For q=3, the nearest coupling first increases while the longer-distance couplings collapse, and eventually it also decays. At $J=-2.8$, both models flow toward zero. The open circles in the q=2 panels are computed using Ising spin products.

![Three distances along each trajectory](figures/single_flow.png)

![Four initial magnitudes for each sign](figures/flows.png)

The 324 negative-J runs cover two q values, 27 exponents and six magnitudes from 0.75 to 16. All reached a maximum absolute coupling below $7\times10^{-7}$ at step 192. This finite scan found no antiferromagnetic transition. A period-three pattern for q=3 need not survive a three-site majority projection with ties.

![Ferromagnetic transition temperature with Ising RG and Monte Carlo comparisons](figures/critical_temperature.png)

| a | q=2 RG Tc | q=3 RG Tc | Ising RG 1/Kc |
|---:|---:|---:|---:|
| 1.05 | 1.4670 | 0.8597 | 2.9340 |
| 1.20 | 0.8872 | 0.6007 | 1.7744 |
| 1.50 | 0.4137 | 0.3248 | 0.8273 |
| 1.80 | 0.2115 | 0.1820 | 0.4230 |
| 2.00 | 0.1223 | 0.1128 | 0.2446 |

### What the Ising comparison establishes

For q=2, $\delta_{ij}=(1+\sigma_i\sigma_j)/2$ with spins ±1. Thus $K_r=J_r/2$ at every step, up to an additive energy constant. The independent spin-product trace uses the sign of the spin sum and half the log ratio. It agrees with the Potts trace on both signs. Across the scan the maximum $|J_c-2K_c|$ is below $10^{-8}$.

The absolute transition temperatures show a large systematic discrepancy. At $a=1.5$, the Monte Carlo estimate $K_c=0.229155(6)$ gives $1/(2K_c)=2.182$ in Potts units. The present two-cell estimate is 0.414, about 81% lower. The green diamonds use the final column of Table II at $d=1$, $a=1+\sigma$. The numerical convergence checks below measure only errors within this RG approximation. [Luijten & Blöte, Phys. Rev. B 56, 8945 (1997), Eq. 17 and Table II](https://csml.northwestern.edu/resources/Reprints/prb1.pdf)

The nearest-neighbor Ising chain has no positive-temperature transition. Long-range ferromagnetic Ising interactions support a transition for $1<a\leq 2$. For $a>2$ there is no positive-temperature Ising transition. For $a\leq1$ the bare sum diverges without size-dependent normalization. The shaded points are formal recursion results. [Luijten & Blöte, Sec. II](https://csml.northwestern.edu/resources/Reprints/prb1.pdf) · [Long-range Ising phase transition](https://arxiv.org/abs/2412.07098)

## RG construction and limitations

1. Block $k$ covers $3k+1,3k+3,3k+5$. The blocks partition the infinite chain. All three sites share a sublattice, so a perfectly alternating two-color pattern remains alternating. The geometry follows Fig. 1 of the local Ising manuscript and Fig. 1 of the [Blume–Capel paper](https://doi.org/10.1016/j.physa.2026.131387).
2. A repeated color wins. For three different colors each represented color receives probability 1/3. The trace sums these weights exactly, preserving color and reflection symmetry.
3. For each coarse separation r, sum all six intracell and nine intercell bonds of the two blocks. Hold the output colors fixed at (0,0) or (0,1). Take $J'_r=\log R_r(0,0)-\log R_r(0,1)$. There is no factor of q−1. A common additive constant cancels. This is an exact trace of the isolated pair of blocks. The cluster approximation omits the surrounding blocks and interactions among larger sets of coarse spins.
4. Update distances 1 through R simultaneously. The step needs input through $3R+4$. Beyond R use the leading asymptotic $A_n r^{-a}$, starting with $A_0=J$. For a single isolated block conditioned on output color 0, let $N_0$ count its sites of color 0 and $m=(q\langle N_0\rangle-3)/(q-1)$. At large r, each cross-bond uses the same leading $A_n(3r)^{-a}$. The difference of expected equal-color counts for equal versus unequal block colors is $m^2$ by color symmetry. Linear response therefore gives $A_{n+1}=A_n m^2/3^a$. The omitted corrections at finite R are tested by doubling R and by tracing the full distance tree for six steps.
5. The positive-J scan bisects on the sign of $J_2^{(n)}-J_2^{(0)}$ with a checked bracket and coupling tolerance $10^{-8}$. That scan uses early exits below $10^{-10}$ or above 100 in the second bond. This finite-depth estimator avoids misleading transient growth of the nearest bond. For every estimate, starting 1% below or above leads to opposite basins within 1,024 steps. The critical table includes repeats at 96 instead of 192 steps and R=64 instead of 128. The maximum relative changes in Tc are 0.123% and 0.013%, respectively. The endpoint at a=2 has the largest depth sensitivity.

**Structural limitation.** For even r every distance in the cluster is even. Dividing all physical positions by two after subtracting the origin gives the contiguous three-site recursion on the even sublattice with bare amplitude $J/2^a$. Odd bonds can never feed back into this sector. This constraint matters when interpreting a transition estimated from the second bond. It warrants investigation before using these temperatures as quantitative phase boundaries.

The earlier diluted three-color study is preserved in [the archive](archive/diluted-potts/METHOD.md).

## Original Ising-chain comparison

![Temperature curves in the original and common units](figures/ising_comparison.png)

Run `.venv/bin/python compare_ising.py` with the sibling `long-range-ising-chain` checkout available. The [comparison table](data/ising_comparison.csv) and PNG can also be read directly. The source of the blue curve is the 48 (n, Jc) pairs from `long-range-ising-chain/data/exponents.csv` used in `notebooks/plot_data.ipynb` for `critical_temperature2.png`. The axis reaches 0.70. The historical data start at 0.745 and end at 1.99. Missing crossings and unsampled entries are blank. In particular, the 192-step growth test has no bracket at the sampled exponents from 0.70 to 0.739. The original vertical guide at 0.74 is approximate.

The historical contiguous-cell algorithm in `lib/renormalization_hp.py` at Ising commit `ce1721f` compares the second coupling at steps 3 and 2. Bisection from 0.001 to 3 with 15 iterations (19 for a=0.745, inferred from the saved values) reproduces the entire table. The present-day Ising library has a different geometry and stopping rule. The independent Ising trace in the first figure uses the same geometry and phase criterion as the current Potts run.

The solid curves compare $1/K_c$ and $2/J_c$ in common units. The historical and current estimators use different cells and different stopping rules. The even-distance subproblem explains the approximate $2^a$ ratio. The current test monitors the first bond of the rescaled contiguous subproblem while the historical test monitors its second bond. The ratio need not be exactly $2^a$.

The green markers use all required distances for ten steps with $D_{n+1}=(D_n-4)/3$, starting at 472390 and ending at 6. D counts distinct separations, with one coupling per separation. The default fixed-range calculation stores 388 couplings, updates 128 by direct cluster sums and fills 260 from the running tail. The table includes both ten-step estimates. Where both bracket a crossing, the largest relative difference in temperature is 0.026%. At a=0.8, increasing depth from 10 to 192 changes the common-unit temperature from 22.55 to 17.24.

The positive-J bisection is a growth test. The negative-J table reports the maximum absolute coupling at two scales. A small norm across all distances supports disorder. In a q=2 Néel phase one would look for persistent negative odd and positive even bonds growing in magnitude. The current scan has no general antiferromagnetic phase classifier.

## Ten-step staggered comparison

All five series use the same staggered cells. The Ising calculation enumerates spin products independently. Plots show Ising couplings as $2K_r$ and Ising temperatures as $1/(2K_c)$ so they can be compared directly with Potts couplings and temperatures.

- [Ferromagnetic and uniform antiferromagnetic flows for all models](figures/staggered_model_flows.png)
- [Uniform AF decay, alternating AF decay, and Néel growth for q=2 and Ising](figures/staggered_af_examples.png)
- [Critical temperatures with shrinking range and power-law tail](figures/staggered_critical_10.png)

Run `.venv/bin/python staggered_scan.py` and `.venv/bin/python staggered_figures.py` from this checkout. The [critical table](data/staggered_critical_10.csv) uses Potts coupling and temperature units throughout and includes separate Ising and alternating-sign estimates. The [uniform AF table](data/staggered_uniform_af_10.csv) records the signed first three bonds and the maximum magnitude over the first six after ten steps. A blank critical entry indicates that the finite-step test did not bracket a crossing in the search interval.

The shrinking calculation uses $D_n=4\cdot3^{10-n}-2$ distinct bond distances for the critical scan, from 236,194 to 2. The fixed-range calculation uses 388 slots, with 128 direct updates and 260 values from the running tail. Both curves use the same ten-step growth test and coupling tolerance. The new decay exit requires $J_2<10^{-2}$ in Potts units and a drop to below half of its bare value. The second criterion prevents a weak bare coupling below $10^{-2}$ from being classified before it has a chance to grow. The fallback compares the tenth value with the bare one.

Uniform AF uses $J_r=-|J|r^{-a}$ for every r. The displayed flows weaken, with a longer-lived nearest bond for q=2. The ordered example uses $J_r=|J|(-1)^r r^{-a}$, which favors a period-two Néel pattern. For Ising and q=2, flipping one sublattice maps it to the ferromagnet. Since the staggered blocks lie on single sublattices and the centers are separated by three sites, the same transformation maps the full RG trajectory. This explains the coincident ferromagnetic and Néel critical curves. The uniform AF scan detects no flow to the Néel pattern in the sampled window. The formal low-a results and ten-step estimates represent the stated RG tests.

## Uniform antiferromagnetic phase survey

See [the AF phase study](AF_PHASES.md) for the Berker–Kadanoff diagnostics, the period-q ground-state calculation, and the Monte Carlo checks independent of the block projection.

- [RG map for q=2–5](figures/af_rg_map.png)
- [Uniform antiferromagnetic critical-temperature survey](figures/af_tc_vs_a.png)
- [Finite-size scaling of the antiferromagnetic structure factor](figures/af_size_scaling.png)
- [Critical temperature versus a for q=2–5, with uniform AF crossovers](figures/tc_vs_a_by_q.png)
