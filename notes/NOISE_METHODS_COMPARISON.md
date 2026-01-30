# NOISE_METHODS_COMPARISON.md

Compare two global noise‑scale estimators for Stage‑2:
1) **quantile/MAD baseline**
2) **temporal noise analysis**

Goal: quantify how different these methods are on the same mzML data and
decide which is the most stable + physically meaningful for global noise scale.

## Data and scope

- Use `test-data/*.mzML` (MS1 only).
- Report per‑file and global noise estimates.
- Compare stability across files and sensitivity to signal density.

## Method definitions (analysis spec)

### A) Quantile/MAD (baseline method)
1. Collect all positive intensities $I$ (optionally log10).
2. Estimate:
   - $\mu = Q_{0.10}(I)$
   - $\sigma = 1.4826 \cdot \mathrm{MAD}(I)$
3. Output global noise scale $\sigma$, plus $\mu$.

#### Stage‑2 gating using $(\mu, \sigma)$

Replace absolute intensity thresholds with SNR‑based thresholds:
- **Point‑level gating**: keep a point if
$$
i \ge \mu + k_{\text{pt}} \sigma
$$
- **Track‑level gating**: keep a track if
$$
\max(T) \ge \mu + k_{\text{trk}} \sigma
$$

New unitless parameters:
- $k_{\text{pt}}$: point‑level SNR threshold (e.g., 2)
- $k_{\text{trk}}$: track‑level SNR threshold (e.g., 5)

### B) Temporal noise (high‑frequency in time)
1. Choose a set of m/z bins (e.g., 0.001 m/z bins, or top‑K most frequent bins).
2. For each bin, build a time series over scans (missing values omitted).
3. Estimate noise from high‑frequency residuals:
   - Option 1: first‑difference $\Delta x_t = x_t - x_{t-1}$
   - $\sigma_{\text{time}} \approx \mathrm{MAD}(\Delta x) / (0.6745\sqrt{2})$
4. Aggregate across bins to a global noise scale (median or trimmed mean).
5. For Stage‑2 gating, reuse $\mu = Q_{0.10}(I)$ and substitute $\sigma \leftarrow \sigma_{\text{time}}$.

#### Temporal noise math (nearest‑differences, irregular grid)

Per m/z bin, observe sparse points:
$$
\{(t_k, x_k)\}_{k=1}^n,\quad x_k = s(t_k) + \varepsilon_k
$$
with smooth signal $s(t)$ and i.i.d. noise $\varepsilon_k$ (variance $\sigma^2$).

**Nearest‑differences (smallest filter):**
$$
d_k = x_k - x_{k-1}
$$
Then:
$$
d_k = (s(t_k) - s(t_{k-1})) + (\varepsilon_k - \varepsilon_{k-1})
$$
If $\Delta t_k = t_k - t_{k-1}$ is small vs. peak width, the signal term is small and
$$
\mathrm{Var}(d_k) \approx 2\sigma^2
$$
So a robust estimator is:
$$
\hat{\sigma} = \frac{\mathrm{MAD}(d)}{0.6745\sqrt{2}}
$$

**Derivation details (make it explicit):**
Assume $x_k = s(t_k) + \varepsilon_k$, with i.i.d. $\varepsilon_k$ and
$\mathrm{Var}(\varepsilon_k)=\sigma^2$. For consecutive observed points,
$$
d_k = x_k - x_{k-1}
    = \big[s(t_k)-s(t_{k-1})\big] + \big[\varepsilon_k-\varepsilon_{k-1}\big].
$$
If $s(t)$ varies slowly over $\Delta t_k$, then
$$
s(t_k)-s(t_{k-1}) \approx s'(\xi)\,\Delta t_k \quad (\text{small when } \Delta t_k \ll \text{peak width}).
$$
Dropping that small term yields
$$
d_k \approx \varepsilon_k - \varepsilon_{k-1},
$$
and by independence,
$$
\mathrm{Var}(d_k)=\mathrm{Var}(\varepsilon_k)+\mathrm{Var}(\varepsilon_{k-1})=2\sigma^2.
$$
Thus $\sigma$ is estimated from the spread of $d_k$ via the MAD scaling above.

