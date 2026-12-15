"""
Benchmark experimental de reranking por coherencia espectral C(t)
Basado en el marco heurístico de ecuacion-interferencia-zeta-sim (v1.0.2)
Autor: Héctor Bienvenido Reynoso Rodríguez
"""

import time
from dataclasses import dataclass
import numpy as np


@dataclass
class Candidate:
    candidate_id: str
    trace: np.ndarray            # Serie interna o puntuaciones por paso del candidato
    ground_truth_quality: float  # Métrica de calidad conocida en el benchmark de prueba


def coherence_score(trace: np.ndarray, k_penalty: float = 1.2) -> float:
    """Calcula una coherencia heurística C(t) en [0, 1] a partir de la traza."""
    arr = np.asarray(trace, dtype=float)
    if arr.size < 3:
        return 0.0

    diffs = np.diff(arr)
    mediana = np.median(diffs)
    escala = np.std(diffs) + 1e-12
    deltas = (diffs - mediana) / escala

    amplitudes = 1.0 / (1.0 + (diffs / escala) ** 2)
    fases = np.arctan2(diffs, escala) - k_penalty * deltas
    estado = np.mean(amplitudes * np.exp(1j * fases))
    return float(np.clip(np.abs(estado), 0.0, 1.0))


def rerank_by_coherence(candidates: list[Candidate], q_threshold: float = 0.45):
    """Ordena candidatos priorizando coherencia C(t) y combinando con media."""
    scored = []
    evaluations = 0
    for c in candidates:
        evaluations += 1
        c_val = coherence_score(c.trace)
        mean_val = float(np.mean(c.trace))
        # Bono si supera el umbral de coherencia; penalización suave si queda por debajo
        gate_factor = 1.0 if c_val >= q_threshold else 0.5
        combined_score = gate_factor * (0.6 * c_val + 0.4 * mean_val)
        scored.append((combined_score, c_val, c))

    scored.sort(key=lambda item: item[0], reverse=True)
    return scored, evaluations


def select_by_simple_baseline(candidates: list[Candidate]):
    """Criterio simple: maximizar promedio y restar desviación estándar."""
    best = None
    best_val = -np.inf
    evaluations = 0
    for c in candidates:
        evaluations += 1
        val = float(np.mean(c.trace) - np.std(c.trace))
        if val > best_val:
            best_val = val
            best = c
    return best, evaluations


def run_benchmark(trials: int = 200, seed: int = 123):
    rng = np.random.default_rng(seed)

    coh_qualities, base_qualities = [], []
    coh_times, base_times = [], []
    coh_evals, base_evals = [], []

    for _ in range(trials):
        # Generamos 5 candidatos: uno estable/bueno y otros más ruidosos o erráticos
        candidates = [
            Candidate("cand_estable", 0.7 + rng.normal(0.0, 0.05, size=20), 0.90),
            Candidate("cand_ruidoso", 0.75 + rng.normal(0.0, 0.45, size=20), 0.55),
            Candidate("cand_caotico", rng.normal(0.2, 0.60, size=20), 0.30),
            Candidate("cand_moderado", 0.65 + rng.normal(0.0, 0.15, size=20), 0.78),
            Candidate("cand_bajo", 0.30 + rng.normal(0.0, 0.08, size=20), 0.50),
        ]

        t0 = time.perf_counter()
        ranked, ev_c = rerank_by_coherence(candidates, q_threshold=0.45)
        coh_times.append((time.perf_counter() - t0) * 1000)
        coh_evals.append(ev_c)
        coh_qualities.append(ranked[0][2].ground_truth_quality)

        t1 = time.perf_counter()
        chosen_base, ev_b = select_by_simple_baseline(candidates)
        base_times.append((time.perf_counter() - t1) * 1000)
        base_evals.append(ev_b)
        base_qualities.append(chosen_base.ground_truth_quality)

    print(f"Seed: {seed} | Trials: {trials}")
    print(f"Coherencia C(t) -> Calidad prom: {np.mean(coh_qualities):.4f} | "
          f"Tiempo prom: {np.mean(coh_times):.3f} ms | Eval/prueba: {np.mean(coh_evals):.1f}")
    print(f"Baseline simple -> Calidad prom: {np.mean(base_qualities):.4f} | "
          f"Tiempo prom: {np.mean(base_times):.3f} ms | Eval/prueba: {np.mean(base_evals):.1f}")


if __name__ == "__main__":
    run_benchmark()
