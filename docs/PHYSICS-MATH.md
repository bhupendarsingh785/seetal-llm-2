# भौतिकी + गणित training (24 Dec 2026)

Arjun: "physics maths, jo hamare pass nahin hai sab kuchh lao deep learning
deep research karke, fir trening kro acche se ... bug errors ka dhyan rakhna,
duplicate kabhi, multiple cross check karke aaghe badhna"

## 1. Jo kami thi — 59 naye formula + 2 duplicate hataye

Formula bank (system ka physics.py + mathx.py) me 24 Dec 2026 tak:
physics 106, mathx 95 → ab **physics 132, mathx 126** (chemistry 77 alag).

**Naye 28 physics:** bernoulli_pressure · poiseuille_flow · stokes_drag ·
compton_shift · schwarzschild_radius · relativistic_momentum ·
relativistic_velocity_add · grav_time_dilation · transformer_secondary ·
motional_emf · magnetic_flux · hall_voltage · drift_velocity ·
rayleigh_angle_rad · brewster_angle · lens_power · thermal_expansion ·
beat_frequency · standing_wave_freq · angular_momentum · rot_kinetic_energy ·
impulse · elastic_collision_v1 · center_of_mass_2 · half_life_from_lambda ·
surface_tension_pressure · capillary_rise · pascal_force

**Naye 31 maths:** transpose_2x2 · inverse_2x2 · eigenvalues_2x2 ·
complex_mul · binomial_mean · binomial_variance · normal_pdf · poisson_prob ·
weighted_mean · geometric_mean · harmonic_mean · range_stat · iqr ·
standard_error · ci95_halfwidth · prime_factors · divisor_count ·
mod_inverse · catalan · sum_odd · volume_pyramid · volume_prism ·
surface_cone · area_sector · arc_length · area_ellipse · perimeter_rect ·
slope_from_points · quadratic_vertex_x · sec_theta · double_angle_sin

**Duplicate (2) hataye:** area_circle aur volume_sphere physics.py me bhi the
(mathx.py me bhi) → physics se hataye, sirf गणित me. Cross-module duplicate
ab **0**.

**Purana gap bhi band:** `density` ka selftest missing tha (105/106) → ab hai.

## 2. Cross-check (sab naapa)

| check | result |
|---|---|
| physics selftest | **132/132** |
| mathx selftest | **128/128** |
| chemistry selftest | 107/107 |
| formula_smoke (runs) | **335/335** (list-return bhi valid — patch) |
| formula_coverage | sab tested |
| duplicate names (physics/mathx/chemistry) | **0** |
| docs counts (autosync) | physics 132, mathx 126 |

## 3. Training

`scripts/build_physics_math.py` → `data/hindi-physics-math.txt`
(258 सूत्र lines × 150 abhyas = 38,971 lines, 2.55M chars)

`python3 scripts/train_varnmala.py --data data/hindi-physics-math.txt --out checkpoints/physics-math.pt --steps 4500 --max-seq 128`

| steps | val loss | eval (258 lines) |
|---|---|---|
| 3000 | 0.062 | 256/258 = 99.2% |
| **4500** | **0.050** | **258/258 = 100%** |

Report: `reports/train-physics-math.json` · `reports/eval-hindi-physics-math.json`
Tests: `tests/test_physics_math.py` (7) — equal repeat, no conflicts, no dup
names, new formulas present, duplicate removed from physics.
