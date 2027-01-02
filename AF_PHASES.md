# Uniform antiferromagnetic Potts chain

Each pair contributes $+|J|\,r^{-a}\delta_{s_i,s_j}$ to the energy. The dimensionless nearest bond in the RG is $-1/T$, with $T$ in units of $|J|$. All bare bonds are negative in the RG convention. The preceding Néel example used a different exchange profile, with negative bonds at odd separations and positive bonds at even separations.

## What counts as algebraic order

Néel order in the two-state model is a period-two order of the form ABAB. In the previous plot, “Néel growth” meant that the RG kept the alternating sign pattern and increased the coupling magnitudes, making the two staggered states increasingly favored. For the alternating-sign profile, flipping one sublattice maps this flow onto the ferromagnet.

The Berker–Kadanoff phase is an extended critical phase. In a physical spin channel, algebraic order means that a correlation such as $C(r)$ has a decaying power-law component at an ordering wavevector, with zero spontaneous order parameter. The critical scaling would persist over a range of temperatures. In the classical two-dimensional Potts literature the usual BK phase is associated with a stable critical RG fixed point and temperature-independent critical exponents. At special values of q the continued loop and physical spin descriptions can have different spectra. Here a “BK-like” phase would mean comparable critical scaling in a physical color observable of the one-dimensional chain. [Berker & Kadanoff](https://doi.org/10.1088/0305-4470/13/7/008) · [Saleur](https://www.sciencedirect.com/science/article/pii/055032139190402J) · [Jacobsen & Saleur](https://arxiv.org/abs/cond-mat/0512058)

An ordinary critical line gives an isolated critical temperature when the other parameters are fixed. In a critical phase, an interval of initial temperatures flows to critical behavior. The interior of that interval can be in the basin of a single critical fixed point. The phase boundary can have different critical scaling.

In the two-state Néel example, the order is supported by positive even-distance bonds and negative odd-distance bonds. This pattern must persist under rescaling, and thermodynamic order requires a nonzero staggered order parameter. For more colors, the relevant sign pattern depends on the order's period and the block projection. Measure the ordering mode of the microscopic color structure factor to check whether periodic order survives that projection.

Use $C(r)=[q\langle\delta_{s_0,s_r}\rangle-1]/(q-1)$ and its lattice Fourier transform $S(k)$. For period-q order the fundamental mode is $k_0=2\pi/q$. Compare sizes at the same temperature:

| Diagnostic | Conventional order | Algebraic order with $0<\eta<1$ | Disorder with an integrable correlation |
| --- | --- | --- | --- |
| $S(k_0)$ | proportional to $N$ | scales as $N^{1-\eta}$ | saturates |
| $S(k_0)/N$ | tends to a positive value | decays as $N^{-\eta}$ | decays as $1/N$ |
| $R_q=1-[S(k_0+2\pi/N)+S(k_0-2\pi/N)]/[2S(k_0)]$ | tends to one | can approach a nontrivial size-independent value | tends to zero for a smooth peak |

If $\eta=1$, the structure factor can grow logarithmically. For integrable critical correlations, the leading structure factor can saturate and the subleading scaling or the real-space envelope is needed. A fit of $|C(r)|$ alone is ambiguous. Already in a high-temperature expansion the direct bond gives $C(r)=-r^{-a}/(qT)+O(T^{-2})$ at fixed r. A strong nearest bond or a large peak on a small ring can also come from a long but finite correlation scale.

## Ground state and domain walls

For a periodic color sequence with density $\rho_c$ of color c, the average distance from a site of color c to its j-th successor of the same color is $j/\rho_c$. Convexity of $r^{-a}$ bounds the energy per site below by $|J|\zeta(a)\sum_c\rho_c^{a+1}$. The bound is saturated when every color has density $1/q$ and occurrences separated by q sites. Thus repetitions of a permutation of all q colors minimize the periodic energy density for $a>1$, with $e_0/|J|=\zeta(a)/q^a$. For two colors this is the Néel ground state. The period-q minimizers have a finite permutation degeneracy. Exact enumeration of the periodized energy at $a=1.5$, $N=2q$ verifies the bound and these patterns for q=2–5.

Translate a finite interval of length $\ell$ in one such pattern by one color step. The two resulting domain walls cost
$$
\Delta E(\ell)/|J|=\sum_{r\geq1}\min(r,\ell)r^{-a}
[\mathbf 1_{r\equiv 1}+\mathbf 1_{r\equiv -1}-2\mathbf 1_{r\equiv 0}],
$$
where the residues are modulo q. The bracket averages to zero over a period. Summation by parts gives a finite large-$\ell$ limit at $a>1$. At $a=1.5$ the limits are approximately 1.210, 1.069, 1.033 and 1.018 for q=2 through 5. These excitations offer a mechanism for a large low-temperature correlation scale and loss of periodic order on sufficiently large rings. This wall calculation addresses conventional order. The algebraic phase test uses the correlation scaling.

## Numerical checks

- **RG.** The map uses 47 exponents from 0.70 to 3.00, 40 temperatures from 0.02 to 4, and q=2 through 5. Track $\max_{r\leq128}|J_r|$ so the criterion can detect a surviving bond of either sign. Record steps 10, 32 and 64. For $a>1$ continue residuals above $10^{-2}$ to step 128. The tail keeps the RG distance range fixed. At 16 spot checks, compare six iterations to the full shrinking distance calculation with six final separations. At cutoff 128 the largest difference among the summable test points is below $4\times10^{-5}$ on the first six bonds. [RG data](data/af_rg.csv) · [Distance controls](data/af_tail_controls.csv)
- **Monte Carlo.** Use periodic rings with the full image sum of $r^{-a}$ for $a=1.1,1.5,2,3$. Sample three sizes from $12q$ through $48q$ and extend q=2 at $a=1.5$ to 192 and 384 sites, and q=3 to 288 and 576 sites. The general temperature ladder spans 0.055 to 2.2. For q=3–5 at $a=1.5$ it extends to 0.02. Parallel tempering combines single-site changes, neighboring exchanges, and two-color transpositions on random segments. Each point has two independent starts, one random and one periodic. For each start the usual run discards 2,400 sweeps, then averages eight blocks of 600 sweeps. The two larger q=2 rings use twice that duration. The table records the lowest neighboring-temperature acceptance rate per run and estimates from both starts. A small-ring test against exact Boltzmann enumeration at q=2 and q=3 found maximum absolute differences of 0.0084 and 0.0104 in $S(k_0)$, respectively. [Structure factors](data/af_structure_factor.csv)

Three sites in a staggered q=3 cell have three distinct colors in the perfect ABC pattern. All block colors then receive equal projection weight and successive cells have the same composition. This can erase period-three order in the RG, motivating direct microscopic measurements. The simulation records $S(k_0)$, adjacent modes through the correlation ratio, the largest nonzero-wavevector peak and $S(0)$. Persistent peaks at other wavevectors therefore have a separate check.

The raw interaction sum diverges for $a\leq1$. The RG map includes this formal range and the equilibrium simulation uses $a>1$. At $q=2,a=0.70$ multiple initial temperatures approach $J_1^*\simeq-0.1401$ with the same-sign tail. In the weak-coupling recursion the tail amplitude multiplies by $[(q+1)/q]^2/3^a$, which exceeds one for q=2 below $a\simeq0.73814$. The nonzero formal fixed point is a property of that recursion and unnormalized prescription.

## Formal range and the threshold near 0.74

Here “formal” means running the same power-law recursion below the summability threshold without rescaling the bare exchange with chain length. The total bare magnitude per site grows as a power of system size for $a<1$ and logarithmically for $a=1$. A size-dependent normalization defines a different thermodynamic prescription. [Luijten and Blöte, Sec. II](https://csml.northwestern.edu/resources/Reprints/prb1.pdf)

The weak-tail marginality threshold in this recursion is $a_*(q)=2\log(1+1/q)/\log 3$. For the q=2 ferromagnet, below the threshold near 0.74, the calculation gives a single ferromagnetic phase at finite temperature. The zero-coupling endpoint loses weak-tail stability in that formal regime. On the uniform AF side at q=2 and a=0.70, a nonzero negative fixed vector is reached from the sampled starts, while a period-two Néel pattern would favor positive even and negative odd couplings. The [formal tail controls](data/af_formal_tail_controls.csv) give examples on both sides of $a_*(q)$ for several q. [Artun and Berker](https://arxiv.org/abs/2508.11168)

## Results and interpretation

All 6,400 RG points at $a>1$ reached the disorder threshold. Three cold q=2 points at a=3 needed the extension to step 128 and fell below 2e-10. The map displays the norm at step 64 to show that transient. At this resolution the two-cell approximation gives a disordered basin across the scanned physical range.

The [single-panel AF transition figure](figures/af_tc_vs_a.png) marks the common search range for q=2–5 and the absence of a detected finite-temperature crossing in that range.

For $a=1.5$, the temperature where $R_q$ passes 0.5 is a convenient finite-size diagnostic. The interpolated temperatures are approximate.

| q | Increasing N | Temperature at $R_q=0.5$ |
| --- | --- | --- |
| 2 | 24, 48, 96, 192, 384 | 0.303, 0.229, 0.183, 0.145, 0.123 |
| 3 | 36, 72, 144, 288, 576 | 0.0880, 0.0582, 0.0402, 0.0323, 0.0295 |

At q=3 and T=0.02 the rings through 144 sites are almost perfectly periodic, with $S(k_0)/N$ near 0.5. The larger rings probe the crossover at temperatures above 0.025. At T=0.055 and q=3, the 576-site ring has $R_q$ near zero and $S(k_0)/N$ near 0.019. For q=4 and q=5, doubling the largest two sizes at a=1.5 and T=0.02 changes the largest peak by factors of about 1.10 and 0.97, respectively. Their absolute peak heights are already close to size saturation there. The lowest temperature swap acceptances on the longest rings can be as small as 0.15. The two starts can differ by up to 35% in $S(k_0)$ on those curves. Use the crossover temperatures as trends across sizes.

Together the scans favor disorder at positive temperature, with periodic ground states and increasingly large finite-ring order upon cooling. They give no evidence for an extended BK-like regime in the measured spin channel. The coldest q=2 and q=3 regimes remain limited by the available sizes and temperatures. The staggered projection and the finite-size observables provide separate checks. The q=2 absence of finite-temperature AF order also agrees with [Artun and Berker](https://arxiv.org/abs/2508.11168).

## Extension to higher q

The new RG grid covers every integer q from 6 to 16, plus 20, 24, 32, 48 and 64. It uses 21 exponents from 0.70 to 5 and 37 temperatures from 0.00001 to 8. All 12,432 trajectories reach a bond-vector maximum below $10^{-10}$ by step 54, including 9,472 with $a>1$. The six-spin kernel groups configurations by the equality of their colors. A pattern with k anonymous colors carries $(q-2)(q-3)\cdots(q-k-1)$ color assignments because the two possible output colors are reserved. Comparisons with direct spin enumeration and the zero-coupling trace verify these multiplicities.

For $T=10^{-5}$, the finite-cutoff tail can substantially underestimate the residual coupling after eight steps, especially near $a=1$. The direct shrinking calculation benchmarks these transients. At the selected cold points, increasing the cutoff from 128 to 2,048 still leads to a small norm by step 64. This checks the long-run RG classification under changes in the tail cutoff. The shrinking checks resolve the first eight steps.

The independent periodic-chain measurements extend to q=6, 8, 12, 16, 24 and 32 at a=1.5, with extra cuts at a=1.1 for q=8 and 16. The temperature grid reaches below the local defect scale $(q-1)^{-a}+(q+1)^{-a}-2q^{-a}$. The table reports absolute structure factors, the correlation ratio, estimates from random and periodic starts, and replica exchange rates. Comparing the two starts and the exchange rates around a crossover identifies the temperatures with weaker equilibration. The size drift of the $R_q=0.5$ crossover is a finite-ring diagnostic. At zero temperature, the period-q energy argument applies for all finite q in the summable regime.

At a=1.5, the q=6 diagnostic moves from 0.0264 through 0.0166 to 0.00972 at N=48, 96 and 192. The q=8 values move from 0.0162 through 0.00921 to 0.00538 at N=64, 128 and 256. The neighboring swap rates at these crossings are at least 0.16. The larger-q data also show a downward drift. On the largest q=32 ring the swaps around its apparent crossover are too rare to treat that value as a converged equilibrium estimate. These observations give no positive-temperature ordered basin in the scanned RG and support a finite-size crossover where the microscopic sampling mixes.

The studies can be rerun with `.venv/bin/python af_high_q.py rg`, `.venv/bin/python af_high_q.py controls`, and `python af_high_q.py mc` in an environment with the Monte Carlo dependencies below. [High-q RG](data/af_high_q_rg.csv) · [Cold cutoff controls](data/af_high_q_cold_controls.csv) · [Higher-q structure factors](data/af_high_q_structure_factor.csv)

## Reproduce

Run `.venv/bin/python af_rg.py` and `.venv/bin/python af_figures.py` with the existing NumPy and Matplotlib dependencies. The Monte Carlo script also needs SciPy and Numba, with mutually compatible versions of Python and NumPy. This run used Python 3.14, NumPy 2.5.3, SciPy 1.18.1 and Numba 0.68.0 from the sibling Ising environment.
