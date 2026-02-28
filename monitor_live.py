"""
NextWave AI Replica - Real-Time Monitoring with Telegram Alerts + ML Filter
============================================================================
Monitorea señales en tiempo real, las filtra con el modelo ML entrenado
(modelo_nextwave.pkl) y envía alertas enriquecidas vía Telegram.

Flujo:
 1. Descarga datos en tiempo real de OKX
 2. Calcula señales NextWave AI
 3. Calcula features técnicas (RSI-14, ATR-14, Vol Relativo, etc.)
 4. Filtra con modelo ML → predict_proba
 5. Guarda la predicción en live_learning_data.csv para re-entrenamiento (Active Learning)
 6. Envía alerta Telegram con decisión IA y % confianza
"""

import argparse
import os
import csv
import time
import math
import joblib
import numpy as np
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

from data_loader import fetch_data
from indicators import calculate_nextwave_signals
from notifier import TelegramNotifier

load_dotenv()

# ─────────────────────────────────────────────────────────
# CONFIGURACIÓN ML
# ─────────────────────────────────────────────────────────
MODEL_PATH      = "modelo_nextwave.pkl"
ML_THRESHOLD    = 0.55      # prob >= umbral → SEÑAL APROBADA
ML_FEATURES     = [
    "signal_type",   # 1=LONG, -1=SHORT
    "rsi_14",
    "atr_14",
    "vol_relativo",
    "returns_1",
    "returns_3",
    "spread_hl_pct",
]


# ─────────────────────────────────────────────────────────
# CARGA DEL MODELO
# ─────────────────────────────────────────────────────────
def load_ml_model(path: str):
    """Carga el modelo ML desde disco. Retorna None si no existe."""
    if not os.path.exists(path):
        print(f"⚠️  Modelo ML no encontrado en '{path}'. El bot operará SIN filtro IA.")
        return None
    model = joblib.load(path)
    print(f"✅ Modelo ML cargado: {path}")
    return model


# ─────────────────────────────────────────────────────────
# FEATURES TÉCNICAS EN VIVO
# ─────────────────────────────────────────────────────────
def _wma(series: pd.Series, length: int) -> pd.Series:
    weights = np.arange(1, length + 1)
    return series.rolling(length).apply(lambda x: np.dot(x, weights) / weights.sum(), raw=True)


def compute_live_features(df: pd.DataFrame, signal_type: str) -> dict | None:
    """
    Calcula las features técnicas para la vela más reciente.
    Devuelve un dict con los valores listos para predict_proba,
    o None si hay NaN (datos insuficientes).
    """
    df = df.copy()

    # ── RSI-14 (Wilder EWM) ───────────────────────────────
    delta = df["close"].diff()
    gain  = delta.clip(lower=0).ewm(alpha=1/14, min_periods=14, adjust=False).mean()
    loss  = (-delta).clip(lower=0).ewm(alpha=1/14, min_periods=14, adjust=False).mean()
    rs    = gain / loss.replace(0, np.nan)
    rsi   = (100 - 100 / (1 + rs)).iloc[-1]

    # ── ATR-14 ───────────────────────────────────────────
    hl  = df["high"] - df["low"]
    hcp = (df["high"] - df["close"].shift(1)).abs()
    lcp = (df["low"]  - df["close"].shift(1)).abs()
    tr  = pd.concat([hl, hcp, lcp], axis=1).max(axis=1)
    atr = tr.ewm(alpha=1/14, min_periods=14, adjust=False).mean().iloc[-1]

    # ── Volumen Relativo ─────────────────────────────────
    sma_vol     = df["volume"].rolling(20).mean().iloc[-1]
    vol_rel     = df["volume"].iloc[-1] / sma_vol if sma_vol else np.nan

    # ── Retornos ─────────────────────────────────────────
    returns_1   = df["close"].pct_change(1).iloc[-1]
    returns_3   = df["close"].pct_change(3).iloc[-1]
    spread_hl   = (df["high"].iloc[-1] - df["low"].iloc[-1]) / df["close"].iloc[-1]

    # ── signal_type numérico ──────────────────────────────
    sig_numeric = 1 if signal_type == "LONG" else -1

    features = {
        "signal_type"  : sig_numeric,
        "rsi_14"       : rsi,
        "atr_14"       : atr,
        "vol_relativo" : vol_rel,
        "returns_1"    : returns_1,
        "returns_3"    : returns_3,
        "spread_hl_pct": spread_hl,
    }

    # Verificar NaN
    if any(np.isnan(v) or v is None for v in features.values()):
        return None

    return features


