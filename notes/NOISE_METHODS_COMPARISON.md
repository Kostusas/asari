# NOISE_METHODS_COMPARISON.md

Compare three global noise‑scale estimators for Stage‑2:
1) **m/z‑domain residuals**
2) **temporal noise analysis**
3) **quantile/MAD baseline**

Goal: quantify how different these methods are on the same mzML data and
decide which is the most stable + physically meaningful for global noise scale.

## Data and scope

- Use `test-data/*.mzML` (MS1 only).
- Report per‑file and global noise estimates.
- Compare stability across files and sensitivity to signal density.

## Method definitions (analysis spec)

### A) Quantile/MAD (baseline method)
1. Collect all positive intensities \(I\) (optionally log10).
2. Estimate:
   - \(\mu = Q_{0.10}(I)\)
   - \(\sigma = 1.4826 \cdot \mathrm{MAD}(I)\)
3. Output global noise scale \(\sigma\), plus \(\mu\).

### B) Temporal noise (high‑frequency in time)
1. Choose a set of m/z bins (e.g., 0.001 m/z bins, or top‑K most frequent bins).
2. For each bin, build a time series over scans (missing values = 0).
3. Estimate noise from high‑frequency residuals:
   - Option 1: first‑difference \(\Delta x_t = x_t - x_{t-1}\)
   - \(\sigma_{\text{time}} \approx \mathrm{MAD}(\Delta x) / (0.6745\sqrt{2})\)
4. Aggregate across bins to a global noise scale (median or trimmed mean).

### C) m/z‑domain residuals (high‑frequency in m/z)
1. For each scan, sort peaks by m/z.
2. Smooth intensity over m/z (kernel width tied to ppm or fixed m/z window).
3. Residuals \(r = I - \tilde{I}\) represent noise.
4. \(\sigma_{\text{mz}} = 1.4826 \cdot \mathrm{MAD}(r)\) aggregated across scans.

## Comparison metrics

- **Scale agreement**: ratio between methods (e.g., \(\sigma_{\text{time}}/\sigma_{\text{quantile}}\)).
- **Stability**: variance across files.
- **Sensitivity to signal density**: compare runs with high vs low peak counts.
- **Runtime**: rough cost per file.

## Outputs

- Table: per‑file \(\sigma\) for each method.
- Plots: per‑method distributions and method‑to‑method ratios.
- Recommendation: pick the most stable + physically justified estimator.

## Implementation notes

- Keep it global (per file), no per‑scan/per‑track noise for now.
- Use log10 intensities only if raw intensity scale is too skewed.
- Downsample if needed to control memory/time.
