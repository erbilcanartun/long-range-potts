# DECISIONS

Lasting decisions and failed approaches, with dates, reasons, and evidence.

## D-001 · Adopt the existing research repository
2026-12-31. The user requested adoption. Installed the shared project baseline and recorded the visible repository history and notebook conventions so a later session can resume. The existing scientific files were outside the scope of adoption. The installer defaulted to English repository prose and Turkish chat.

## D-002 · Record the RG conventions present in the notebook
Recorded 2026-12-31 from the implementation in commit `3762c67`. These are inherited choices. Their original scientific rationale and approval status are unknown.

- The notebook enumerates 64 three-site configurations over one vacant state and three occupied colors. It assigns a coarse color when that color occurs at least twice, with a coarse vacancy otherwise.
- It evaluates pairs of blocks at `[1, 3, 5]` and `[3r - 1, 3r + 1, 3r + 3]`. It sums the six-site pair contributions in log space with color coupling J, occupancy coupling K, and occupancy penalty Δ. The notebook initializes each coupling as its bare strength times distance to the power −a.
- It extracts updated couplings from log ratios of the aa, ab, a0, and 00 weights. The ab weight combines both alternative occupied colors. The iteration retains the bare tail beyond the distances it updates.
- It estimates critical J by bisection using the flow of the nearest-neighbor coupling and plots critical temperature as 1/Jc. The phase test maps runs below the decay threshold and runs that remain inconclusive to the disordered classification.

## X-001 · Shell Python cannot import the notebook's first dependency
2026-12-31. A local import probe stopped with `ModuleNotFoundError: No module named 'numpy'`. The probe could not establish that the active interpreter matched the notebook kernel, and no dependencies were installed during adoption.

## D-003 · Start the fully occupied q-state chain
2026-12-31. The user specified a single delta interaction and both signs of exchange. Archived the diluted model with its own METHOD.md. Removed the vacancy degree of freedom from the active model. Each pair contributes once in the six-site trace. Use J=±1/T to keep the physical temperature positive for either sign.

## D-004 · Use regularly spaced staggered centers
2026-12-31. Both supplied papers show three sites with spacing two in each block and block centers three sites apart. This also matches the Blume–Capel source and Eq. 2 of the Ising manuscript. It preserves locally alternating spins, partitions the chain and treats either direction equivalently. For a three-way tie, distribute the weight equally over represented colors to preserve reflection and permutation symmetry. This choice is provisional. Use one fixed unequal color pair as in the Potts lattice-gas implementation.

## X-002 · Do not reuse the archived or parity-shifted placement for the main study
2026-12-31. The old diluted notebook overlaps site 5 at r=2. The sibling Ising and Potts lattice-gas staggered files start the right cell two sites earlier at odd r than the papers' regular centers. The sibling Ising nearest-neighbor-only trace takes J=1 in Potts units to 1.19025134 while the paper placement gives 0.77976612. This spurious growth and the drawing prompted the geometry correction before scanning.

## D-005 · Resolve short distances and evolve the leading power-law tail
2026-12-31. The full distance tree grows as 3^n. Use the conditional block moment to propagate its leading amplitude, resolve R=128 distances, and check against six steps with all required distances and a separate R=64 scan. The derivation is in README.md. Use J2 to track growth because J1 can grow for many steps on the disordered side. Check both basins at ±1% of each estimate. The autonomous even sector limits the physical interpretation of this estimator.

## D-006 · Use two Ising controls
2026-12-31. The q=2 identity gives K=J/2 for Ising spins, hence a separately enumerated Ising spin-product trace tests the implementation. Compare with Monte Carlo estimates from Luijten & Blöte, Table II, https://csml.northwestern.edu/resources/Reprints/prb1.pdf to assess the physical temperature scale. No empirical scale factor is fitted.

## D-007 · Compare directly with the saved Ising temperature curve
2026-12-31. The user specified the prior Ising plot and the range down to 0.70. Use the original 48 pairs in exponents.csv and show both the native Potts temperature and its conversion to Ising units. Use ten steps with shrinking distance support and the same J2 growth criterion to isolate tail effects. Keep unbracketed estimates blank. The historical contiguous code at ce1721f reproduces the curve with a step-3 versus step-2 test. The present-day sibling implementation uses another rule.

## D-008 · Use a ten-step comparison and a higher decay threshold
2027-01-01. The user requested ten-step trajectories and a decay threshold of 10^-2. Use this threshold in the new scans in Potts units. Also require the coupling to fall below half its bare value so very small trial couplings can still grow. Match the phase test, coupling interval and tolerance across the shrinking and fixed-range methods.

## D-009 · Check the Néel basin with alternating-sign two-state couplings
2027-01-01. The user's ordered AF example requires a coupling profile compatible with alternating order. For q=2 and Ising, use negative odd bonds and positive even bonds as a separate example alongside uniform AF. The sublattice transformation equates this profile with the ferromagnetic recursion. Direct traces verify the map with and without the tail. Keep the uniform AF scan for q=2 through 5.

## D-010 · Use the running tail for the uniform AF survey
2027-01-01. The user selected the running tail for routine scans, with occasional shrinking-range checks. The AF scan monitors the norm of 128 couplings of either sign instead of applying the positive-J J2 phase test. Compare six full-support steps at selected points and extend residual physical runs to step 128.

## D-011 · Test the BK question in the microscopic color channel
2027-01-01. The staggered q=3 projection loses a perfect period-three pattern. Use independent periodic-ring Monte Carlo with all interaction images, period-q structure factors, their size dependence and adjacent-mode ratios. Distinguish conventional ordering, a finite-size crossover, and extended scaling. Record the formal a<=1 recursion separately. Use convexity and the phase-shift wall cost to characterize periodic ground states.

## D-012 · Extend the uniform AF check with exact color multiplicities
2027-01-02. Group the six-spin trace by color equality so higher q can be evaluated without enumerating q^6 spin assignments. The high-q study uses running tails, shrinking-range and larger-cutoff controls at cold points, and temperature-local Monte Carlo mixing checks at selected q.
