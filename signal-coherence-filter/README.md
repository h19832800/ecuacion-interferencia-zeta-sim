# Filtro de Coherencia de Fase para Series Temporales (`v1.3.0-signal-filter`)

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](../LICENSE)

* **Autor:** Héctor Bienvenido Reynoso Rodríguez
* **Ubicación:** Santiago de los Caballeros, República Dominicana
* **Fecha:** 15 de diciembre de 2026
* **Versión:** 1.3.0-signal-filter

## 1. Resumen

Este módulo extiende el marco de coherencia de fase e interferencia hacia el **procesamiento práctico de señales y series temporales reales**, resolviendo tres necesidades operativas en un único flujo reproducible:

1. **Lectura de series reales o CSV:** Carga archivos `.csv` (columnas o filas de series temporales) con limpieza básica de valores faltantes y soporte directo para matrices `NumPy`.
2. **Detección y remoción de tendencia (`detrending`):** Elimina tendencias lineales o polinómicas locales antes de medir la fase, evitando que una deriva sostenida distorsione la coherencia espectral.
3. **Calibración automática de umbral óptimo ($Q_{\text{umbral}}$ y $k_{\text{penalización}}$):** Busca los parámetros que maximizan el índice F1 / precisión de separación entre trayectorias coherentes y trayectorias ruidosas o inconsistentes.

## 2. Formulación del Filtro con Remoción de Tendencia

Dada una serie discreta $x[n]$, primero se extrae el residuo sin tendencia $r[n] = x[n] - \hat{T}_d[n]$ (donde $\hat{T}_d[n]$ es el ajuste polinómico de grado $d$). A partir de las diferencias $\Delta r[n] = r[n+1] - r[n]$ y la escala $\sigma_{\Delta} = \operatorname{std}(\Delta r) + \varepsilon$:

$$
A_n = \frac{1}{1 + (\Delta r[n] / \sigma_{\Delta})^2}, \qquad \varphi_n = \operatorname{atan2}(\Delta r[n], \sigma_{\Delta}) - k \cdot \frac{\Delta r[n] - \operatorname{med}(\Delta r)}{\sigma_{\Delta}}
$$

La coherencia de fase de la serie se evalúa mediante:

$$
C = \left| \frac{1}{M} \sum_{n=1}^{M} A_n e^{i\varphi_n} \right| \in [0, 1]
$$

Si $C \ge Q_{\text{umbral}}$, la trayectoria se clasifica como **coherente**; si $C < Q_{\text{umbral}}$, se filtra como **ruidosa o inconsistente**.

## 3. Ejecución Rápida

```bash
pip install numpy
python signal_coherence_filter.py --demo
