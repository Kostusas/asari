# MEMORIES.md

- Current state: Pixi env in `pixi.toml` (Python 3.11, PyPI deps); `asari/analyze.py` handles missing DB matches; Stage‑2 noise modeling is the current focus.
- Decisions: Pin numpy to >=2.0,<2.3; treat QTOF test-data as smoke-test; use time‑based continuity (seconds) instead of scan counts in Stage‑2; compare quantile/MAD vs temporal noise estimators (drop m/z‑residuals as confounded by chemical structure); for temporal noise, prefer first‑order differences with intensity‑based inverse weighting (exclude zero‑max tracks) and keep higher‑order options as future work.
- Conventions: Use Pixi for env management; aim for a single user parameter (ppm) with data‑derived defaults; capture conceptual decisions in `PLANS.md`.
- Gotchas: QTOF data can require different peak/noise defaults; mass accuracy estimation can be missing if DB has no matches.
- Evidence / Metrics: test-data mzML files include scan start times; median MS1 Δt ~0.129 s (≈7.75 Hz); sigma vs max intensity shows broad spread and possible upward trend (heteroscedastic noise).
- Artifacts: `notes/PARAMETER_MAP.md`, `notes/PARAMETER_ASSESSMENT.md`, `notes/NOISE_METHODS_COMPARISON.md`, `notebooks/intensity_global_distribution.ipynb`, `notebooks/prototyping.py`, `notebooks/temporal_noise_qc1.py`.
- Deferrals: Stage‑5 (peak detection) changes deferred until Stage‑2 noise estimator is selected.
- Open questions / TODO: Which QTOF/Orbitrap datasets define acceptance; which of quantile/MAD vs temporal noise is most stable; whether an intensity-dependent (heteroscedastic) noise model is needed; how to validate thresholds across instruments.
- Direction: open to algorithm changes that normalize/standardize data across instruments, not only auto‑deriving parameters.
