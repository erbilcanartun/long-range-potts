# STATE

_Record: 0005_

## Now
- The high-q AF tail scan covers q=6–16, 20, 24, 32, 48 and 64. All sampled flows decay. See AF_PHASES.md and data/af_high_q_rg.csv. Microscopic Monte Carlo checks separate finite-ring crossovers from ordinary AF order for selected q through 32.
- Weak-tail marginality in the formal recursion is q-dependent. The q=2 ferromagnetic single-phase regime below about 0.74 and the uniform AF negative fixed-vector controls are documented separately.
- The title-free panel in figures/af_tc_vs_a.png marks the shared uniform AF scan range for q=2–5 and the absence of a detected finite transition there.
- The comparison in figures/tc_vs_a_by_q.png shows the q=2–5 ferromagnetic critical estimates against a, with finite-size uniform AF crossovers in a separate panel.
- AF_PHASES.md documents the uniform negative-bond study and Berker–Kadanoff diagnostics. The user prefers the running tail for production RG with shrinking ranges for spot checks.
- For q=2–5, 6,400 summable RG trajectories reach a bond norm below 0.01 by step 128. The formal range a<=1 is marked separately. At q=2 and a=0.70 multiple temperatures approach an all-negative nonzero fixed vector in the formal recursion.
- The independent periodic-ring Monte Carlo shows size-dependent low-temperature crossovers and provides no evidence of an extended BK-like regime in the measured physical color correlations. Interpret the lowest-temperature q=2 and q=3 data with finite-size and convergence limits. See figures/af_rg_map.png and figures/af_size_scaling.png.
- Convexity gives periodic ground states consisting of repeated permutations of all q colors. The two-color ground state is Néel. The energy of a pair of phase-shift domain walls stays bounded as their separation increases for a>1.
- Twelve repository tests pass. Small-ring exact enumeration verifies the sampling observable for q=2, 3 and 6.

## Story so far
- Commits 4d6f1d8 and 3762c67 introduced the diluted study. Commit 82db340 recorded the initial adoption.
- 2026-12-31 — The user clarified the long-term phase-diagram and critical-phenomena goal, and requested the fully occupied q-state chain. Archived the initial study under archive/diluted-potts and recorded the handwritten equations and notebook differences in METHOD.md.
- Reviewed the three sibling implementations and both local papers. The active regular staggered geometry follows their Fig. 1 and the Blume–Capel implementation. The Ising staggered library uses a different odd-separation placement.
- 2026-12-31 — Record 2 was committed at 3c1424a. The user then requested the historical Ising overlay down to a=0.70 and asked about the phase criterion and distance range.

- 2027-01-01 — The user requested the five-model staggered comparison and 10^-2 decay threshold. D-008 and D-009 record the scan and the Néel profile.
- 2027-01-01 — Record 3 was committed at 827afb9. The user requested a uniform AF phase survey and a test for the Berker–Kadanoff phase.

## Open questions and risks
- Discuss the physical temperature discrepancy, the even-sector constraint, and the difference between the sibling geometry and the paper before expanding the study.
- The three-color tie rule can erase period-three order. The AF scan is finite. Interpret a<=1 as a formal recursion without normalization. Depth sensitivity peaks at a=2.
- The expanded low-a comparison is sensitive to the number of steps near 0.74. The FM test uses J2 growth. The AF scan monitors decay without classifying general ordered patterns.
- The absolute FM transition scale remains an open issue. At a=1.5, q=2 gives Tc=0.41367 in Potts units versus a Monte Carlo reference of 2.18193. The two-cell approximation has an autonomous even-distance sector.
- Finite-size scaling and the current block projection cannot exclude criticality below the sampled temperatures or in other observables.
- The old diluted numerical outputs remain historical and unverified.
