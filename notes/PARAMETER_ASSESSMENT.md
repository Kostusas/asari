# PARAMETER_ASSESSMENT.md

All parameters from `asari/default_parameters.py`, excluding `mz_tolerance_ppm`,
grouped by coarse algorithm step. Each entry notes machine sensitivity, whether
we can generalize to a physical form, or whether we likely need an algorithm
change to remove/replace the parameter.

Legend:
- Sensitivity: H = high machine sensitivity, M = medium, L = low
- Action:
  - Generalize: convert to a physical or data-derived form
  - Redesign: change the algorithmic step to avoid the parameter
  - Keep: not machine-specific or operational only
- Priority: P0 (critical), P1 (important), P2 (low)

## Stage 0: Workflow / modality selection

| Parameter | Role / Where used | Sensitivity | Action | Priority |
| --- | --- | --- | --- | --- |
| `mode` | ionization mode | L | Keep | P2 |
| `workflow` | LC/GC/DIMS workflow selection | L | Keep | P2 |
| `retention_index_standards` | GC workflow RT index standards | L | Keep | P2 |
| `GC_Database`, `GC_Database_Manifest` | GC annotation resources | L | Keep | P2 |
| `mass_range` | (50, 2000) currently unused | M | Redesign: wire into extraction or remove | P2 |

## Stage 1: Auto-estimation (pre-parameterization)

| Parameter | Role / Where used | Sensitivity | Action | Priority |
| --- | --- | --- | --- | --- |
| `autoheight` | enable automatic min_peak_height estimate | M | Redesign: estimate noise scale, not absolute height | P1 |
| `min_min_peak_height` | lower bound in autoheight | M | Redesign: remove absolute bound; use noise-based floor | P1 |
| `dynamic_range` | scales min_peak_height in autoheight | M | Redesign: use robust quantile ratios | P1 |
| `num_files_to_check` | sample size for estimation | L | Keep | P2 |

## Stage 2: Mass-track extraction (per-sample)

| Parameter | Role / Where used | Sensitivity | Action | Priority |
| --- | --- | --- | --- | --- |
| `min_intensity_threshold` | baseline/noise floor; track filtering; used again in peak detection | H | Redesign: replace absolute threshold with noise quantiles/MAD | P0 |
| `min_timepoints` | min consecutive scans; drives peak width (`min_fwhm`) | H | Generalize: express in seconds via scan rate | P0 |
| `min_peak_height` | min peak height for bin validity; also used in peak detection + RT landmarks | H | Redesign: replace absolute height with SNR/percentile | P0 |

## Stage 3: Mass alignment / MassGrid

| Parameter | Role / Where used | Sensitivity | Action | Priority |
| --- | --- | --- | --- | --- |
| `correction_tolerance_ppm` | trigger m/z correction during alignment | M | Generalize: derive from landmark drift stats | P1 |
| `project_sample_number_small` | choose sample-wise vs centroiding strategy | L | Keep (computational heuristic) | P2 |
| `reference` | optional reference sample override | L | Keep | P2 |

## Stage 4: RT alignment (landmarks + lowess)

| Parameter | Role / Where used | Sensitivity | Action | Priority |
| --- | --- | --- | --- | --- |
| `rt_align_method` | LOWESS vs other (future) | M | Keep for now | P2 |
| `rt_align_on` | enable/disable RT alignment | L | Keep | P2 |
| `cal_min_peak_height` | RT landmark threshold | H | Redesign: use SNR/prominence instead of absolute height | P0 |
| `peak_number_rt_calibration` | minimum RT landmarks required | M | Generalize: function of run length/scan count | P1 |
| `max_retention_shift` | alignment constraint | M | Generalize: % of RT span or seconds | P1 |
| `num_lowess_iterations` | LOWESS smoothing iterations | L | Keep | P2 |
| `drop_unaligned_samples` | exclude failed alignments | L | Keep | P2 |
| `debug_rtime_align` | diagnostics | L | Keep | P2 |
| `rtime_tolerance` | used only in `annotate_user_table` | L | Keep (not LC processing) | P2 |

## Stage 5: Composite-track peak detection + quantification

| Parameter | Role / Where used | Sensitivity | Action | Priority |
| --- | --- | --- | --- | --- |
| `signal_noise_ratio` | SNR threshold for peak acceptance | H | Generalize: improve noise model; keep SNR semantics | P0 |
| `min_peak_ratio` | min peak height relative to track max | M | Generalize: use robust local contrast | P1 |
| `wlen` | prominence window size (scans) | H | Generalize: express in seconds / peak width | P0 |
| `gaussian_shape` | minimum peak-shape goodness | M | Generalize: normalize by noise/width | P1 |
| `peak_area` | sum/auc/gauss area calc | L | Keep | P2 |

## Stage 6: Annotation / post-processing

| Parameter | Role / Where used | Sensitivity | Action | Priority |
| --- | --- | --- | --- | --- |
| `check_isotope_ratio` | annotation behavior | L | Keep | P2 |

## Operational / I/O / bookkeeping (non-machine-sensitive)

`project_name`, `outdir`, `keep_intermediates`, `reuse_intermediates`, `database_mode`,
`multicores`, `target`, `single_file_qc_reports`, `spikeins`, `convert_raw`, `dask_ip`,
`sample_metadata`, `anno`, `compress`, `storage_format`, `output_feature_table`,
`mass_grid_mapping`, `annotation_filename`, `json_empricalCompounds`, `table_for_viz`,
`vizualization_max_samples`

## Implicit machine‑sensitive constants (not parameters)

These are hard‑coded in the algorithms and likely need redesign for cross‑instrument use:
- Intensity ceiling `1e8` and smoothing heuristics in `audit_mass_track`
- Noise estimation window sizes (padding 30, N=100)
- Prominence heuristics (`min_prominence_ratio`, `0.33 * min_peak_height`, `2*noise_level`)
- Selectivity threshold `>0.99` for RT landmarks
- ROI gap allowance (2 scans)

## Emerging high‑level direction (conceptual)

1) Convert scan‑count thresholds to **RT‑time units** (seconds) using scan rate,
   so `min_timepoints`, `wlen`, and RT thresholds are instrument‑agnostic.
2) Replace absolute intensity thresholds with **noise‑normalized metrics** (SNR,
   robust quantiles, MAD), removing dependence on raw scale.
3) Redefine RT landmark selection to be **prominence/shape‑based** rather than absolute height.
4) Treat mass‑correction thresholds as **data‑derived** from landmark drift statistics.
