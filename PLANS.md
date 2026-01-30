# PLANS.md

## Purpose / Big Picture
- This fork of asari aims to make LC-MS preprocessing machine-agnostic (Orbitrap, QTOF, others).
- The only user-facing parameter should be ppm threshold; other parameters should be derived from data + metadata.
- Replace Orbitrap-specific hard-coded defaults with physically meaningful, instrument-agnostic parameters.
- Reference map: `notes/PARAMETER_MAP.md`
- Parameter assessment: `notes/PARAMETER_ASSESSMENT.md`
- Noise method comparison: `notes/NOISE_METHODS_COMPARISON.md`

## Conversation Summary
- Goal: generalize asari to be instrument‑agnostic with ppm as the only user‑visible parameter; focus Stage‑2 first, defer Stage‑5.
- Agreed to use **time (seconds)** rather than scan counts for continuity thresholds; scan timing exists in test data.
- Decided to treat noise as the scale for thresholds; compare global noise estimators (quantile/MAD vs temporal).
- M/z crowding and centroiding differences are out of scope for now to keep the generalization focused.
- Created a parameter inventory and assessment to locate machine‑sensitive steps and implicit constants.
- Built an intensity distribution notebook with MAD and quantile summaries for sanity checks.
- Pixi environment stabilized (Python 3.11 + numpy pin) and `asari analyze` now handles missing DB matches.
- Built a temporal‑noise prototype notebook (QC data, 1st/2nd order differences, inverse-score weighting, no zero-filling).
- Added QC visualizations (RT × m/z heatmap + track slices) and sigma vs intensity plot.
- Observed broad sigma spread vs intensity with possible upward trend (heteroscedastic noise).

## Progress (checkboxes + timestamps)
- [x] 2026-01-28: Set up Pixi env + Jupyter task and notebook scaffold.
- [x] 2026-01-28: Fixed Pixi install by pinning numpy; validated `asari analyze` on test-data.
- [x] 2026-01-28: Guarded `asari analyze` when no DB matches.
- [x] 2026-01-28: Build parameter inventory (docs + code) and tag machine-specific spots.
- [x] 2026-01-28: Draft Stage‑2 noise model note + intensity distribution notebook (MAD added).
- [ ] 2026-01-29: Compare global noise estimators (quantile/MAD vs temporal).
- [x] 2026-01-29: Prototype temporal noise estimators on QC data and add visualization (heatmap + track slices + sigma vs intensity).

## Surprises & Discoveries (evidence snippets)
- Pixi resolve failed due to numba/matchms constraints; fixed by pinning numpy <2.3.
- `asari analyze` crashed when no DB match found; now prints a message.
- test-data are QTOF; may need tuned parameters (ppm, peak height, noise).
- Open issue requests Q-TOF parameter guidance; autoheight may need TOF-aware handling.
- Noise estimator choice may materially change which tracks survive Stage‑2 filtering.
- test-data mzML files include scan start times; median MS1 Δt ~0.129 s (≈7.75 Hz).
- Sigma vs max intensity shows broad spread and a possible upward trend (heteroscedastic noise).

## Decision Log (decision + rationale + date)
- 2026-01-28: Use Python 3.11 in Pixi (compatible with dependency set).
- 2026-01-28: Pin numpy to >=2.0,<2.3 to satisfy numba/matchms constraints.
- 2026-01-28: Treat QTOF test-data as smoke-test only unless parameters are tuned.
- 2026-01-28: Explore algorithmic normalization steps (not just parameter tuning) for cross-instrument comparability.
- 2026-01-28: Focus Stage‑2 on noise‑normalized thresholds; defer Stage‑5 changes.
- 2026-01-28: Use time‑based continuity (seconds) rather than scan counts for Stage‑2.
- 2026-01-28: Compare multiple global noise estimators before selecting a default.
- 2026-01-29: Drop m/z‑domain residuals from Stage‑2 noise comparison; residuals are confounded by chemical structure and instrument‑specific m/z density.
- 2026-01-29: Prefer first‑order temporal differences for noise (simplicity) and intensity‑based inverse weighting with zero‑max tracks excluded; keep higher‑order options as future work.

## Artifacts & References
- `notes/PARAMETER_MAP.md` (parameter → algorithm dependency map)
- `notes/PARAMETER_ASSESSMENT.md` (stage‑grouped sensitivity assessment)
- `notes/NOISE_METHODS_COMPARISON.md` (analysis spec, comparison metrics, and Stage‑2 noise model)
- `notebooks/intensity_global_distribution.ipynb` (global intensity distribution + MAD)
- `notebooks/prototyping.py` (Jupytext scratchpad)
- `notebooks/temporal_noise_qc1.py` (temporal-noise prototype + QC visualizations)

## Outcomes & Retrospective
- QC prototype suggests heteroscedastic noise (sigma increases with intensity), which may require an intensity-dependent model.

## Validation and Acceptance
- Acceptance criteria (initial):
  - QTOF and Orbitrap runs complete using only ppm threshold as user input.
  - Derived parameters are data-driven and documented with physical meaning.
  - Minimal regression vs baseline Orbitrap results on known datasets.
  - CLI + config remain simple and backward-compatible where possible.
- Validation ideas:
  - Run `asari analyze` and small `process` on at least one QTOF and one Orbitrap dataset.
  - Compare feature counts and RT alignment quality vs current defaults.
  - Inspect sigma vs intensity trend to decide if a heteroscedastic noise model is needed.
