# Arquitectura y Separación de Capas (`v1.0.2`)

Este documento establece los límites técnicos y la separación de responsabilidades dentro del repositorio `ecuacion-interferencia-zeta-sim`.

## 1. Principio de Separación de Responsabilidades

* **Capa de Simulación y Filtrado Espectral (`v1.0.2`):** El modelo de interferencia espectral ($\Psi_{\text{res}}(t)$) opera como un laboratorio numérico y filtro heurístico de coherencia sobre señales o series de datos en cómputo clásico. No genera cifrado, no sustituye primitivas criptográficas ni garantiza seguridad frente a adversarios clásicos o cuánticos.
* **Capa de Integridad y Criptografía:** La verificación de integridad, hashing, autenticación o firma digital de artefactos y reportes se delega exclusivamente a primitivas criptográficas estándar y auditables (y, cuando aplique, esquemas poscuánticos o híbridos revisados por la comunidad como ML-KEM / ML-DSA), nunca a ecuaciones heurísticas.

## 2. Buenas Prácticas de Seguridad en el Repositorio

1. **Primitivas consolidadas:** Emplear librerías y estándares revisados en lugar de esquemas criptográficos propios.
2. **Gestión de claves y secretos:** Nunca almacenar claves privadas, tokens o semillas secretas dentro del código fuente o en commits públicos; cargarlas siempre desde variables de entorno o gestores de secretos.
3. **Mantenimiento y auditoría:** Mantener las dependencias actualizadas y conservar los módulos de seguridad desacoplados del núcleo de simulación matemática para facilitar su revisión independiente.

## 3. Estructura Sugerida del Repositorio

```text
ecuacion-interferencia-zeta-sim/
├── README.md                              # Documentación principal y formulación v1.0.2
├── LICENSE                                # Licencia CC BY 4.0
├── ARCHITECTURE.md                        # Separación entre simulación y seguridad
├── simulador_resonancia_zeta.py           # Simulador numérico principal en Python
├── consola_resonancia_zeta.html           # Consola interactiva web en HTML5 Canvas
└── ejemplos/
    └── filtro_y_firma_separada.py         # Ejemplo práctico de Capa 1 + Capa 2
```