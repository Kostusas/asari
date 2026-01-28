# STAGE2_NOISE_MODEL.md

Noise‑normalized intensity gating for **Stage 2 (mass‑track extraction)**.
This replaces absolute intensity thresholds with SNR‑based thresholds.

---

## Goal

Replace:
- `min_intensity_threshold` (absolute point cutoff)
- `min_peak_height` (absolute track cutoff)

With **noise‑relative** thresholds that generalize across instruments.

---

## A) Simple global‑noise model (lowest complexity)

Let raw intensities across all MS1 points be \( I = \{i_1, i_2, \dots\} \).

1) **Estimate global noise floor and spread**

- Noise floor \( \mu \) from a low percentile:
\[
\mu = Q_{0.10}(I)
\]

- Noise spread \( \sigma \) from a robust estimator:
\[
\sigma = 1.4826 \cdot \mathrm{MAD}(I)
\]

2) **Point‑level gating**

Keep a point if:
\[
i \ge \mu + k_{\text{pt}} \sigma
\]

3) **Track‑level gating**

For each candidate track \( T \), keep if:
\[
\max(T) \ge \mu + k_{\text{trk}} \sigma
\]

---

## B) Per‑scan noise (better physical alignment)

Noise varies across RT. Compute per scan.
For each scan \( s \), let its intensities be \( I_s \).

1) **Per‑scan noise**
\[
\mu_s = Q_{0.10}(I_s), \quad
\sigma_s = 1.4826 \cdot \mathrm{MAD}(I_s)
\]

2) **Point‑level gating**
\[
i \ge \mu_s + k_{\text{pt}} \sigma_s
\]

3) **Track‑level gating**

Define peak SNR for track \( T \):
\[
\mathrm{SNR}(T) = \max_{t \in T}\frac{i_t - \mu_{s(t)}}{\sigma_{s(t)}}
\]

Keep if:
\[
\mathrm{SNR}(T) \ge k_{\text{trk}}
\]

---

## C) Windowed‑RT noise (robust + stable)

Per‑scan noise can be noisy with few points.
Use an RT window \( W \) around scan \( s \).

1) **Window noise**
\[
\mu_W = Q_{0.10}(I_W),\quad
\sigma_W = 1.4826 \cdot \mathrm{MAD}(I_W)
\]

2) **Point‑level gating**
\[
i \ge \mu_W + k_{\text{pt}} \sigma_W
\]

3) **Track‑level gating**
\[
\mathrm{SNR}(T) = \max_{t \in T}\frac{i_t - \mu_W}{\sigma_W}
\]

Keep if:
\[
\mathrm{SNR}(T) \ge k_{\text{trk}}
\]

---

## Mapping to Stage 2 behavior

### Replace `min_intensity_threshold`
- Old: discard points with \( i < \text{min\_intensity\_threshold} \)
- New: discard points with \( i < \mu + k_{\text{pt}}\sigma \)

### Replace `min_peak_height`
- Old: discard bin if \( \max(\text{bin}) < \text{min\_peak\_height} \)
- New: discard bin if \( \max(\text{bin}) < \mu + k_{\text{trk}}\sigma \)

---

## New parameters (unitless)

- \( k_{\text{pt}} \): point‑level SNR threshold (e.g., 2)
- \( k_{\text{trk}} \): track‑level SNR threshold (e.g., 5)

These replace absolute intensity cutoffs and are instrument‑agnostic.

