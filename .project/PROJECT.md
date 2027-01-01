# PROJECT

<!-- Goal, fixed requirements and rules only. Chosen or rejected solutions go to DECISIONS.md. -->

- **Name:** long-range-potts
- **Goal:** Study the one-dimensional long-range q-state Potts model by renormalization group, construct phase diagrams and investigate critical phenomena.
- **Success criteria:** First demonstrate single trajectories from a signed J or temperature, compare multiple ferromagnetic and antiferromagnetic starts for q=2 and q=3, estimate Tc versus the interaction exponent a, and validate against Ising behavior before further tasks.
- **Type:** Computational physics research.
- **Chat language:** Turkish
- **Repository language:** English

## User preferences
- Use the power-law tail for routine RG scans. Compare with the shrinking distance calculation at selected points when needed.
- Follow the project through chat and explain any files that need the user's attention.
- Keep the workflow and the repository lean.
- The language settings are adoption defaults.

## Project rules
- The first study uses only the pair term J times the color Kronecker delta, with power-law decay in separation. Every site carries a color.
- Use staggered cells to preserve local antiferromagnetic order. Consider both signs of the exchange.
- Preserve the earlier diluted calculations in the archive. Use the related Ising, Blume–Capel and Potts lattice-gas work as context.
- Follow AGENTS.md for project-memory and local commit procedures.

## Environment
- Use the project-local Python environment in .venv. Dependencies are listed in requirements.txt.
- The repository has an MIT license.
