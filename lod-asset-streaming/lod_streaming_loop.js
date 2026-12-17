/**
 * Integración de Priorización de Carga y Streaming de Recursos (LOD / Asset Streaming)
 * Licencia: MIT License (Código fuente)
 * Autor: Héctor Bienvenido Reynoso Rodríguez
 */

const StreamingAction = Object.freeze({
  STEADY: 0,
  PRELOAD_PRIORITY: 1,
  STEP_DOWN_LOD: 2,
});

let lodController = null;

function initLodStreaming(initialLoadMetric = 0.0) {
  lodController = Module._lod_controller_create(initialLoadMetric);
}

/**
 * Alimenta el controlador con el ritmo de desplazamiento, velocidad de avance
 * o densidad de carga del entorno/sistema.
 */
function updateLodStreaming(rawMetric) {
  if (!lodController) {
    initLodStreaming(rawMetric);
  }

  const smoothedLoad = Module._lod_controller_update(lodController, rawMetric);
  const regimeWeight = Module._lod_controller_get_regime(lodController);
  const action = Module._lod_controller_get_action(lodController);

  return {
    smoothedLoad,
    regimeWeight,
    action,
    isPreloadPriority: action === StreamingAction.PRELOAD_PRIORITY,
    shouldStepDownLod: action === StreamingAction.STEP_DOWN_LOD,
  };
}

function destroyLodStreaming() {
  if (lodController) {
    Module._lod_controller_destroy(lodController);
    lodController = null;
  }
}

Module.onRuntimeInitialized = () => {
  initLodStreaming(0.0);
};
