# Priorización de Carga y Streaming de Recursos (`lod-asset-streaming`)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

* **Autor:** Héctor Bienvenido Reynoso Rodríguez
* **Ubicación:** Santiago de los Caballeros, República Dominicana
* **Fecha:** 17 de diciembre de 2026

## 1. Resumen

Este módulo aplica la lógica de estabilidad y detección de cambios de régimen a la **priorización de carga y *streaming* de recursos (LOD / *asset streaming*)** en C++ / WebAssembly, utilizando como señal de entrada el ritmo de desplazamiento, la velocidad de avance o la densidad de carga del entorno o sistema.

* **Ritmo constante o ruido puntual:** Si el avance es estable o aparece un pico aislado, el filtro amortigua la lectura para evitar disparar cargas pesadas o cambiar niveles de detalle (LOD) de forma errática.
* **Cambio de régimen sostenido:** Cuando la velocidad o la demanda de datos cambia de manera sostenida durante varios ciclos consecutivos, `regimeWeight` sube para anticipar colas de carga (`PRELOAD_PRIORITY`) o ajustar el nivel de detalle (`STEP_DOWN_LOD`) antes de que se acumule el retraso.
* **Resultado práctico:** Reparte el trabajo de carga con mayor anticipación y menos saltos bruscos, sin asignaciones dinámicas por ciclo.

## 2. Estructura de la carpeta

* **`lod_asset_streaming.cpp`**: Implementación en C++ con exportaciones `extern "C"` (`lod_controller_create`, `lod_controller_update`, `lod_controller_get_regime`, `lod_controller_get_action`, `lod_controller_destroy`) lista para compilar a WebAssembly.
* **`lod_streaming_loop.js`**: Wrapper en JavaScript para conectar la métrica de avance/carga con colas de precarga y niveles de detalle (LOD).
* **`LICENSE`**: Licencia MIT.
* **`README.md`**: Documentación de arquitectura, parámetros y compilación.

## 3. Compilación a WebAssembly (Emscripten)

```bash
emcc lod_asset_streaming.cpp -O3 -s WASM=1 \
  -s EXPORTED_FUNCTIONS='["_lod_controller_create","_lod_controller_update","_lod_controller_get_regime","_lod_controller_get_action","_lod_controller_destroy"]' \
  -o lod_streaming.js
```

## 4. Parámetros (`StreamingControllerConfig`)

| Parámetro | Valor base | Función |
| :--- | :---: | :--- |
| `baseAlpha` | `0.14` | Suavizado base ante ritmo constante o ruido puntual. |
| `regimeAlpha` | `0.55` | Respuesta rápida ante un cambio sostenido de velocidad o carga. |
| `outlierThreshold` | `2.4` | Multiplicador de desviación para atenuar picos aislados. |
| `regimeThreshold` | `1.35` | Umbral relativo para detectar desplazamiento sostenido. |
| `regimeStreakRequired` | `3` | Ciclos consecutivos necesarios para confirmar cambio de régimen. |
| `highLoadThreshold` | `1.5` | Nivel suavizado para pasar a reducción temporal de LOD. |

## 5. Licencia

Copyright (c) 2026 Héctor Bienvenido Reynoso Rodríguez.

Distribuido bajo la **MIT License** (ver [`LICENSE`](LICENSE)).
