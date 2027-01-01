# Uniform antiferromagnetic Potts chain

Each pair contributes $+|J|\,r^{-a}\delta_{s_i,s_j}$ to the energy. The dimensionless nearest bond in the RG is $-1/T$, with $T$ in units of $|J|$. All bare bonds are negative in the RG convention. The preceding Néel example used a different exchange profile, with negative bonds at odd separations and positive bonds at even separations.

## What counts as algebraic order

Néel order in the two-state model is a period-two order of the form ABAB. In the previous plot, “Néel growth” meant that the RG kept the alternating sign pattern and increased the coupling magnitudes, making the two staggered states increasingly favored. For the alternating-sign profile, flipping one sublattice maps this flow onto the ferromagnet.

The Berker–Kadanoff phase is an extended critical phase. In a physical spin channel, algebraic order means that a correlation such as $C(r)$ has a decaying power-law component at an ordering wavevector, with zero spontaneous order parameter. The critical scaling would persist over a range of temperatures. In the classical two-dimensional Potts literature the usual BK phase is associated with a stable critical RG fixed point and temperature-independent critical exponents. At special values of q the continued loop and physical spin descriptions can have different spectra. Here a “BK-like” phase would mean comparable critical scaling in a physical color observable of the one-dimensional chain. [Berker & Kadanoff](https://doi.org/10.1088/0305-4470/13/7/008) · [Saleur](https://www.sciencedirect.com/science/article/pii/055032139190402J) · [Jacobsen & Saleur](https://arxiv.org/abs/cond-mat/0512058)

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

## Results and interpretation

All 6,400 RG points at $a>1$ reached the disorder threshold. Three cold q=2 points at a=3 needed the extension to step 128 and fell below 2e-10. The map displays the norm at step 64 to show that transient. At this resolution the two-cell approximation gives a disordered basin across the scanned physical range.

For $a=1.5$, the temperature where $R_q$ passes 0.5 is a convenient finite-size diagnostic. The interpolated temperatures are approximate.

| q | Increasing N | Temperature at $R_q=0.5$ |
| --- | --- | --- |
| 2 | 24, 48, 96, 192, 384 | 0.303, 0.229, 0.183, 0.145, 0.123 |
| 3 | 36, 72, 144, 288, 576 | 0.0880, 0.0582, 0.0402, 0.0323, 0.0295 |

At q=3 and T=0.02 the rings through 144 sites are almost perfectly periodic, with $S(k_0)/N$ near 0.5. The larger rings probe the crossover at temperatures above 0.025. At T=0.055 and q=3, the 576-site ring has $R_q$ near zero and $S(k_0)/N$ near 0.019. For q=4 and q=5, doubling the largest two sizes at a=1.5 and T=0.02 changes the largest peak by factors of about 1.10 and 0.97, respectively. Their absolute peak heights are already close to size saturation there. The lowest temperature swap acceptances on the longest rings can be as small as 0.15. The two starts can differ by up to 35% in $S(k_0)$ on those curves. Use the crossover temperatures as trends across sizes.

Together the scans favor disorder at positive temperature, with periodic ground states and increasingly large finite-ring order upon cooling. They give no evidence for an extended BK-like regime in the measured spin channel. The coldest q=2 and q=3 regimes remain limited by the available sizes and temperatures. The staggered projection and the finite-size observables provide separate checks. The q=2 absence of finite-temperature AF order also agrees with [Artun and Berker](https://arxiv.org/abs/2508.11168).

## Reproduce

Run `.venv/bin/python af_rg.py` and `.venv/bin/python af_figures.py` with the existing NumPy and Matplotlib dependencies. The Monte Carlo script also needs SciPy and Numba, with mutually compatible versions of Python and NumPy. This run used Python 3.14, NumPy 2.5.3, SciPy 1.18.1 and Numba 0.68.0 from the sibling Ising environment.
