"""
entrenar_modelo_ml.py — Entrenamiento del Filtro de IA NextWave
================================================================
Carga dataset_okx_ml_MAX.csv, entrena un RandomForestClassifier
optimizado para alta Precisión en clase 1, y guarda el modelo.

Uso:
    python entrenar_modelo_ml.py
"""

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    precision_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split

# =============================================================================
# CONFIGURACIÓN
# =============================================================================
DATASET_FILE  = "dataset_okx_ml_MAX.csv"
MODEL_FILE    = "modelo_nextwave.pkl"

FEATURES = [
    "signal_type",    # 1 = LONG, -1 = SHORT
    "rsi_14",
    "atr_14",
    "vol_relativo",
    "returns_1",
    "returns_3",
    "spread_hl_pct",
]
TARGET = "target"

# Hiperparámetros RFC — conservadores para evitar sobreajuste
RFC_PARAMS = dict(
    n_estimators      = 300,
    max_depth         = 6,       # moderado: evita memorizar el ruido
    min_samples_leaf  = 20,      # requiere al menos 20 muestras por hoja
    min_samples_split = 40,
    max_features      = "sqrt",  # selección aleatoria de features por split
    class_weight      = "balanced",  # compensa desbalance 0/1
    random_state      = 42,
    n_jobs            = -1,
)

TRAIN_SIZE = 0.80   # 80% entrenamiento, 20% prueba (orden temporal)


# =============================================================================
# PASO 1 — CARGA Y PREPROCESAMIENTO
# =============================================================================
def load_and_preprocess(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    print(f"  Dataset cargado: {len(df):,} filas | {df.shape[1]} columnas")
    print(f"  Rango temporal : {df['datetime'].iloc[0]} → {df['datetime'].iloc[-1]}")

    # Codificar signal_type → numérico
    df["signal_type"] = df["signal_type"].map({"LONG": 1, "SHORT": -1})

    # Verificar NaN en features
    nan_count = df[FEATURES + [TARGET]].isna().sum().sum()
    if nan_count > 0:
        print(f"  ⚠  NaN detectados: {nan_count} — eliminando filas...")
        df = df.dropna(subset=FEATURES + [TARGET])
        print(f"  Dataset limpio : {len(df):,} filas")

    # Balance de clases
    vc = df[TARGET].value_counts()
    print(f"\n  Balance de clases:")
    print(f"    Target=1 (Éxito) : {vc.get(1, 0):>5,}  ({vc.get(1,0)/len(df)*100:.1f}%)")
    print(f"    Target=0 (Fracaso): {vc.get(0, 0):>5,}  ({vc.get(0,0)/len(df)*100:.1f}%)")

    return df


# =============================================================================
# PASO 2 — SPLIT TEMPORAL (sin shuffle)
# =============================================================================
def temporal_split(df: pd.DataFrame):
    """
    Split 80/20 manteniendo el orden cronológico.
    shuffle=False es CRÍTICO para series de tiempo —
    evita usar datos del futuro para predecir el pasado (data leakage).
    """
    X = df[FEATURES].values
    y = df[TARGET].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size  = 1 - TRAIN_SIZE,
        shuffle    = False,   # ← CRÍTICO: orden temporal preservado
    )

    split_idx = int(len(df) * TRAIN_SIZE)
    print(f"\n  Split temporal (shuffle=False):")
    print(f"    Train: {len(X_train):,} muestras  → hasta {df['datetime'].iloc[split_idx-1]}")
    print(f"    Test : {len(X_test):,}  muestras  → desde {df['datetime'].iloc[split_idx]}")

    return X_train, X_test, y_train, y_test


# =============================================================================
# PASO 3 — ENTRENAMIENTO
# =============================================================================
def train_model(X_train, y_train) -> RandomForestClassifier:
    print(f"\n  Entrenando RandomForestClassifier...")
    print(f"  Parámetros: {RFC_PARAMS}")

    model = RandomForestClassifier(**RFC_PARAMS)
    model.fit(X_train, y_train)
    print("  ✅ Entrenamiento completado.")
    return model