**Irregular sampling / centroiding gaps:**
- Do **not** insert zeros; treat missing as missing.
- Only use pairs with $\Delta t_k \le \tau_{\max}$ to avoid large‑gap leakage.

**Symmetric alternative (second‑order signal leakage):**

Uniform grid (constant $\Delta t$):
$$
r_k = x_k - \frac{x_{k-1}+x_{k+1}}{2}
$$
Signal term:
$$
s(t_k) - \frac{s(t_{k-1})+s(t_{k+1})}{2}
= -\tfrac{1}{2}s''(t_k)\Delta t^2 + O(\Delta t^4)
$$
Noise term:
$$
r_k = \varepsilon_k - \tfrac{1}{2}\varepsilon_{k-1} - \tfrac{1}{2}\varepsilon_{k+1}
$$
Variance:
$$
\mathrm{Var}(r_k)=\sigma^2(1+0.25+0.25)=1.5\sigma^2
$$
Estimator:
$$
\hat{\sigma}=\frac{\mathrm{MAD}(r)}{0.6745\sqrt{1.5}}
$$

Second‑difference form (same idea):
$$
\delta^2 x_k = x_{k+1}-2x_k+x_{k-1}
$$
Signal term $\approx s''(t_k)\Delta t^2$, noise variance $6\sigma^2$, so
$$
\hat{\sigma}=\frac{\mathrm{MAD}(\delta^2 x)}{0.6745\sqrt{6}}.
$$

Irregular grid version: use the local linear interpolation residual
$r_k=x_k-\hat{x}_k$ with $\hat{x}_k=(1-w)x_{k-1}+w x_{k+1}$; it cancels
first‑order variation and leaves curvature‑only leakage (second‑order).

**Higher‑order differences (conceptual):**

Uniform grid m‑th difference:
$$
\Delta^m x_k = \sum_{i=0}^m (-1)^i \binom{m}{i} x_{k+m-i}
$$
Signal leakage scales as $O(\Delta t^m)$ for smooth $s(t)$, but noise variance grows:
$$
\mathrm{Var}(\Delta^m x_k)=\sigma^2 \sum_{i=0}^m \binom{m}{i}^2
$$
Estimator:
$$
\hat{\sigma}=\frac{\mathrm{MAD}(\Delta^m x)}{0.6745\sqrt{\sum_i \binom{m}{i}^2}}
$$
Example (4th difference): coefficients $[1,-4,6,-4,1]$, variance factor $70$.

Tradeoff: higher order reduces signal leakage but needs more points and
amplifies noise strongly; irregular grids typically require local polynomial
fits instead of fixed stencils.

**Optional local linear residual (still local):**
Use linear interpolation from neighbors (do **not** include $x_k$ on the RHS):
$$
\hat{x}_k = (1-w)\,x_{k-1} + w\,x_{k+1},\quad
w = \frac{t_k - t_{k-1}}{t_{k+1}-t_{k-1}}
$$
This is equivalent to $\hat{x}_k = x_{k-1} + w(x_{k+1}-x_{k-1})$ and assumes
$s(t)$ is locally linear between $t_{k-1}$ and $t_{k+1}$.
$$
r_k = x_k - \hat{x}_k
$$
Noise variance factor for the residual:
$$
c(w) = \mathrm{Var}(r_k)/\sigma^2 = 1 + (1-w)^2 + w^2
$$
Derivation (i.i.d. noise, $\mathrm{Var}(\varepsilon_k)=\sigma^2$):
$$
r_k = x_k - \hat{x}_k
    = \big[s(t_k) - (1-w)s(t_{k-1}) - w s(t_{k+1})\big]
      + \big[\varepsilon_k - (1-w)\varepsilon_{k-1} - w\varepsilon_{k+1}\big]
    \approx \varepsilon_k - (1-w)\varepsilon_{k-1} - w\varepsilon_{k+1}
