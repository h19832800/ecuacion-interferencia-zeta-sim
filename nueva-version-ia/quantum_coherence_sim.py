"""
Prototipo v1.1.0-quantum-sim: Filtro de coherencia de fase e interferencia
para acelerar y priorizar candidatos en distintos modelos y objetivos de IA,
con perfiles para PC de gama baja, PC de gama alta y simulación cuántica.
Autor: Héctor Bienvenido Reynoso Rodríguez (sin enfoque financiero)
"""

from __future__ import annotations

import argparse
import time
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class ProfileConfig:
    name: str
    branches: int
    steps_per_branch: int
    q_threshold: float
    k_penalty: float
    early_prune_ratio: float


PROFILES: dict[str, ProfileConfig] = {
    # Prioriza bajo consumo y poda temprana en equipos limitados
    "low-end-pc": ProfileConfig(
        name="low-end-pc",
        branches=8,
        steps_per_branch=12,
        q_threshold=0.52,
        k_penalty=1.35,
        early_prune_ratio=0.50,
    ),
    # Aprovecha mayor paralelismo y exploración más amplia en PC potente
    "high-end-pc": ProfileConfig(
        name="high-end-pc",
        branches=64,
        steps_per_branch=32,
        q_threshold=0.45,
        k_penalty=1.10,
        early_prune_ratio=0.25,
    ),
    # Simula interferencia de fase y muestreo por shots en entorno cuántico-conceptual
    "quantum-sim": ProfileConfig(
        name="quantum-sim",
        branches=24,
        steps_per_branch=20,
        q_threshold=0.48,
        k_penalty=1.20,
        early_prune_ratio=0.35,
    ),
}

GOAL_WEIGHTS: dict[str, tuple[float, float]] = {
    "reasoning": (0.70, 0.30),  # Más peso a consistencia de trayectoria
    "coding": (0.60, 0.40),     # Balance entre coherencia y puntuación base
    "agent": (0.65, 0.35),      # Estabilidad de secuencia de acciones
    "vision": (0.55, 0.45),     # Coherencia de señal + calidad de candidato
    "general": (0.60, 0.40),    # Configuración por defecto para cualquier tarea
}


def compute_phase_coherence(trace: np.ndarray, k_penalty: float, quantum_mode: bool = False) -> float:
    """Calcula coherencia heurística en [0, 1] a partir de una serie de pasos/señales."""
    arr = np.asarray(trace, dtype=float)
    if arr.size < 3:
        return 0.0

    diffs = np.diff(arr)
    scale = float(np.std(diffs)) + 1e-9
    deltas = (diffs - float(np.median(diffs))) / scale

    amplitudes = 1.0 / (1.0 + (diffs / scale) ** 2)
    phases = np.arctan2(diffs, scale) - k_penalty * deltas

    if quantum_mode:
        # Simulación conceptual de interferencia de fase (análogo a H -> Rz -> H)
        interference = 0.5 * (1.0 + np.cos(phases))
        state = np.mean(amplitudes * interference * np.exp(1j * phases))
    else:
        state = np.mean(amplitudes * np.exp(1j * phases))

    return float(np.clip(np.abs(state), 0.0, 1.0))


def accelerate_candidate_selection(
    candidates: list[np.ndarray],
    profile: ProfileConfig,
    goal: str = "general",
) -> dict[str, object]:
    """Filtra y ordena candidatos de IA para reducir cómputo innecesario."""
    t0 = time.perf_counter()
    w_coh, w_mean = GOAL_WEIGHTS.get(goal, GOAL_WEIGHTS["general"])
    quantum_mode = profile.name == "quantum-sim"

    # Poda temprana para ahorrar tiempo y memoria antes del cálculo completo
    keep_count = max(1, int(len(candidates) * (1.0 - profile.early_prune_ratio)))
    pre_ranked = sorted(
        enumerate(candidates),
        key=lambda item: float(np.mean(item[1][-min(len(item[1]), 6) :])),
        reverse=True,
    )[:keep_count]

    scored: list[tuple[float, int, float, bool]] = []
    for idx, trace in pre_ranked:
        coh = compute_phase_coherence(trace, k_penalty=profile.k_penalty, quantum_mode=quantum_mode)
        mean_score = float(np.mean(trace))
        passed = coh >= profile.q_threshold
        gate = 1.0 if passed else 0.4
        total_score = gate * (w_coh * coh + w_mean * mean_score)
        scored.append((total_score, idx, coh, passed))

    scored.sort(key=lambda x: x[0], reverse=True)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    return {
        "profile": profile.name,
        "goal": goal,
        "evaluated_candidates": len(scored),
        "pruned_candidates": len(candidates) - len(scored),
        "elapsed_ms": round(elapsed_ms, 3),
        "ranking": [
            {
                "candidate_index": idx,
                "score": round(score, 4),
                "coherence": round(coh, 4),
                "above_threshold": passed,
            }
            for score, idx, coh, passed in scored
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulador v1.1.0-quantum-sim para aceleración de IA")
    parser.add_argument("--profile", choices=list(PROFILES.keys()), default="low-end-pc")
    parser.add_argument(
        "--goal",
        choices=list(GOAL_WEIGHTS.keys()),
        default="general",
        help="Objetivo del modelo de IA (reasoning, coding, agent, vision, general)",
    )
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    profile = PROFILES[args.profile]
    rng = np.random.default_rng(args.seed)

    # Genera candidatos simulados de distintos niveles de estabilidad
    candidates = [
        0.75 + rng.normal(0.0, 0.05, size=profile.steps_per_branch)
        for _ in range(max(4, profile.branches // 3))
    ]
    candidates.extend(
        rng.normal(0.45, 0.45, size=profile.steps_per_branch)
        for _ in range(max(4, (profile.branches * 2) // 3))
    )

    result = accelerate_candidate_selection(candidates, profile=profile, goal=args.goal)
    print(f"Perfil: {result['profile']} | Objetivo IA: {result['goal']} | Tiempo: {result['elapsed_ms']} ms")
    print(
        f"Candidatos evaluados: {result['evaluated_candidates']} | "
        f"Podados temprano: {result['pruned_candidates']}"
    )
    for item in result["ranking"][:5]:
        print(
            f"  - Candidato #{item['candidate_index']}: score={item['score']}, "
            f"coherencia={item['coherence']}, umbral_ok={item['above_threshold']}"
        )


if __name__ == "__main__":
    main()
