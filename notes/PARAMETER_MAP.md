# PARAMETER_MAP.md

This map links asari parameters to algorithm stages, key code locations, and
machine-sensitive behaviors. It is the baseline inventory for deciding which
parameters can be derived or which steps need algorithmic normalization.

## Stage 1: Per-sample mass-track extraction and binning
- Parameters: `mz_tolerance_ppm`, `min_intensity_threshold`, `min_timepoints`, `min_peak_height`
- Code: `asari/chromatograms.py` (`extract_massTracks_`, `get_thousandth_bins`, `bin_to_mass_tracks`)
- Notes: filters based on intensity scale and scan-rate implied by `min_timepoints`

## Stage 2: Mass-track splitting/merging within bins
- Parameters: `mz_tolerance_ppm`
- Code: `asari/chromatograms.py` (`bin_to_mass_tracks`, `merge_two_mass_tracks`), `asari/mass_functions.py` (`check_close_mzs`)
- Notes: m/z crowding differs by instrument; ppm-based binning is a key sensitivity

## Stage 3: Anchor detection and reference selection
- Parameters: `mz_tolerance_ppm`
- Code: `asari/workflow.py` (`find_mzdiff_pairs_from_masstracks`, reference chosen by number of anchors)
- Notes: anchor density and isotopic pairing depend on resolution and noise

## Stage 4: MassGrid alignment and m/z correction
- Parameters: `project_sample_number_small`, `mz_tolerance_ppm`, `correction_tolerance_ppm`
- Code: `asari/constructors.py` (`MassGrid`, `CompositeMap.construct_mass_grid`),
  `asari/mass_functions.py` (`landmark_guided_mapping`, `mass_paired_mapping`)
- Notes: correction triggers depend on anchor coverage and ppm assumptions

## Stage 5: RT landmark selection and alignment
- Parameters: `cal_min_peak_height`, `peak_number_rt_calibration`,
  `num_lowess_iterations`, `max_retention_shift`, `rt_align_on`, `drop_unaligned_samples`
- Implicit thresholds: `selectivity > 0.99`, `min_prominence_ratio = 0.2`, `min_fwhm = 3`
- Code: `asari/constructors.py` (`set_RT_reference`, `calibrate_sample_RT`),
  `asari/chromatograms.py` (`rt_lowess_calibration`)
- Notes: landmark selection uses absolute intensity thresholds

## Stage 6: Composite track building
- Parameters: indirect from prior steps
- Code: `asari/constructors.py` (`build_composite_tracks`)
- Notes: sensitivity propagates from mass alignment + RT alignment

## Stage 7: Peak detection on composite tracks
- Parameters: `min_intensity_threshold`, `min_peak_height`, `min_peak_ratio`,
  `min_timepoints` (via `min_fwhm`), `wlen`, `signal_noise_ratio`, `gaussian_shape`,
  derived `min_prominence_threshold = 0.33 * min_peak_height`
- Implicit constants/heuristics:
  - intensity ceiling `1e8`
  - smoothing rules based on `noise_level` and `min_peak_height`
  - ROI gap allowance (2 scans)
  - `min_prominence_ratio = 0.02`
  - noise estimation window (padding 30, N=100)
- Code: `asari/peaks.py` (`stats_detect_elution_peaks`, `audit_mass_track`,
  `detect_evaluate_peaks_on_roi`, `compute_noise_by_flanks`)
- Notes: most machine sensitivity here (intensity scale + scan rate + noise)

## Stage 8: Feature table filtering
- Parameters: `_snr=2`, `_peak_shape=0.7`, `_cSelectivity=0.7` (hard-coded defaults)
- Code: `asari/experiment.py` (`export_feature_tables`)
- Notes: thresholds are global, not instrument-specific

## Stage 9: Annotation and DB mass calibration
- Parameters: `mz_tolerance_ppm`, `mode`, `check_isotope_ratio`
- Implicit threshold: `required_calibrate_threshold = 2 ppm`
- Code: `asari/experiment.py` (`db_mass_calibrate`, `annotate`)
- Notes: mass accuracy assumptions vary by instrument

## Stage 10: Autoheight path (optional)
- Parameters: `autoheight`, `dynamic_range`, `min_min_peak_height`, `num_files_to_check`
- Code: `asari/analyze.py` (`estimate_min_peak_height`), `asari/main.py` (`update_peak_detection_params`)
- Notes: sensitive to absolute intensity distributions

## Gaps and unused or weakly connected parameters
- `mass_range` appears unused in current processing path.
- `rtime_tolerance` is used only in `annotate_user_table`, not in LC processing.
