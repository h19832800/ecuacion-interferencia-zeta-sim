"""
Módulo de coherencia de fase e interferencia para matemática aplicada.
Evalúa ensambles de trayectorias o señales bajo perturbaciones acotadas,
calcula la coherencia C(t) y compara frente a una línea base clásica.

Autor: Héctor Bienvenido Reynoso Rodríguez
Copyright (c) 2026 Héctor Bienvenido Reynoso Rodríguez
Licencia: MIT License (ver ../LICENSE)
"""

from __future__ import annotations

from dataclasses import dataclass
import numpy as np


@dataclass
class CoherenceReport:
    coherence: float
    passed_threshold: bool
    threshold_q: float
    active_branches: int
    total_branches: int


def phase_coherence(
    branches: np.ndarray,
    q_threshold: float = 0.45,
    phase_penalty: float = 1.15,
) -> CoherenceReport:
    """
    Calcula la coherencia C(t) en [0, 1] para una matriz de trayectorias
    de forma (n_branches, n_steps).
    """
    arr = np.asarray(branches, dtype=float)
    if arr.ndim != 2 or arr.shape[0] == 0 or arr.shape[1] < 2:
        return CoherenceReport(
            coherence=0.0,
            passed_threshold=False,
            threshold_q=q_threshold,
            active_branches=0,
            total_branches=0 if arr.ndim != 2 else arr.shape[0],
        )

    deltas = np.diff(arr, axis=1)
    scale = float(np.std(deltas)) + 1e-12
    normalized_dev = (deltas - float(np.median(deltas))) / scale

    # Amplitud acotada en (0, 1] según cercanía a variación moderada
    branch_energy = np.mean(1.0 / (1.0 + (deltas / scale) ** 2), axis=1)
    branch_phase = np.mean(
        np.arctan2(np.mean(deltas, axis=1), scale)
        - phase_penalty * np.mean(normalized_dev, axis=1)
    )

    gate = (branch_energy >= q_threshold).astype(float)
    active_count = int(np.sum(gate > 0))

    if active_count == 0:
        return CoherenceReport(
            coherence=0.0,
            passed_threshold=False,
            threshold_q=q_threshold,
            active_branches=0,
            total_branches=arr.shape[0],
        )

    phasor = gate * branch_energy * np.exp(
        1j * (branch_phase + np.mean(normalized_dev, axis=1))
    )
    c_val = float(np.clip(np.abs(np.mean(phasor)), 0.0, 1.0))

    return CoherenceReport(
        coherence=c_val,
        passed_threshold=c_val >= q_threshold,
        threshold_q=q_threshold,
        active_branches=active_count,
        total_branches=arr.shape[0],
    )


def run_applied_math_demo(seed: int = 2026) -> None:
    """Compara un ensamble coherente frente a un ensamble disperso/ruidoso."""
    rng = np.random.default_rng(seed)
    t = np.linspace(0.0, 4.0 * np.pi, 30)

    # Ensamble con fase compartida y perturbación acotada
    coherent_ensemble = np.array([
        np.sin(t) + 0.05 * rng.standard_normal(t.size)
        for _ in range(16)
    ])

    # Ensamble con fases desfasadas y alto ruido
    dispersed_ensemble = np.array([
        np.sin(t + rng.uniform(0.0, 2.0 * np.pi)) + 0.80 * rng.standard_normal(t.size)
        for _ in range(16)
    ])

    rep_coh = phase_coherence(coherent_ensemble, q_threshold=0.45, phase_penalty=1.15)
    rep_disp = phase_coherence(dispersed_ensemble, q_threshold=0.45, phase_penalty=1.15)

    print("Ensamble coherente -> C(t):", round(rep_coh.coherence, 4),
          "| Activas:", f"{rep_coh.active_branches}/{rep_coh.total_branches}",
          "| Umbral OK:", rep_coh.passed_threshold)
    print("Ensamble disperso  -> C(t):", round(rep_disp.coherence, 4),
          "| Activas:", f"{rep_disp.active_branches}/{rep_disp.total_branches}",
          "| Umbral OK:", rep_disp.passed_threshold)


if __name__ == "__main__":
    run_applied_math_demo()
