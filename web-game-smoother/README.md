# Web Game Frame-Time Smoother (C++ / WebAssembly)

Versión adaptada del filtro de coherencia de señal y detección de cambios de régimen para estabilizar *frametimes* y escalado dinámico de resolución (DRS) en videojuegos web.

## Archivos incluidos
* **`frame_time_smoother.cpp`**: Implementación ligera en C++ sin asignaciones dinámicas por fotograma, con exportaciones `extern "C"` listas para compilar a WebAssembly (Wasm).
* **`web_game_loop.js`**: Ejemplo de integración con `requestAnimationFrame` y manejo de `visibilitychange` para evitar saltos al cambiar de pestaña en el navegador.

## Compilación a WebAssembly (Emscripten)
```bash
emcc frame_time_smoother.cpp -O3 -s WASM=1 \
  -s EXPORTED_FUNCTIONS='["_smoother_create","_smoother_update","_smoother_get_regime_weight","_smoother_destroy"]' \
  -o smoother.js
