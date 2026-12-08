# Splitstep Desk

Inspect where a stable density/kernel split lands relative to an exact finite-time flow. This independent companion to *Mean-Shift Distillation for Diffusion Mode Seeking* (WACV 2026) analyzes a bounded, autonomous two-dimensional Gaussian specialization.

Website: https://harsh23kashyap.github.io/splitstep-desk/ . Exact release and hosted verification are recorded separately.

Across 4,608 authored configurations, symmetric splitting has lower normalized finite-time error than the density-then-kernel baseline in 3,240 cases, ties in 1,368 and is worse in zero under the sealed rule. Both methods remain contractive throughout, yet their maximum errors remain large. These are finite numerical findings, not diffusion-model or image-quality results. Symmetric splitting is an established method, not a claimed invention.

The app provides:

- **Flow:** saved cases, method comparison, an inner-step scrubber, phase paths, exact finite-time reference, product center and complete evidence export. Browser trajectory calculations are labeled separately from saved receipts.
- **Cohort:** all 4,608 cases, decision filters, search, pagination, Open actions and CSV export.
- **Evidence:** paper/source coverage, prospective protocol, findings, retained corrections, verification and limits.

The index and six case groups are checked by SHA256. Groups load on demand. Exports distinguish index, selected group, raw-study and prospective-seal hashes. Editing a case ID disables stale exports until that case is loaded.

## Reproduce

Python standard library only; the local interpreter is recorded in results/environment.json.

```sh
python3 research/study.py
python3 research/check_study.py
python3 research/check_controls.py
python3 build.py
python3 -m http.server 8000 --directory website
```

Open http://localhost:8000. Keep the committed prospective seal unchanged. The evaluator checks protocol, generator and cohort hashes before scoring. The independent checker uses 60-digit Decimal affine recurrences in principal coordinates; the evaluator uses world-coordinate matrices and iteration. Exact Euler boundaries are checked independently with rational world-coordinate iteration. Seven known answers, six planted corruptions, five malformed inputs, 18,432 transformed/order contexts, fixed-time refinement and byte-identical same-interpreter replay passed locally.

Fifteen Euler threshold labels needed exact-arithmetic corrections. No frozen input, threshold, numerical endpoint or primary comparison changed. See DEVIATIONS.md and results/correction-record.json; the original full output and logs are retained privately. No failed run was silently replaced.

## Evidence and scope

PROTOCOL.md and inputs/seal.json record the prospective question and cohort. FINDINGS.md reports all methods, including stiff-case limitations and the authored small-proxy gate. SOURCES.md and NOTICE.md distinguish the paper from this implementation. QA.md records actual browser checks and remaining manual gaps. Original code is under MIT; acquired papers, figures, webpages, private contact notes and correspondence are excluded.

The linked authors' repository contains only a README at the pinned revision. No source implementation, model weights, dataset, GPU experiment, learned denoiser, stochastic sampler, CFG, inversion, outer optimization, FID, CLIP or NeRF result was run. Same-interpreter replay is distinct from fresh-environment reproduction. No statistical interval, deployment rate, usability efficacy or general nonlinear guarantee is claimed.
