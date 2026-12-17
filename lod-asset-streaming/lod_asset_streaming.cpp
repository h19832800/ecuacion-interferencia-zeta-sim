/*
 * Priorización de Carga y Streaming de Recursos (LOD / Asset Streaming)
 * Licencia: MIT License (Código fuente)
 * Autor: Héctor Bienvenido Reynoso Rodríguez
 */

#include <algorithm>
#include <cmath>

struct StreamingControllerConfig {
    float baseAlpha = 0.14f;        // Suavizado base ante ritmo constante o ruido puntual
    float regimeAlpha = 0.55f;      // Respuesta rápida ante un cambio sostenido de velocidad/demanda
    float outlierThreshold = 2.4f;  // Desviación para ignorar picos aislados
    float regimeThreshold = 1.35f;  // Umbral relativo de cambio sostenido
    int regimeStreakRequired = 3;   // Ciclos consecutivos necesarios para confirmar el cambio
    float maxSignalValue = 5000.0f; // Límite de seguridad para lecturas extremas
    float highLoadThreshold = 1.5f; // Nivel suavizado a partir del cual se anticipa carga / baja LOD
};

enum class StreamingAction : int {
    Steady = 0,          // Mantener cola y LOD actuales
    PreloadPriority = 1, // Anticipar precarga de recursos
    StepDownLOD = 2      // Reducir temporalmente nivel de detalle para evitar acumulación
};

class LodStreamingController {
public:
    explicit LodStreamingController(const StreamingControllerConfig& cfg = StreamingControllerConfig{})
        : cfg_(cfg) {}

    void reset(float initialMetric = 0.0f) {
        smoothedMetric_ = std::clamp(initialMetric, 0.0f, cfg_.maxSignalValue);
        prevRawMetric_ = smoothedMetric_;
        devAbs_ = 1.0f;
        regimeStreak_ = 0;
        regimeWeight_ = 0.0f;
        lastAction_ = StreamingAction::Steady;
        initialized_ = true;
    }

    // Actualiza con la señal de entrada (velocidad de avance, tasa de desplazamiento o densidad de carga)
    float update(float rawMetric) {
        float clamped = std::clamp(rawMetric, 0.0f, cfg_.maxSignalValue);
        if (!initialized_) {
            reset(clamped);
            return smoothedMetric_;
        }

        float stepChange = std::fabs(clamped - prevRawMetric_);
        prevRawMetric_ = clamped;

        float diff = clamped - smoothedMetric_;
        float absDiff = std::fabs(diff);
        float safeDev = std::max(devAbs_, 0.05f);

        bool isOutlier = (absDiff > cfg_.outlierThreshold * safeDev) && (stepChange > safeDev * 1.5f);
        bool isSustainedShift = (absDiff > safeDev * cfg_.regimeThreshold);

        if (isSustainedShift && !isOutlier) {
            regimeStreak_++;
        } else {
            regimeStreak_ = std::max(0, regimeStreak_ - 1);
        }

        bool regimeConfirmed = (regimeStreak_ >= cfg_.regimeStreakRequired);
        float targetRegime = regimeConfirmed ? 1.0f : 0.0f;
        regimeWeight_ += 0.25f * (targetRegime - regimeWeight_);

        float alpha = cfg_.baseAlpha + (cfg_.regimeAlpha - cfg_.baseAlpha) * regimeWeight_;
        if (isOutlier) {
            alpha *= 0.2f; // Ignorar picos aislados sin disparar cargas pesadas
        }

        smoothedMetric_ += alpha * diff;

        float devSample = isOutlier ? safeDev : absDiff;
        devAbs_ += 0.1f * (devSample - devAbs_);

        // Decisión operativa de streaming / LOD
        if (regimeWeight_ >= 0.6f && smoothedMetric_ >= cfg_.highLoadThreshold) {
            lastAction_ = StreamingAction::StepDownLOD;
        } else if (regimeWeight_ >= 0.35f && diff > 0.0f) {
            lastAction_ = StreamingAction::PreloadPriority;
        } else {
            lastAction_ = StreamingAction::Steady;
        }

        return smoothedMetric_;
    }

    float smoothedMetric() const { return smoothedMetric_; }
    float regimeWeight() const { return regimeWeight_; }
    int action() const { return static_cast<int>(lastAction_); }

private:
    StreamingControllerConfig cfg_;
    float smoothedMetric_ = 0.0f;
    float prevRawMetric_ = 0.0f;
    float devAbs_ = 1.0f;
    int regimeStreak_ = 0;
    float regimeWeight_ = 0.0f;
    StreamingAction lastAction_ = StreamingAction::Steady;
    bool initialized_ = false;
};

extern "C" {

LodStreamingController* lod_controller_create(float initial_metric) {
    auto* c = new LodStreamingController();
    c->reset(initial_metric);
    return c;
}

float lod_controller_update(LodStreamingController* c, float raw_metric) {
    if (!c) return raw_metric;
    return c->update(raw_metric);
}

float lod_controller_get_regime(LodStreamingController* c) {
    if (!c) return 0.0f;
    return c->regimeWeight();
}

int lod_controller_get_action(LodStreamingController* c) {
    if (!c) return 0;
    return c->action();
}

void lod_controller_destroy(LodStreamingController* c) {
    delete c;
}

} // extern "C"
