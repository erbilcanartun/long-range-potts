# STATE

_Record: 0001_

## Now
- The project baseline has been installed and populated from the repository and its two pre-adoption commits. The files are on disk and local commit permission for Codex is off.
- The research implementation lives in `notebooks/rg_flow.ipynb`. It computes coupling flows for a three-color Potts model with vacancies, optionally tracks normalized transfer matrices, and includes a critical-coupling search and critical-temperature scan.
- `figures/` contains PNGs for the three coupling flows. `docs/model.heic` is a tracked HEIC asset whose contents were not verified during adoption.

## Story so far
- `4d6f1d8` introduced the scope and MIT license. `3762c67` added the notebook, model asset, figures, and Python ignore rules.
- The notebook stores a six-step flow example and a single-point critical-coupling output of approximately 2.2807863 at exponent 1 with zero bare K and Δ. These are saved outputs and have not been reproduced in this checkout.
- 2026-12-31 — The user asked to adopt the project. The adoption captured the visible research history and implementation, leaving the notebook, figures, and model asset untouched.

## Tasks
- Waiting for direction — Establish the next research deliverable and its acceptance criteria.

## Open questions and discussions
- Which model conventions, references, or prior results should carry forward from work outside this repository?
- Is the next priority reproducing the current results, checking the RG conventions, or pursuing another research question?

## Risks and unverified assumptions
- The scan cell specifies seven exponents from 0.8 to 2.0, while its saved output logs ten exponents from 0.75 to 2.0. The existing critical-temperature plot has not been reproduced from the current inputs.
- The code groups both alternative occupied colors in R(ab). The intended degeneracy convention needs confirmation before interpreting that ratio quantitatively.
- Both iteration paths update only distances up to max_k and keep the initialized tail. Their initial array lengths differ. The impact on convergence has not been checked.
- The phase test classifies runs that reach neither threshold as disordered. Sensitivity to the step count, finite-distance treatment, and thresholds is unverified.
- The active shell Python could not import NumPy. No dependency manifest was found, and the notebook was not executed.
