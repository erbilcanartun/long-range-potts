# STATE

_Record: 0002_

## Now
- Waiting for user approval of the first pure Potts calculation. The user wants verification before additional research tasks.
- Run `.venv/bin/python potts_rg.py --q 3 --a 1.5 --J 2.8` for a single flow. The scan and figure scripts, test suite and interpretation are documented in README.md.
- Eight tests pass. The q=2 coupling matches twice the Ising spin coupling. The 54 positive-J estimates decrease in temperature with increasing a for each q, and all 324 sampled negative-J flows approach zero.
- The absolute transition scale is an open issue. At a=1.5, q=2 gives Tc=0.41367 in Potts units versus a Monte Carlo reference of 2.18193. The two-cell approximation has an autonomous even-distance sector.

## Story so far
- Commits 4d6f1d8 and 3762c67 introduced the diluted study. Commit 82db340 recorded the initial adoption.
- 2026-12-31 — The user clarified the long-term phase-diagram and critical-phenomena goal, and requested the fully occupied q-state chain. Archived the initial study under archive/diluted-potts and recorded the handwritten equations and notebook differences in METHOD.md.
- Reviewed the three sibling implementations and both local papers. The active regular staggered geometry follows their Fig. 1 and the Blume–Capel implementation. The Ising staggered library uses a different odd-separation placement.

## Open questions and risks
- Discuss the physical temperature discrepancy, the even-sector constraint, and the difference between the sibling geometry and the paper before expanding the study.
- The three-color tie rule can erase period-three order. The AF scan is finite. Interpret a<=1 as a formal recursion without normalization. Depth sensitivity peaks at a=2.
- The old diluted numerical outputs remain historical and unverified.
