# Stable steps can retain splitting bias

This original bounded study applies an Eq15-style density-then-kernel update from the WACV2026 MSD paper to an autonomous two-dimensional Gaussian score flow. Both density and kernel subflows are exact, isolating splitting error. The original linked repository contains only a README; no authors' implementation, trained model or image benchmark was executed.

Across 4,608 authored configurations, symmetric kernel-half/density/kernel-half splitting has lower normalized finite-horizon error than the density-then-kernel baseline in 3,240 cases, ties in 1,368 and is worse in 0 under the sealed 1e−12 comparison rule. The methods use the same one density-subflow evaluation per step; symmetric uses two cheap kernel substeps instead of one. This is not an equal neural-call or wall-time measurement.

| Method | Median normalized error | 95th percentile | Maximum | Noncontractive operators |
| --- | ---: | ---: | ---: | ---: |
| Density then kernel |0.001593617327|0.4079379987|0.9026824220|0/4608|
| Kernel then density |0.001243394323|0.5015080521|0.9075436015|0/4608|
| Symmetric |0.00003487608697|0.2995413103|0.8960034631|0/4608|
| Explicit Euler |0.01466539278|4.071220861e63|9.464156046e146|1824/4608|
| Exact combined oracle |0|0|0|0/4608|

Stability and accuracy differ. All three split methods are contractive, yet they converge to displaced fixed points at finite step sizes. Symmetric splitting improves this cohort but retains large errors in stiff cases. The opposite-order control has a lower median than source order, yet a worse95thpercentile and maximum; no universal ordering preference is inferred from one summary statistic.

The authored1% small-proxy diagnostic marks 1,328 baseline cases small, including 614 whose exact product-center displacement exceeds1%. Symmetric marks 1,318 small, 605 false; opposite-order 638/107; corrected Euler 373/126. Even the exact finite-time oracle gives 822/109: an unfinished trajectory can cross near the anchor before it reaches the product center. The gate is our diagnostic, not the paper's bandwidth stopping algorithm. It is not a certificate of a mode of the original density.

For saved case 27 (isotropic variance 1, λ²0.1, h 0.1, N 16, anchor[−1,0.5], density mean[1,−0.5]), baseline normalized endpoint error is0.03843293945; symmetric0.004390545131. Both have spectral radius0.3328710837. Exact finite-time endpoint[−0.8181818223,0.4090909112] differs from the asymptotic product center[−0.8181818182,0.4090909091]. Finite-time reference and center are kept distinct.

Independent 60-digit closed-form affine-recurrence checking covered every endpoint, fixed point, norm, spectral radius, count and gate. Seven known answers, six planted corruptions, five invalid inputs, four full-cohort invariances/order checks and fixed-time refinement passed. Byte-identical replay SHA256:2e1168473b907971c31b6a673291b84e9c29ed22353b6cc63018faf3369ac46c. Exact boundary corrections and retained first failures are documented in DEVIATIONS.md.

No confidence intervals or population rate are claimed for these dependent finite configurations. Symmetric splitting is established numerical analysis, not a new integrator. This autonomous Gaussian flow omits noisy marginals, stochastic product sampling, learned-score error, CFG, inversion, annealing and outer optimization. It does not reproduce WACV FID/CLIP/NeRF results or contradict the paper's acknowledged integration limits. General nonlinear or time-dependent systems require separate analysis.
