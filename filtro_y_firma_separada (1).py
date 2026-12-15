"""
Ejemplo de arquitectura separada para el repositorio:
  ecuacion-interferencia-zeta-sim (v1.0.2)
Autor: Héctor Bienvenido Reynoso Rodríguez

1. Capa de simulación y coherencia espectral (modelo heurístico v1.0.2).
2. Capa dedicada de integridad/firma (criptografía estándar/auditable, separada del modelo).
"""

from dataclasses import dataclass
import hashlib
import hmac
import json
import os
import numpy as np


# ==============================================================================
# CAPA 1: Laboratorio de simulación y filtrado espectral (NO es criptografía)
# ==============================================================================
@dataclass
class SpectralTelemetryResult:
    coherence: float
    anomaly_detected: bool
    threshold_q: float


def evaluar_coherencia_senal(
    valores: np.ndarray,
    deltas: np.ndarray | None = None,
    q_umbral: float = 0.50,
    k_penalizacion: float = 1.2,
) -> SpectralTelemetryResult:
    """
    Calcula una métrica heurística de coherencia C(t) inspirada en v1.0.2
    para detectar comportamientos anómalos o dispersos en una serie de datos.
    """
    serie = np.asarray(valores, dtype=float)
    if serie.size < 3:
        return SpectralTelemetryResult(coherence=0.0, anomaly_detected=True, threshold_q=q_umbral)

    diferencias = np.diff(serie)
    n = diferencias.size

    if deltas is None:
        mediana = np.median(diferencias)
        escala = np.std(diferencias) + 1e-12
        ramas_delta = (diferencias - mediana) / escala
    else:
        ramas_delta = np.asarray(deltas, dtype=float)[-n:]

    escala_amp = np.std(diferencias) + 1e-12
    amplitudes = 1.0 / (1.0 + (diferencias / escala_amp) ** 2)
    fases = np.arctan2(diferencias, escala_amp) - k_penalizacion * ramas_delta

    estado_complejo = np.mean(amplitudes * np.exp(1j * fases))
    coherence = float(np.clip(np.abs(estado_complejo), 0.0, 1.0))

    # Si la coherencia cae por debajo del umbral, se marca como anomalía/dispersión
    return SpectralTelemetryResult(
        coherence=coherence,
        anomaly_detected=coherence < q_umbral,
        threshold_q=q_umbral,
    )


# ==============================================================================
# CAPA 2: Módulo dedicado de integridad (primitivas estándar, fuera del modelo)
# ==============================================================================
def generar_hash_reporte(payload: dict) -> str:
    """Genera un digest SHA-256 canónico del resultado de simulación."""
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def firmar_hmac_sha256(payload: dict, secret_key: bytes) -> str:
    """
    Firma el reporte usando HMAC-SHA256 estándar con una clave externa.
    Nota: En producción poscuántica o híbrida, sustituye o complementa este paso
    con esquemas PQC/híbridos revisados (por ejemplo, ML-DSA / híbridos).
    """
    if not secret_key:
        raise ValueError("La clave secreta no puede estar vacía.")
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hmac.new(secret_key, canonical, hashlib.sha256).hexdigest()


if __name__ == "__main__":
    # 1. Simular telemetría o lecturas de prueba
    rng = np.random.default_rng(7)
    lecturas = np.cumsum(rng.normal(0.0, 1.0, size=25))

    # 2. Ejecutar análisis espectral (Capa 1)
    analisis = evaluar_coherencia_senal(lecturas, q_umbral=0.45, k_penalizacion=1.0)

    # 3. Empaquetar y proteger integridad del reporte (Capa 2)
    reporte = {
        "model_version": "1.0.2",
        "coherence": round(analisis.coherence, 6),
        "anomaly_detected": analisis.anomaly_detected,
        "threshold_q": analisis.threshold_q,
    }
    reporte["sha256"] = generar_hash_reporte(reporte)

    # Carga de clave desde variable de entorno (con respaldo solo para ejecución local de prueba)
    clave_env = os.environ.get("ZETA_SIM_HMAC_KEY", "clave-demo-local-no-usar-en-produccion").encode("utf-8")
    firma = firmar_hmac_sha256(reporte, clave_env)

    print("Reporte generado:", json.dumps(reporte, indent=2))
    print("Firma HMAC-SHA256:", firma)