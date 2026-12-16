"""
Nuevo benchmark sintético semanal para signal_coherence_filter.py.
Evalúa escenarios adicionales con deriva periódica, escalón/cambio de régimen
y ruido con valores atípicos frente a una línea base de desviación estándar.
"""

from __future__ import annotations

import time
from datetime import datetime
import numpy as np

from signal_coherence_filter import (
    calibrate_optimal_parameters,
    compute_series_coherence,
    filter_trajectories,
)


def make_scenario(
    scenario_type: str,
    n_coherent: int = 8,
    n_noisy: int = 8,
    n_steps: int = 64,
    seed: int = 2026,
) -> tuple[np.ndarray, np.ndarray, int]:
    """Genera trayectorias coherentes y ruidosas bajo distintos patrones de tendencia."""
    rng = np.random.default_rng(seed)
    t = np.linspace(0.0, 8.0 * np.pi, n_steps)

    if scenario_type == "linear_outliers":
        trend = 0.20 * t
        detrend_deg = 1
        coherent = [
            trend + np.cos(t) + 0.05 * rng.standard_normal(n_steps)
            for _ in range(n_coherent)
        ]
        noisy = []
        for _ in range(n_noisy):
            series = trend + np.cos(t + rng.uniform(0.0, 2.0 * np.pi)) + 0.75 * rng.standard_normal(n_steps)
            outlier_idx = rng.choice(n_steps, size=max(2, n_steps // 12), replace=False)
            series[outlier_idx] += rng.choice([-4.5, 4.5], size=outlier_idx.size)
            noisy.append(series)

    elif scenario_type == "regime_shift":
        trend = np.where(t < np.mean(t), 0.15 * t, 0.15 * t + 3.0)
        detrend_deg = 1
        coherent = [
            trend + np.sin(1.2 * t) + 0.06 * rng.standard_normal(n_steps)
            for _ in range(n_coherent)
        ]
        noisy = [
            trend + np.sin(1.2 * t + rng.uniform(0.0, 2.0 * np.pi)) + 1.05 * rng.standard_normal(n_steps)
            for _ in range(n_noisy)
        ]

    else:  # "quadratic_drift"
        trend = 0.012 * (t ** 2) - 0.08 * t
        detrend_deg = 2
        coherent = [
            trend + np.sin(t + 0.3) + 0.05 * rng.standard_normal(n_steps)
            for _ in range(n_coherent)
        ]
        noisy = [
            trend + np.sin(t + rng.uniform(0.0, 2.0 * np.pi)) + 0.90 * rng.standard_normal(n_steps)
            for _ in range(n_noisy)
        ]

    x = np.vstack(coherent + noisy)
    y = np.array([1] * n_coherent + [0] * n_noisy, dtype=int)
    return x, y, detrend_deg


def std_baseline_accuracy(x: np.ndarray, y_true: np.ndarray, detrend_deg: int) -> float:
    """Línea base simple basada en desviación estándar residual tras detrending."""
    idx = np.arange(x.shape[1], dtype=float)
    stds = []
    for row in x:
        coeffs = np.polyfit(idx, row, deg=detrend_deg)
        residual = row - np.polyval(coeffs, idx)
        stds.append(float(np.std(residual)))

    arr_std = np.asarray(stds)
    cutoff = float(np.median(arr_std))
    y_pred = (arr_std <= cutoff).astype(int)
    return float(np.mean(y_pred == y_true))


def run_weekly_synthetic_benchmark(base_seed: int = 2026) -> None:
    run_stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"=== Benchmark Sintético Semanal ({run_stamp}) ===")

    scenarios = [
        ("Tendencia lineal + outliers", "linear_outliers", base_seed + 1),
        ("Cambio de régimen (escalón)", "regime_shift", base_seed + 2),
        ("Tendencia cuadrática + ruido", "quadratic_drift", base_seed + 3),
    ]

    for label, kind, seed in scenarios:
        x, y_true, deg = make_scenario(kind, seed=seed)
        t0 = time.perf_counter()
        q_opt, k_opt = calibrate_optimal_parameters(x, labels=y_true, detrend_degree=deg)
        summary = filter_trajectories(
            x,
            q_threshold=q_opt,
            k_penalty=k_opt,
            detrend_degree=deg,
        )
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        y_pred = np.array([1 if i in summary.coherent_indices else 0 for i in range(len(y_true))])
        coh_acc = float(np.mean(y_pred == y_true))
        base_acc = std_baseline_accuracy(x, y_true, detrend_deg=deg)
        sample_c = compute_series_coherence(x[0], k_penalty=k_opt, detrend_degree=deg)

        print(
            f"[{label}] Q={q_opt:.4f}, k={k_opt:.4f}, deg={deg} | "
            f"Coherencia={coh_acc:.2%} vs Std={base_acc:.2%} | "
            f"{elapsed_ms:.2f} ms | C[0]={sample_c:.4f}"
        )


if __name__ == "__main__":
    run_weekly_synthetic_benchmark()
