# Archived diluted three-color calculation

The original README, handwritten model photograph, notebook and three plots are preserved byte for byte from commit `3762c67`. The source of the equations is `docs/model.heic`. The implementation is `notebooks/rg_flow.ipynb`.

For occupancy $t_i$ in $\{0,1\}$ and occupied color $s_i$ in $\{a,b,c\}$, a pair contributes
$J_r\delta_{s_i s_j}t_i t_j + K_r t_i t_j - \Delta_r(t_i+t_j)$ to the log weight. Each bare coupling decays as $r^{-a}$. The notebook enumerates 64 three-site configurations. A color needs two votes to represent the block. All other configurations give a vacancy. The notebook sums the restricted six-site Boltzmann weights in log space and applies the handwritten ratios

$$
e^{J'}=R(aa)/R(ab),\qquad
e^{K'}=R(ab)R(00)/R(a0)^2,\qquad
e^{\Delta'}=R(00)/R(a0).
$$

The notebook can track normalized four-state transfer matrices. Its example starts at $(J,K,\Delta,a)=(1,0,0,1)$ and updates four distances for six steps. It estimates a transition by bisecting on J using growth or decay of the absolute first coupling. Runs reaching neither threshold are classified as disordered.

## Interpretation limits

- The handwritten ratio uses one unequal-color pair. The notebook sums both alternative colors in GROUP_B, multiplying that weight by two by symmetry. This shifts the two logarithms for J and K by opposite amounts.
- The notebook fixes the left sites at 1, 3, 5 and the right start at 3r−1. The site 5 occurs in both cells at r=2. Only the first max_k couplings are updated, leaving a bare tail.
- The stored scalar output 2.280786288246094 belongs to the diluted notebook. The last cell requests seven exponents starting at 0.8 but prints ten starting at 0.75. The old outputs have not been regenerated.

The active study removes vacancies entirely. A zero bare occupancy penalty in this archive still permits vacancies.