# =============================================================================
# PASO 4 — EVALUACIÓN
# =============================================================================
def evaluate_model(model: RandomForestClassifier, X_test, y_test):
    y_pred      = model.predict(X_test)
    y_pred_prob = model.predict_proba(X_test)[:, 1]

    precision_1 = precision_score(y_test, y_pred, pos_label=1, zero_division=0)
    try:
        auc = roc_auc_score(y_test, y_pred_prob)
    except Exception:
        auc = float("nan")

    print("\n" + "=" * 65)
    print("  REPORTE DE CLASIFICACIÓN (Set de Prueba)")
    print("=" * 65)
    print(classification_report(y_test, y_pred, target_names=["Fracaso(0)", "Éxito(1)"]))

    print("  Matriz de Confusión:")
    cm = confusion_matrix(y_test, y_pred)
    print(f"               Pred=0   Pred=1")
    print(f"  Real=0 (Fracase): {cm[0][0]:>5}   {cm[0][1]:>5}  ← Falsos Positivos: {cm[0][1]}")
    print(f"  Real=1 (Éxito)  : {cm[1][0]:>5}   {cm[1][1]:>5}  ← Verdaderos Positivos: {cm[1][1]}")

    print(f"\n  ★ MÉTRICA CLAVE — Precisión en clase 1 : {precision_1:.4f}  ({precision_1*100:.2f}%)")
    print(f"  ROC-AUC Score                         : {auc:.4f}")

    if precision_1 >= 0.60:
        rating = "🟢 EXCELENTE — modelo comercialmente viable"
    elif precision_1 >= 0.52:
        rating = "🟡 MODERADO — mejor que azar, ajustar hiperparámetros"
    else:
        rating = "🔴 BAJO — revisar features o umbral de señal"

    print(f"  Interpretación : {rating}")

    return precision_1, auc


# =============================================================================
# PASO 5 — IMPORTANCIA DE VARIABLES
# =============================================================================
def print_feature_importance(model: RandomForestClassifier):
    importances = model.feature_importances_
    indices     = np.argsort(importances)[::-1]

    print("\n" + "=" * 65)
    print("  RANKING DE IMPORTANCIA DE VARIABLES")
    print("=" * 65)
    print(f"  {'#':>2}  {'Feature':<20}  {'Importancia':>12}  {'Barra'}")
    print("  " + "─" * 55)
    for rank, i in enumerate(indices, 1):
        bar = "█" * int(importances[i] * 80)
        print(f"  {rank:>2}. {FEATURES[i]:<20}  {importances[i]:>10.4f}  {bar}")


# =============================================================================
# MAIN
# =============================================================================
def main():
    print("=" * 65)
    print("  NEXTWAVE AI — ENTRENAMIENTO DEL FILTRO ML")
    print(f"  Dataset  : {DATASET_FILE}")
    print(f"  Features : {FEATURES}")
    print(f"  Modelo   : RandomForestClassifier")
    print(f"  Salida   : {MODEL_FILE}")
    print("=" * 65)

    # 1. Carga
    df = load_and_preprocess(DATASET_FILE)

    # 2. Split temporal
    X_train, X_test, y_train, y_test = temporal_split(df)

    # 3. Entrenamiento
    model = train_model(X_train, y_train)

    # 4. Evaluación
    precision_1, auc = evaluate_model(model, X_test, y_test)

    # 5. Feature importance
    print_feature_importance(model)

    # 6. Guardar modelo
    joblib.dump(model, MODEL_FILE)
    print(f"\n  ✅ Modelo guardado en: {MODEL_FILE}")
    print(f"     Para cargarlo: model = joblib.load('{MODEL_FILE}')")

    # 7. Guardar métricas resumen
    summary = {
        "precision_clase_1": round(precision_1, 4),
        "roc_auc":           round(auc, 4),
        "train_samples":     len(X_train),
        "test_samples":      len(X_test),
        "features":          FEATURES,
        "rfc_params":        RFC_PARAMS,
    }
    pd.Series(summary).to_json("metricas_modelo.json", indent=2)
    print(f"     Métricas guardadas en: metricas_modelo.json")
    print("=" * 65)


if __name__ == "__main__":
    main()