def ml_filter(model, features: dict) -> tuple[float, bool]:
    """
    Aplica el modelo ML a las features.
    Retorna (probabilidad_exito, aprobada).
    """
    if model is None:
        return 0.0, True   # Sin modelo → dejar pasar todas las señales

    X = np.array([[features[f] for f in ML_FEATURES]])
    prob  = model.predict_proba(X)[0][1]   # prob clase 1 (Éxito)
    approved = prob >= ML_THRESHOLD
    return float(prob), approved


# ─────────────────────────────────────────────────────────
# ACTIVE LEARNING: BITÁCORA DE SEÑALES EN VIVO
# ─────────────────────────────────────────────────────────
def log_signal_data(timestamp, price, signal_type, features, prob, approved):
    """
    Guarda las features y la decisión de la IA de cada señal en un CSV.
    Esto permite descargar luego qué pasó y generar un dataset de re-entrenamiento.
    """
    file_path = "live_learning_data.csv"
    file_exists = os.path.isfile(file_path)
    
    headers = [
        "timestamp", "price", "signal_type", 
        "rsi_14", "atr_14", "vol_relativo", "returns_1", "returns_3", "spread_hl_pct", 
        "ai_probability", "ai_decision"
    ]
    
    # Manejar caso sin features (por ejemplo, si hubo NaNs en el compute_live_features)
    if features is None:
        row = [
            timestamp.strftime('%Y-%m-%d %H:%M:%S'), price, signal_type,
            np.nan, np.nan, np.nan, np.nan, np.nan, np.nan,
            prob, int(approved)
        ]
    else:
        row = [
            timestamp.strftime('%Y-%m-%d %H:%M:%S'), price, signal_type,
            features.get("rsi_14", np.nan),
            features.get("atr_14", np.nan),
            features.get("vol_relativo", np.nan),
            features.get("returns_1", np.nan),
            features.get("returns_3", np.nan),
            features.get("spread_hl_pct", np.nan),
            prob, int(approved)
        ]
        
    try:
        with open(file_path, 'a', newline='') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(headers)
            writer.writerow(row)
        print(f"  💾 Bitácora : Señal guardada en {file_path}")
    except Exception as e:
        print(f"  ⚠️ Error al guardar bitácora ML: {e}")


