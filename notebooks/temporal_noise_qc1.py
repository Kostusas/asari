# %%
# Temporal noise prototype on QC1 (no zero-filling for track gaps).
# - 1st-order nearest-differences
# - 2nd-order symmetric (local linear) residuals

# %%
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from asari.chromatograms import extract_massTracks_


# %%
# Input data
data_path = Path("../test-data/QC2_rtclip.mzML")
assert data_path.exists(), f"Missing file: {data_path}"

# Use asari post-merging tracks, but ignore zero-filled gaps when computing diffs.
params = dict(
    mz_tolerance_ppm=5,
    min_intensity=100,
    min_timepoints=5,
    min_peak_height=1000,
)

extract = extract_massTracks_(str(data_path), **params)
rt_times = np.asarray(extract["rt_times"], dtype=float)
tracks = extract["tracks"]

scan_dts = np.diff(rt_times)
median_dt = float(np.median(scan_dts))
tau_max = 2.0 * median_dt

print(f"Tracks: {len(tracks)}")
print(f"Median scan dt: {median_dt:.4f} s; tau_max: {tau_max:.4f} s")


# %%
def mad(x: np.ndarray) -> float:
    if x.size == 0:
        return np.nan
    med = np.median(x)
    return np.median(np.abs(x - med))


def sigma_from_first_diff(t: np.ndarray, x: np.ndarray, tau_max: float) -> tuple[float, int]:
    if x.size < 2:
        return np.nan, 0
    dt = np.diff(t)
    d = np.diff(x)
    keep = dt <= tau_max
    d = d[keep]
    if d.size == 0:
        return np.nan, 0
    sigma = mad(d) / (0.6745 * np.sqrt(2.0))
    return sigma, int(d.size)


def sigma_from_second_order(t: np.ndarray, x: np.ndarray, tau_max: float) -> tuple[float, int]:
    if x.size < 3:
        return np.nan, 0
    t_prev = t[:-2]
    t_mid = t[1:-1]
    t_next = t[2:]
    x_prev = x[:-2]
    x_mid = x[1:-1]
    x_next = x[2:]

    dt_prev = t_mid - t_prev
    dt_next = t_next - t_mid
    denom = t_next - t_prev
    valid = (dt_prev <= tau_max) & (dt_next <= tau_max) & (denom > 0)
    if not np.any(valid):
        return np.nan, 0

    w = dt_prev[valid] / denom[valid]
    x_hat = (1.0 - w) * x_prev[valid] + w * x_next[valid]
    r = x_mid[valid] - x_hat

    # Normalize by noise variance factor for each w
    c = 1.0 + (1.0 - w) ** 2 + w**2
    r_norm = r / np.sqrt(c)

    sigma = mad(r_norm) / 0.6745
    return sigma, int(r_norm.size)


# %%
def max_derivative(t: np.ndarray, x: np.ndarray, tau_max: float) -> float:
    if x.size < 2:
        return np.nan
    dt = np.diff(t)
    dx = np.diff(x)
    keep = (dt > 0) & (dt <= tau_max)
    if not np.any(keep):
        return np.nan
    deriv = dx[keep] / dt[keep]
    return float(np.max(np.abs(deriv)))


def max_curvature(t: np.ndarray, x: np.ndarray, tau_max: float) -> float:
    if x.size < 3:
        return np.nan
    t_prev = t[:-2]
    t_mid = t[1:-1]
    t_next = t[2:]
    x_prev = x[:-2]
    x_mid = x[1:-1]
    x_next = x[2:]

    dt_prev = t_mid - t_prev
    dt_next = t_next - t_mid
    valid = (dt_prev > 0) & (dt_next > 0) & (dt_prev <= tau_max) & (dt_next <= tau_max)
    if not np.any(valid):
        return np.nan

    d1_prev = (x_mid[valid] - x_prev[valid]) / dt_prev[valid]
    d1_next = (x_next[valid] - x_mid[valid]) / dt_next[valid]
    curv = 2.0 * (d1_next - d1_prev) / (dt_next[valid] + dt_prev[valid])
    return float(np.max(np.abs(curv)))


# %%
rows = []
for track_index, (mz, intensity_track) in enumerate(tracks):
    # Treat zero-filled gaps as missing; only use observed points.
    idx = np.nonzero(intensity_track > 0)[0]
    if idx.size < 2:
        continue

    t = rt_times[idx]
    x = intensity_track[idx].astype(float)

    sigma1, n_pairs = sigma_from_first_diff(t, x, tau_max)
    sigma2, n_triples = sigma_from_second_order(t, x, tau_max)
    max_intensity = float(np.max(x)) if x.size else np.nan
    max_d = max_derivative(t, x, tau_max)
    max_c = max_curvature(t, x, tau_max)

    rows.append(
        {
            "track_index": track_index,
            "mz": float(mz),
            "n_points": int(idx.size),
            "n_pairs": n_pairs,
            "n_triples": n_triples,
            "max_intensity": max_intensity,
            "max_derivative": max_d,
            "max_curvature": max_c,
            "sigma_first": sigma1,
            "sigma_second": sigma2,
            "var_first": sigma1**2 if np.isfinite(sigma1) else np.nan,
            "var_second": sigma2**2 if np.isfinite(sigma2) else np.nan,
        }
    )

df = pd.DataFrame(rows)
df.head()


# %%
print(df[["sigma_first", "sigma_second"]].describe())


