# Arquitectura y Separación de Capas (`v1.1.0-quantum-sim`)

Este documento define la organización técnica y los límites de alcance de la versión `v1.1.0-quantum-sim` del repositorio `ecuacion-interferencia-zeta-sim`, orientada exclusivamente a simulación cuántica-conceptual y coherencia de fase.

## 1. Principio de Separación de Responsabilidades

* **Capa de Simulación Espectral y Coherencia de Fase (`quantum_coherence_sim.py`):** Implementa la evaluación de ramas perturbadas, el acoplamiento de fase $\varphi_i = \theta_i + k\delta_i$ y la post-selección por umbral $Q_{\text{umbral}}$ mediante simulación Monte Carlo (`NumPy`) y un interferómetro básico de 1 cúbit (`Qiskit Aer`). No reclama ventaja cuántica física ni constituye una prueba formal de problemas abiertos.
* **Capa de Integridad y Criptografía:** Cualquier firma, hash o verificación de artefactos generados por las simulaciones se mantiene desacoplada del modelo ondulatorio, delegándose exclusivamente a primitivas criptográficas consolidadas (SHA-256, HMAC o esquemas PQC estandarizados como ML-KEM / ML-DSA) con gestión externa de claves.

## 2. Estructura del Repositorio (`v1.1.0-quantum-sim`)

```
ecuacion-interferencia-zeta-sim/
├── README.md                    # Documentación principal v1.1.0-quantum-sim
├── LICENSE                      # Licencia CC BY 4.0
├── ARCHITECTURE.md              # Separación de capas y límites técnicos
├── quantum_coherence_sim.py     # Simulador de interferencia de fase (NumPy + Qiskit)
├── simulador_resonancia_zeta.py # Núcleo espectral original v1.0.2
└── consola_resonancia_zeta.html # Consola interactiva en navegador
```

## 3. Pasos para Publicar la Nueva Versión en GitHub y Zenodo

1. **Actualizar archivos:** Reemplaza `README.md` y `ARCHITECTURE.md` en la raíz del repositorio y sube `quantum_coherence_sim.py`.
2. **Crear Release en GitHub:** Ve a **Releases > Draft a new release**, crea la etiqueta `v1.1.0-quantum-sim`, describe los cambios (enfoque cuántico-conceptual sin dominio financiero y soporte opcional para Qiskit) y publica.
3. **Sincronizar con Zenodo:** Si tienes vinculado GitHub con Zenodo, se generará automáticamente un nuevo DOI versionado para `v1.1.0-quantum-sim` manteniendo el DOI concepto original.