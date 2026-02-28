"""
evaluar_aciertos.py — Active Learning Evaluator
========================================================================
Lee las señales guardadas en vivo desde `live_learning_data.csv`,
descarga datos de OKX para ver qué pasó en las siguientes horas,
y etiqueta si la señal fue un Target=1 (Éxito) o Target=0 (Fracaso).
Guarda los resultados en `dataset_reentrenamiento.csv`.

Uso:
    python evaluar_aciertos.py
"""

import os
import time
import pandas as pd
from datetime import datetime, timezone, timedelta
import ccxt

# =============================================================================
# CONFIGURACIÓN (debe ser idéntica al generador de ML y monitor)
# =============================================================================
SYMBOL = "SOL/USDT"
TIMEFRAME = "5m"
FUTURE_CANDLES = 12       # 1 hora de futuro para etiquetar Target
TARGET_PCT = 0.005        # 0.5% de movimiento para definir éxito

LIVE_FILE = "live_learning_data.csv"
OUTPUT_FILE = "dataset_reentrenamiento.csv"
WAIT_HOURS = 4            # Esperar 4 horas antes de evaluar


def fetch_future_candles(exchange, signal_dt, limit=20):
    """
    Descarga algunas velas a partir de la fecha de la señal para evaluar.
    """
    # Convertir a ms y restar 5 minutos para asegurar que tenemos la vela de la señal
    since_ms = int(signal_dt.timestamp() * 1000) - (5 * 60 * 1000)
    
    try:
        batch = exchange.fetch_ohlcv(SYMBOL, TIMEFRAME, since=since_ms, limit=limit)
        if not batch:
            return None
        
        df = pd.DataFrame(batch, columns=["timestamp", "open", "high", "low", "close", "volume"])
        df["datetime"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
        return df
    except Exception as e:
        print(f"Error descargando datos de OKX: {e}")
        return None

def label_target_for_signal(df_future, signal_type, entry_price):
    """
    Lógica de etiquetado idéntica a generador_dataset_ml_okx.py
    """
    tp = entry_price * (1 + TARGET_PCT)
    sl = entry_price * (1 - TARGET_PCT)
    
    # Nos saltamos la primera vela si es la misma vela de entrada (por si acaso coincide)
    start_idx = 0
    
    # Limitar el análisis a FUTURE_CANDLES a partir de la vela de la señal
    end_idx = min(start_idx + FUTURE_CANDLES, len(df_future) - 1)
    
    for i in range(start_idx, end_idx + 1):
        high_i = df_future.at[i, "high"]
        low_i  = df_future.at[i, "low"]

        if signal_type == "LONG":
            if high_i >= tp:
                return 1   # precio subió → éxito
            if low_i  <= sl:
                return 0   # cayó primero → fracaso
        elif signal_type == "SHORT":
            if low_i  <= sl:
                return 1   # precio cayó → éxito
            if high_i >= tp:
                return 0   # subió primero → fracaso

    return 0   # no alcanzó ningún umbral en la ventana

def main():
    print("=" * 70)
    print("   NEXTWAVE AI — EVALUADOR DE BITÁCORA (ACTIVE LEARNING)")
    print("=" * 70)

    if not os.path.exists(LIVE_FILE):
        print(f"⚠️  No se encontró el archivo '{LIVE_FILE}'. Nada que evaluar.")
        return

    # Leer bitácora
    try:
        df_live = pd.read_csv(LIVE_FILE)
    except Exception as e:
        print(f"❌ Error al leer '{LIVE_FILE}': {e}")
        return

    if df_live.empty:
        print(f"ℹ️  El archivo '{LIVE_FILE}' está vacío. Nada que evaluar.")
        return

    # Limpiar posibles NaNs en fechas
    df_live = df_live.dropna(subset=['timestamp']).copy()
    
    try:
        df_live['timestamp_dt'] = pd.to_datetime(df_live['timestamp'], utc=True)
    except Exception as e:
        # En caso de que no tenga tz info en el string
        df_live['timestamp_dt'] = pd.to_datetime(df_live['timestamp']).dt.tz_localize('UTC')

    now = datetime.now(timezone.utc)
    cutoff_time = now - timedelta(hours=WAIT_HOURS)

    # Filtrar señales antiguas que ya se pueden evaluar
    ready_mask = df_live['timestamp_dt'] <= cutoff_time
    df_ready = df_live[ready_mask].copy()
    df_pending = df_live[~ready_mask].copy()

    if df_ready.empty:
        print(f"ℹ️  Hay {len(df_pending)} señales, pero ninguna tiene más de {WAIT_HOURS} horas de antigüedad.")
        print(f"   (Próxima evaluación posible: {df_pending['timestamp_dt'].min() + timedelta(hours=WAIT_HOURS)})")
        return

    print(f"🔍 Evaluando {len(df_ready)} señales antiguas...")
    
    # Conectarse a OKX
    exchange = ccxt.okx({"enableRateLimit": True})
    
    evaluated_records = []
    
    for idx, row in df_ready.iterrows():
        signal_dt = row['timestamp_dt']
        signal_type = row['signal_type']
        entry_price = row['price']
        
        print(f"  Analizando señal: {signal_dt.strftime('%Y-%m-%d %H:%M:%S')} | {signal_type} | ${entry_price:.4f}")
        
        # Necesitamos FUTURE_CANDLES velas de 5m (es decir 1 hora) después de la señal
        # Pedimos 20 velas para tener margen
        df_future = fetch_future_candles(exchange, signal_dt, limit=20)
        
        target = 0
        if df_future is not None and not df_future.empty:
            # Encontrar el índice correcto para empezar a contar el futuro
            # Buscamos la vela cuyo timestamp_dt sea >= al signal_dt
            mask_after = df_future['datetime'] > signal_dt
            if mask_after.any():
                start_idx_future = df_future[mask_after].index[0]
                # Cortar el dataframe desde ese punto para evaluar
                df_to_eval = df_future.iloc[start_idx_future:].reset_index(drop=True)
                
                target = label_target_for_signal(df_to_eval, signal_type, entry_price)
                print(f"    -> Resultado: TARGET={target}")
            else:
                print(f"    -> ⚠️ Datos futuros insuficientes, asumiendo Target=0")
        else:
            print("    -> ⚠️ Error al obtener datos de OKX, asumiendo Target=0")
        
        # Eliminar las columnas extra que creamos temporalmente
        record = row.drop('timestamp_dt').to_dict()
        record['target'] = target
        evaluated_records.append(record)
        
        time.sleep(exchange.rateLimit / 1000) # Respetar rate limit OKX

    # 1. Guardar evaluadas en dataset maestro (dataset_reentrenamiento.csv)
    df_new_dataset = pd.DataFrame(evaluated_records)
    
    # Nos aseguramos de mantener el mismo orden de columnas + target al final
    cols = [
        "timestamp", "signal_type", "price", 
        "rsi_14", "atr_14", "vol_relativo", "returns_1", "returns_3", "spread_hl_pct", 
        "ai_probability", "ai_decision", "target"
    ]
    df_new_dataset = df_new_dataset[cols]

    if os.path.exists(OUTPUT_FILE):
        df_new_dataset.to_csv(OUTPUT_FILE, mode='a', header=False, index=False)
    else:
        df_new_dataset.to_csv(OUTPUT_FILE, index=False)
        
    print(f"\n✅ Guardadas {len(df_new_dataset)} nuevas filas en '{OUTPUT_FILE}'")

    # 2. Actualizar el archivo en vivo (quitar las evaluadas)
    df_pending.drop(columns=['timestamp_dt'], inplace=True, errors='ignore')
    df_pending.to_csv(LIVE_FILE, index=False)
    
    print(f"🧹 Archivo '{LIVE_FILE}' limpiado. Quedan {len(df_pending)} señales pendientes.")
    print("=" * 70)


if __name__ == "__main__":
    main()
