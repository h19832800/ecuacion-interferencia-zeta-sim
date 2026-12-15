"""
Modelo Heurístico de Interferencia Espectral y Coherencia de Fase
Prototipo Cuántico-Conceptual (v1.1.0-quantum-sim) - Sin dominio financiero

Autor: Héctor Bienvenido Reynoso Rodríguez
Ubicación: Santiago de los Caballeros, República Dominicana
Licencia: MIT / CC BY 4.0 (ver repositorio)

Descripción:
  Simula ramas perturbadas en fase, evalúa interferencia constructiva/destructiva
  bajo ruido de medición (decoherencia simulada por shots) y aplica post-selección
  mediante umbral de coherencia Q_umbral. Incluye circuito de prueba en Qiskit si está
  disponible, con respaldo numérico exacto en NumPy.
"""

from dataclasses import dataclass
import numpy as np

try:
    from qiskit import QuantumCircuit
    from qiskit_aer import AerSimulator
    QISKIT_AVAILABLE = True
except ImportError:
    QISKIT_AVAILABLE = False


@dataclass
class QuantumCoherenceRun:
    backend: str
    coherence: float          # Magnitud resultante |Psi| en [0, 1]
    mean_phase: float         # Fase promedio estimada en radianes
    passed_threshold: bool    # Si supera Q_umbral
    kept_shots: int           # Muestras retenidas tras post-selección
    total_shots: int          # Total de disparos simulados


def simular_interferencia_numpy(
    fases_base: np.ndarray,
    perturbaciones_delta: np.ndarray,
    k_acoplamiento: float = 1.2,
    q_umbral: float = 0.55,
    shots: int = 2048,
    ruido_fase_sigma: float = 0.12,
    seed: int = 42,
) -> QuantumCoherenceRun:
    """
    Simulación Monte Carlo de interferencia de fase con ruido de entorno (decoherencia)
    y filtrado por umbral Q_umbral en cómputo clásico.
    """
    rng = np.random.default_rng(seed)
    fases = np.asarray(fases_base, dtype=float)
    deltas = np.asarray(perturbaciones_delta, dtype=float)

    n = min(fases.size, deltas.size)
    if n == 0 or shots <= 0:
        return QuantumCoherenceRun("numpy-classical", 0.0, 0.0, False, 0, shots)

    fases = fases[:n]
    deltas = deltas[:n]

    # Núcleo de amplitud acotada (evita singularidades y pondera baja perturbación)
    amplitudes = 1.0 / (1.0 + deltas ** 2)
    amplitudes /= np.sum(amplitudes)

    # Ruido gaussiano de fase por shot (análoga a fluctuaciones de entorno/medición)
    ruido = rng.normal(0.0, ruido_fase_sigma, size=(shots, n))
    angulos = (fases[None, :] + k_acoplamiento * deltas[None, :]) + ruido

    vectores = amplitudes[None, :] * np.exp(1j * angulos)
    estados_shot = np.sum(vectores, axis=1)
    coherencias_shot = np.abs(estados_shot)

    # Compuerta de post-selección Theta(C(t) - Q_umbral)
    mascara = coherencias_shot >= q_umbral
    kept_shots = int(np.sum(mascara))

    if kept_shots == 0:
        return QuantumCoherenceRun(
            backend="numpy-classical",
            coherence=float(np.mean(coherencias_shot)),
            mean_phase=float(np.angle(np.mean(estados_shot))),
            passed_threshold=False,
            kept_shots=0,
            total_shots=shots,
        )

    estados_filtrados = estados_shot[mascara]
    return QuantumCoherenceRun(
        backend="numpy-classical",
        coherence=float(np.mean(np.abs(estados_filtrados))),
        mean_phase=float(np.angle(np.mean(estados_filtrados))),
        passed_threshold=True,
        kept_shots=kept_shots,
        total_shots=shots,
    )


def simular_interferometro_qiskit(
    fase_promedio: float,
    delta_promedio: float,
    k_acoplamiento: float = 1.2,
    q_umbral: float = 0.55,
    shots: int = 2048,
    seed: int = 42,
) -> QuantumCoherenceRun:
    """
    Construye un interferómetro de 1 cúbit tipo Hadamard-Fase-Hadamard en Qiskit
    para codificar la fase perturbada phi = fase_promedio + k * delta_promedio
    y estimar la visibilidad/coherencia a partir de los conteos de medición.
    Si Qiskit no está instalado, recurre automáticamente a NumPy.
    """
    phi = float(fase_promedio + k_acoplamiento * delta_promedio)

    if not QISKIT_AVAILABLE:
        return simular_interferencia_numpy(
            fases_base=np.array([fase_promedio]),
            perturbaciones_delta=np.array([delta_promedio]),
            k_acoplamiento=k_acoplamiento,
            q_umbral=q_umbral,
            shots=shots,
            ruido_fase_sigma=0.05,
            seed=seed,
        )

    qc = QuantumCircuit(1, 1)
    qc.h(0)
    qc.rz(phi, 0)
    qc.h(0)
    qc.measure(0, 0)

    simulator = AerSimulator(seed_simulator=seed)
    job = simulator.run(qc, shots=shots)
    counts = job.result().get_counts()

    p0 = counts.get("0", 0) / shots
    p1 = counts.get("1", 0) / shots
    # Visibilidad interferométrica |P(0) - P(1)| = |cos(phi)| en [0, 1]
    coherencia = float(abs(p0 - p1))
    kept = counts.get("0", 0) if coherencia >= q_umbral else 0

    return QuantumCoherenceRun(
        backend="qiskit-aer-simulator",
        coherence=coherencia,
        mean_phase=phi,
        passed_threshold=coherencia >= q_umbral,
        kept_shots=kept,
        total_shots=shots,
    )


if __name__ == "__main__":
    fases_ejemplo = np.linspace(0.15, 0.35, num=8)
    deltas_ejemplo = np.linspace(-0.06, 0.06, num=8)

    res_np = simular_interferencia_numpy(
        fases_base=fases_ejemplo,
        perturbaciones_delta=deltas_ejemplo,
        k_acoplamiento=1.2,
        q_umbral=0.55,
        shots=2048,
        seed=42,
    )
    print("Resultado Simulación NumPy:", res_np)

    res_qk = simular_interferometro_qiskit(
        fase_promedio=float(np.mean(fases_ejemplo)),
        delta_promedio=float(np.mean(deltas_ejemplo)),
        k_acoplamiento=1.2,
        q_umbral=0.55,
        shots=2048,
        seed=42,
    )
    print("Resultado Interferómetro Qiskit/Fallback:", res_qk)