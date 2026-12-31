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
