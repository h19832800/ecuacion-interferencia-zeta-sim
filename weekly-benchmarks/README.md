# Weekly Synthetic Benchmark & Automation

Este directorio contiene los scripts y la configuración de automatización para evaluar la estabilidad, coherencia y latencia del filtro (`signal_coherence_filter`) mediante pruebas sintéticas periódicas.

## Estructura de la carpeta

* **`benchmark_synthetic_weekly.py`**: Ejecuta la batería de pruebas sintéticas sobre tres escenarios controlados y calcula coherencia frente a una métrica estándar (`Std`), tiempo de ejecución en milisegundos y el coeficiente inicial `C[0]`.
* **`ejecutar_domingo.bat`**: Script de automatización para Windows que genera marcas de tiempo confiables mediante PowerShell, ejecuta el benchmark y guarda la salida en un archivo de registro.
* **`weekly_benchmark_summary.py`**: Utilidad para consolidar y resumir los resultados históricos acumulados.
* **`weekly_logs/`**: Directorio donde se almacenan los reportes semanales en formato `.txt` (`synthetic_AAAA-MM-DD_HH-MM.txt`).

## Escenarios evaluados

Cada ejecución valida tres comportamientos críticos para aplicaciones en tiempo real (como trading cuantitativo, telemetría IoT o control de calidad de métricas):

1. **Tendencia lineal + outliers** (`deg=1`): Evalúa la resistencia del filtro frente a picos aislados y ruido impulsivo sin perder el seguimiento de la tendencia base.
2. **Cambio de régimen (escalón)** (`deg=1`): Mide la velocidad y precisión (`~41 ms`) con la que el algoritmo detecta transiciones abruptas de nivel frente a falsas alarmas.
3. **Tendencia cuadrática + ruido** (`deg=2`): Analiza el desempeño ante señales con aceleración o curvatura sujetas a ruido continuo.

## Requisitos y ejecución manual

Asegúrate de tener **Python 3.x** y **NumPy** instalados en tu entorno. Para ejecutar una prueba manual desde esta carpeta en Windows:

```bat
ejecutar_domingo.bat
```

## Automatización en Windows (Programador de tareas)

Para programar la ejecución semanal automática (por ejemplo, todos los domingos a las 6:00 PM):

1. Abre el **Programador de tareas** (`taskschd.msc`) y selecciona **Crear tarea...**.
2. En **Desencadenadores**, configura una frecuencia **Semanal** para el día **Domingo** a las `18:00:00`.
3. En **Acciones**, selecciona **Iniciar un programa** con los siguientes parámetros:
   * **Programa o script:** Ruta completa hacia `ejecutar_domingo.bat`.
   * **Iniciar en (opcional):** Ruta completa hacia la carpeta `weekly-benchmark-scripts`.
````[cite: 5]
