# Arquitectura y Perfiles de Operación (`v1.1.0-quantum-sim`)

Este documento define cómo se organiza `quantum-sim/` para acelerar y estabilizar distintos tipos de modelos de inteligencia artificial según el objetivo y el hardware disponible, sin componentes financieros.

## 1. Separación de Capas

* **Capa de coherencia y filtrado (`quantum_coherence_sim.py`):** Evalúa trayectorias o puntuaciones de candidatos, calcula una coherencia heurística acotada y aplica un filtro por umbral para podar o priorizar rutas.
* **Capa de modelo y objetivo de IA:** El modelo base (LLM, modelo de código, visión, agente o clasificador) genera candidatos o señales de paso; la capa de coherencia decide cuáles priorizar o descartar según el objetivo.
* **Capa de seguridad e integridad:** La firma, validación criptográfica o control de accesos permanece fuera del núcleo heurístico mediante estándares auditables.

## 2. Mapeo por Objetivo de IA

| Objetivo de IA | Señal o trayectoria evaluada | Efecto del filtro de coherencia |
| :--- | :--- | :--- |
| **Razonamiento / Matemática** | Puntuaciones paso a paso o ramas de pensamiento | Descarta cadenas inconsistentes antes de profundizar |
| **Generación de código** | Estabilidad de tokens/bloques o pruebas preliminares | Prioriza candidatos coherentes y reduce reintentos |
| **Agentes y herramientas** | Secuencia de acciones o confianza por etapa | Evita gastar pasos en rutas divergentes |
| **Visión / Multimodal / RAG** | Consistencia entre fragmentos, capas o hipótesis | Filtra ruido y acelera la convergencia al resultado |

## 3. Perfiles de Hardware y Cómputo

### Perfil 1: IA de gama alta en PC de gama baja (`low-end-pc`)
* **Objetivo:** Evitar cuellos de botella de memoria y latencia en equipos con poca RAM/VRAM o gráficos integrados.
* **Ajuste:** Menos ramas evaluadas, poda temprana agresiva de candidatos de baja coherencia y lotes compactos antes de ejecutar pasos costosos.

### Perfil 2: IA de gama alta en PC de gama alta (`high-end-pc`)
* **Objetivo:** Maximizar velocidad efectiva de selección y exploración en estaciones con CPU multi-núcleo o GPU potente.
* **Ajuste:** Mayor número de candidatos en paralelo, umbral equilibrado y evaluación rápida para acelerar el ranking.

### Perfil 3: IA de gama alta en computación cuántica (`quantum-sim`)
* **Objetivo:** Experimentar con codificación de fase e interferencia en simuladores cuánticos o circuitos conceptuales.
* **Ajuste:** Traduce la fase relativa a rotaciones de fase e interferencia por *shots* en simulador, manteniendo el control clásico alrededor del circuito.