# %%
def weighted_var(df: pd.DataFrame, score_col: str, var_col: str, *, eps: float = 1e-12) -> tuple[float, float, int]:
    """Inverse-score weighting; excludes zero/invalid scores."""
    score = df[score_col].to_numpy(dtype=float)
    valid_score = np.isfinite(score) & (score > 0)
    if not np.any(valid_score):
        return np.nan, np.nan, 0
    w = 1.0 / (score + eps)
    w = np.where(np.isfinite(w), w, np.nan)
    var = df[var_col].to_numpy(dtype=float)
    mask = np.isfinite(w) & np.isfinite(var) & valid_score
    if not np.any(mask):
        return np.nan, np.nan, 0
    wsum = np.sum(w[mask])
    wmean_var = np.sum(w[mask] * var[mask]) / wsum if wsum > 0 else np.nan
    return wmean_var, np.sqrt(wmean_var) if np.isfinite(wmean_var) else np.nan, int(mask.sum())


for score_col in ["max_intensity", "max_derivative", "max_curvature"]:
    w_v1, w_s1, n1 = weighted_var(df, score_col, "var_first")
    w_v2, w_s2, n2 = weighted_var(df, score_col, "var_second")
    print(
        f"Weighted var ({score_col}): "
        f"first={w_v1:.6g} (sigma={w_s1:.4g}), "
        f"second={w_v2:.6g} (sigma={w_s2:.4g}) "
        f"(n1={n1}, n2={n2})"
    )


# %%
plt.figure(figsize=(10, 5))
plt.scatter(df["mz"], df["var_first"], s=6, alpha=0.3, label="1st-order var")
plt.scatter(df["mz"], df["var_second"], s=6, alpha=0.3, label="2nd-order var")
plt.yscale("log")
plt.xlabel("m/z")
plt.ylabel("Variance (log scale)")
plt.title("Temporal noise variance vs m/z (QC1)")
plt.legend()
plt.tight_layout()
plt.show()


# %%
# 2D heatmap of tracks (m/z vs RT)
mz_values = np.array([mz for mz, _ in tracks], dtype=float)
sort_idx = np.argsort(mz_values)
mz_sorted = mz_values[sort_idx]

# Downsample RT for a lighter heatmap if needed
rt_stride = max(1, len(rt_times) // 2000)
rt_idx = np.arange(0, len(rt_times), rt_stride)

heat = np.stack([tracks[i][1][rt_idx] for i in sort_idx]).astype(float)
heat = np.where(heat > 0, heat, np.nan)

plt.figure(figsize=(12, 6))
plt.imshow(
    np.log1p(heat),
    aspect="auto",
    origin="lower",
    extent=[rt_times[rt_idx][0], rt_times[rt_idx][-1], mz_sorted[0], mz_sorted[-1]],
)
plt.colorbar(label="log1p intensity")
plt.xlabel("RT (s)")
plt.ylabel("m/z")
plt.title("QC1 heatmap (log1p intensity)")
plt.tight_layout()
plt.show()


# %%
# 1D slices selected by max_intensity: 3 lowest, 3 middle, 3 highest
df_by_index = df.set_index("track_index")

def plot_track_by_index(idx: int, label: str | None = None) -> None:
    mz = mz_values[idx]
    intensity_track = tracks[idx][1]

    nz = np.nonzero(intensity_track > 0)[0]
    t = rt_times[nz]
    x = intensity_track[nz].astype(float)

    sigma1 = df_by_index.loc[idx, "sigma_first"] if idx in df_by_index.index else np.nan
    sigma2 = df_by_index.loc[idx, "sigma_second"] if idx in df_by_index.index else np.nan

    plt.figure(figsize=(10, 3))
    plt.plot(t, x, lw=1.0)
    plt.xlabel("Log RT (s)")
    plt.ylabel("Log Intensity")
    plt.xscale("log")
    plt.yscale("log")
    prefix = f"[{label}] " if label else ""
    plt.title(f"{prefix}m/z ~ {mz:.4f} (sigma1={sigma1:.2f}, sigma2={sigma2:.2f})")
    plt.tight_layout()


df_sel = df[np.isfinite(df["max_intensity"])].sort_values("max_intensity").reset_index(drop=True)
if len(df_sel) > 0:
    n = len(df_sel)
    low_idx = list(range(min(3, n)))
    mid_center = n // 2
    mid_idx = [max(0, mid_center - 1), mid_center, min(n - 1, mid_center + 1)]
    high_idx = list(range(max(0, n - 3), n))

    ordered = []
    seen = set()
    for i in low_idx + mid_idx + high_idx:
        if i not in seen:
            ordered.append(i)
            seen.add(i)

    for i in ordered:
        row = df_sel.iloc[i]
        track_idx = int(row["track_index"])
        if i in low_idx:
            label = "low"
        elif i in high_idx:
            label = "high"
        else:
            label = "mid"
        plot_track_by_index(track_idx, label=label)
        plt.show()


# %%
# Optional: filter tracks with too few pairs/triples
min_pairs = 5
min_triples = 5
df_filt = df[(df["n_pairs"] >= min_pairs) & (df["n_triples"] >= min_triples)]
df_filt[["sigma_first", "sigma_second"]].describe()

# %% 
# plot sigma per mass track vs max intensity on that track
plt.figure(figsize=(10, 5))
plt.scatter(df_filt["max_intensity"], df_filt["sigma_first"], s=6, alpha=0.3, label="1st-order sigma")
plt.xscale("log")
plt.yscale("log")
plt.xlabel("Max Intensity")
plt.ylabel("Sigma")
plt.show()
# %%

# plot the largest max intensity track
max_intensity_idx = df_filt["max_intensity"].idxmax()
plot_track_by_index(int(df_filt.loc[max_intensity_idx, "track_index"]), label="max intensity")
plt.show()
# %%