$$
The approximation drops the local curvature term. Using Taylor expansion,
$$
s(t_k) - (1-w)s(t_{k-1}) - w s(t_{k+1})
\approx \tfrac{1}{2}s''(\xi)\,(t_{k+1}-t_{k-1})^2\,w(1-w)
$$
so the residual is noise‑dominated when spacing is small relative to peak width
(i.e., $s''$ is small over the interval).
$$
\mathrm{Var}(r_k) = \sigma^2\big(1 + (1-w)^2 + w^2\big)
$$
since cross‑covariances are zero for independent noise.

Estimator:
$$
\hat{\sigma} = \frac{\mathrm{MAD}(r)}{0.6745\sqrt{c(w)}}
$$
For equal spacing, $w=0.5$ and $c(w)=1.5$.

## Why we are not using m/z‑domain residuals

We drop m/z‑residual noise for Stage‑2 because it confounds **chemical structure**
with noise:
- In a single scan, local m/z structure is dominated by isotopes/adducts/peak
  crowding rather than stochastic noise, so residuals are signal‑bearing.
- The smoothing kernel is tightly coupled to ppm model and instrument resolution,
  making the estimator sensitive to m/z density and instrument class.
- As peak density rises, residual variance inflates even if electronic noise is
  unchanged, so it is unstable as a *global* noise scale.

We can revisit m/z residuals later as a **diagnostic** (after masking high‑signal
regions), but it is not a reliable default estimator.

## Stage‑2 parameter mapping (for clarity)

Replace:
- `min_intensity_threshold` (absolute point cutoff)
- `min_peak_height` (absolute track cutoff)

With noise‑relative thresholds:
- Point‑level: $i < \mu + k_{\text{pt}}\sigma$ (discard)
- Track‑level: $\max(\text{bin}) < \mu + k_{\text{trk}}\sigma$ (discard)

These thresholds are instrument‑agnostic when $\mu, \sigma$ are data‑derived.

## Optional variants (not in current comparison)

- **Per‑scan noise**: estimate $(\mu_s, \sigma_s)$ per scan to adapt to RT drift.
- **Windowed‑RT noise**: estimate $(\mu_W, \sigma_W)$ in a local RT window for stability.

## Comparison metrics

- **Scale agreement**: ratio between methods (e.g., $\sigma_{\text{time}}/\sigma_{\text{quantile}}$).
- **Stability**: variance across files.
- **Sensitivity to signal density**: compare runs with high vs low peak counts.
- **Runtime**: rough cost per file.

## Outputs

- Table: per‑file $\sigma$ for each method.
- Plots: per‑method distributions and method‑to‑method ratios.
- Recommendation: pick the most stable + physically justified estimator.

## Implementation notes

- Keep it global (per file), no per‑scan/per‑track noise for now.
- Use log10 intensities only if raw intensity scale is too skewed.
- Downsample if needed to control memory/time.
- Current prototype preference: 1st‑order temporal differences with inverse
  intensity weighting; exclude tracks with zero max intensity from weighting.

## Observation: sigma vs intensity trend (QC prototype)

The log-log plot of per-track $\sigma$ vs max intensity suggests:
- **Broad spread** in $\sigma$ at a given intensity (noise is not uniform).
- **Possible upward trend** in $\sigma$ with intensity, consistent with
  **heteroscedastic noise** (variance grows with signal).

Implications:
- A single global $\sigma$ is a compromise: it may under-penalize high-intensity
  tracks and over-penalize low-intensity tracks.

Suggested diagnostics / next steps:
1) Fit a simple intensity-dependent model, e.g.
   $$\sigma^2(I) = \sigma_0^2 + \alpha I + \beta I^2$$
   and check whether slopes match Poisson-like ($\sigma \propto \sqrt{I}$) or
   multiplicative ($\sigma \propto I$) regimes.
2) Bin tracks by max intensity and compute median $\sigma$ per bin to check
   monotonicity and regime changes.
3) Try intensity-normalized residuals, e.g. $\Delta x / \sqrt{x}$ or
   $\Delta x / x$, and see if the variance flattens.

## Next steps (actionable)
- Add a binned $\sigma$ vs intensity plot (median + IQR) to quantify the trend.
- Try a simple heteroscedastic model fit and compare residual variance.
- Decide if Stage‑2 gating should use intensity‑dependent $\sigma(I)$ or keep a single global $\sigma$.