# ─────────────────────────────────────────────────────────
# MONITOR PRINCIPAL
# ─────────────────────────────────────────────────────────
def monitor_signals(symbol, timeframe, interval_seconds=60, send_alerts=True):
    """
    Monitorea señales NextWave en tiempo real con filtro ML integrado.
    """
    print("=" * 70)
    print("   NEXTWAVE AI — MONITOR EN TIEMPO REAL + FILTRO ML")
    print("=" * 70)
    print(f"\n📊 Par       : {symbol}")
    print(f"⏱️  Timeframe : {timeframe}")
    print(f"🔄 Intervalo : {interval_seconds}s")
    print(f"📱 Telegram  : {'✅ Activado' if send_alerts else '❌ Desactivado'}")
    print(f"🤖 Umbral ML : {ML_THRESHOLD*100:.0f}% confianza mínima")
    print("\nConfiguración NextWave: HMA(31, HLC3, 0.89, -1)")
    print("=" * 70)

    # ── Cargar modelo ML ──────────────────────────────────
    model = load_ml_model(MODEL_PATH)

    # ── Inicializar Telegram ──────────────────────────────
    notifier = None
    if send_alerts:
        try:
            notifier = TelegramNotifier()
            print("\n✅ Telegram notifier inicializado")
            status_model = "✅ Activo" if model else "⚠️ No encontrado (sin filtro)"
            notifier.send_message(
                f"🚀 *Monitor NextWave AI iniciado*\n\n"
                f"📊 Par: {symbol} | TF: {timeframe}\n"
                f"🤖 Filtro ML: {status_model}\n"
                f"🎯 Umbral confianza: {ML_THRESHOLD*100:.0f}%\n\n"
                f"Esperando señales..."
            )
        except Exception as e:
            print(f"⚠️  Telegram no disponible: {e}")
            notifier = None

    last_signal_time = None
    last_signal_type = None
    iteration        = 0

    print(f"\n🔍 Iniciando monitoreo... (Ctrl+C para detener)\n")

    while True:
        try:
            iteration += 1
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            # ── Descarga de datos ─────────────────────────
            df = fetch_data(symbol, timeframe, limit=500)  # 500 velas: margen seguro histórico para HMA

            if df.empty:
                print(f"[{now}] ⚠️  Error al obtener datos. Reintentando...")
                time.sleep(interval_seconds)
                continue

            # ── Señales NextWave ──────────────────────────
            df_signals = calculate_nextwave_signals(
                df,
                length           = 31,
                sensitivity_mult = 0.89,
                source_type      = 'hlc3',
                offset           = -1
            )

            # ── Evaluación de Señal y Debug ────────────────
            # Como offset=-1 deslaza los datos 1 índice, la vela iloc[-1] tiene NaN
            # Por tanto, la "vela cerrada actual" con datos completos es iloc[-2]
            idx_eval = -2 if pd.isna(df_signals.iloc[-1]['hma_fast']) else -1
            latest   = df_signals.iloc[idx_eval]
            
            close_val = latest['close']
            hma_f = latest['hma_fast']
            hma_s = latest['hma_slow']
            
            if pd.notna(hma_f) and pd.notna(hma_s):
                trend_dir = "LONG" if hma_f > hma_s else "SHORT"
            else:
                trend_dir = "UNKNOWN"
                
            print(f"[{now}] [Debug] Idx={idx_eval} | Close: {close_val:.4f} | HMA_Fast: {hma_f:.4f} | HMA_Slow: {hma_s:.4f} | Trend: {trend_dir}")

            new_signal  = None
            if latest['long_signal']:
                new_signal = 'LONG'
            elif latest['short_signal']:
                new_signal = 'SHORT'

            # ── Nueva señal detectada ─────────────────────
            if new_signal and (
                latest['datetime'] != last_signal_time or
                new_signal != last_signal_type
            ):
                price        = latest['close']
                timestamp_dt = latest['datetime']
                timestamp_str = timestamp_dt.strftime('%Y-%m-%d %H:%M:%S')
                emoji         = "🟢" if new_signal == "LONG" else "🔴"

                print(f"\n{'='*70}")
                print(f"🚨 NUEVA SEÑAL DETECTADA {emoji}  |  {new_signal}  |  ${price:.4f}  |  {timestamp_str}")
                print(f"{'='*70}")

                # ── Calcular features ML ──────────────────
                features = compute_live_features(df_signals, new_signal)

                if features is not None:
                    prob, approved = ml_filter(model, features)
                    prob_pct = prob * 100
                    ai_label = "🤖 SEÑAL APROBADA POR IA" if approved else "⚠️ SEÑAL DESCARTADA POR IA"
                    print(f"  Filtro ML  : {ai_label}")
                    print(f"  Prob éxito : {prob_pct:.1f}%")
                    print(f"  Features   : RSI={features['rsi_14']:.1f} | ATR={features['atr_14']:.4f} | VolRel={features['vol_relativo']:.2f}")
                else:
                    prob, approved, prob_pct = 0.0, True, 0.0
                    ai_label = "⚠️ Datos insuficientes para filtro ML"
                    print(f"  Filtro ML  : {ai_label}")

                # ── Guardar bitácora Active Learning ────────
                log_signal_data(timestamp_dt, price, new_signal, features, prob, approved)

                print(f"{'='*70}\n")

                # ── Enviar a Telegram ─────────────────────
                if notifier:
                    success = notifier.send_signal_alert_ml(
                        signal_type  = new_signal,
                        symbol       = symbol,
                        price        = price,
                        timestamp    = timestamp_dt,
                        ai_label     = ai_label,
                        prob_pct     = prob_pct,
                        approved     = approved,
                        features     = features,
                    )
                    status = "✅ Telegram enviado" if success else "❌ Error al enviar Telegram"
                    print(f"  {status}")

                last_signal_time = latest['datetime']
                last_signal_type = new_signal

            else:
                if iteration % 10 == 0:
                    status = "Sin señales nuevas" if not new_signal else f"Última: {last_signal_type}"
                    print(f"[{now}] 🔍 Monitoreando... {status}")

            time.sleep(interval_seconds)

        except KeyboardInterrupt:
            print("\n\n⚠️  Monitor detenido por el usuario")
            if notifier:
                notifier.send_message("⏹️ *Monitor detenido*\n\nEl sistema ha sido pausado.")
            break

        except Exception as e:
            print(f"[{now}] ❌ Error inesperado: {e}")
            if notifier:
                notifier.send_error(f"Error en monitor: {str(e)[:100]}")
            time.sleep(interval_seconds)


# ─────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description='NextWave AI — Monitor en Tiempo Real + Filtro ML'
    )
    parser.add_argument('--symbol',    type=str, default=os.getenv('SYMBOL', 'SOL/USDT'))
    parser.add_argument('--timeframe', type=str, default=os.getenv('TIMEFRAME', '5m'))
    parser.add_argument('--interval',  type=int, default=60)
    parser.add_argument('--no-alerts', action='store_true')
    args = parser.parse_args()

    monitor_signals(
        symbol           = args.symbol,
        timeframe        = args.timeframe,
        interval_seconds = args.interval,
        send_alerts      = not args.no_alerts,
    )


if __name__ == "__main__":
    main()
