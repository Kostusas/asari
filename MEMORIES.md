# MEMORIES.md

- Current state: Pixi env in `pixi.toml` (Python 3.11, PyPI deps); `asari/analyze.py` handles missing DB matches; Stage‑2 noise modeling is the current focus.
- Decisions: Pin numpy to >=2.0,<2.3; treat QTOF test-data as smoke-test; use time‑based continuity (seconds) instead of scan counts in Stage‑2; compare global noise estimators before choosing a default.
- Conventions: Use Pixi for env management; aim for a single user parameter (ppm) with data‑derived defaults; capture conceptual decisions in `PLANS.md`.
- Gotchas: QTOF data can require different peak/noise defaults; mass accuracy estimation can be missing if DB has no matches.
- Evidence / Metrics: test-data mzML files include scan start times; median MS1 Δt ~0.129 s (≈7.75 Hz).
- Artifacts: `notes/PARAMETER_MAP.md`, `notes/PARAMETER_ASSESSMENT.md`, `notes/STAGE2_NOISE_MODEL.md`, `notes/NOISE_METHODS_COMPARISON.md`, `notebooks/intensity_global_distribution.ipynb`, `notebooks/prototyping.py`.
- Deferrals: Stage‑5 (peak detection) changes deferred until Stage‑2 noise estimator is selected.
- Open questions / TODO: Which QTOF/Orbitrap datasets define acceptance; which global noise estimator is most stable; how to validate thresholds across instruments.
- Direction: open to algorithm changes that normalize/standardize data across instruments, not only auto‑deriving parameters.
