# Coherencia de Fase y Aceleración Heurística para IA (`v1.1.0-quantum-sim`)

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](../LICENCIA)

* **Autor:** Héctor Bienvenido Reynoso Rodríguez
* **Ubicación:** Santiago de los Caballeros, República Dominicana
* **Fecha:** 15 de diciembre de 2026
* **Versión:** 1.1.0-quantum-sim

## 1. Resumen

Esta versión (`v1.1.0-quantum-sim`) adapta el marco de trayectorias perturbadas, acoplamiento de fase y filtrado por umbral ($\Theta$) hacia la **rapidez, eficiencia y estabilidad de modelos de inteligencia artificial** en múltiples objetivos (razonamiento, generación de código, agentes, clasificación, visión o síntesis), sin enfoque financiero ni de trading.

## 2. Adaptación a Cualquier Tipo de Modelo y Objetivo de IA

El filtro de coherencia evalúa una serie de puntuaciones, pasos o trayectorias candidatas y aplica un umbral escalar $Q_{\text{umbral}} \in (0, 1)$ para priorizar rutas consistentes y reducir cómputo desperdiciado en candidatos ruidosos o erráticos:

* **Razonamiento y resolución de problemas:** Filtra pasos intermedios incoherentes antes de ampliar la búsqueda.
* **Código y automatización:** Ordena candidatos o rutas de ejecución según estabilidad de señal/pasos para disminuir reintentos.
* **Agentes, visión y recuperación:** Acota el espacio de candidatos descartando ramas de baja coherencia frente al objetivo.

## 3. Tres Perfiles de Despliegue

1. **IA de gama alta en PC de gama baja:** Usa lotes pequeños, poda temprana de rutas de baja coherencia y umbrales estrictos para ahorrar RAM/VRAM y evitar saturación en hardware modesto.
2. **IA de gama alta en PC de gama alta:** Aprovecha paralelismo multi-hilo/GPU y mayor número de ramas evaluadas en paralelo para acelerar la selección y verificación de candidatos.
3. **IA de gama alta en computación cuántica:** Representa la superposición, fase e interferencia en circuitos cuánticos conceptuales/simulados (como `H -> Rz(phi) -> H` o muestreo por *shots*) junto con orquestación clásica.

## 4. Alcance y Limitaciones

* Prototipo heurístico y educativo en simulación numérica clásica y circuitos cuánticos conceptuales/simulados.
* No constituye demostración matemática formal de la Hipótesis de Riemann, no resuelve problemas abiertos de complejidad ni garantiza supremacía cuántica física sobre hardware real.
* No sustituye primitivas criptográficas estándar o poscuánticas (como ML-KEM o ML-DSA).

## 5. Ejecución Rápida

```bash
pip install numpy
# Opcional para circuito cuántico en simulador:
# pip install qiskit qiskit-aer

python quantum_coherence_sim.py --profile low-end-pc --goal reasoning
python quantum_coherence_sim.py --profile high-end-pc --goal coding
python quantum_coherence_sim.py --profile quantum-sim --goal agent
```

## 6. Cómo Citar este Trabajo

> Reynoso Rodríguez, H. B. (2026). *Coherencia de Fase y Aceleración Heurística para IA (Prototipo v1.1.0-quantum-sim)*. Santiago de los Caballeros, República Dominicana.

## 7. Licencia

Copyright (c) 2026 Héctor Bienvenido Reynoso Rodríguez. Distribuido bajo licencia **Creative Commons Attribution 4.0 International (CC BY 4.0)** (ver [`../LICENCIA`](../LICENCIA)).
