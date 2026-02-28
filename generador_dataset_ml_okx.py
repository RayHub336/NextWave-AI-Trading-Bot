"""
generador_dataset_ml_okx.py — Dataset de ML para Señales NextWave AI
========================================================================
Descarga 60 días de velas 5m SOL/USDT desde OKX (paginación),
aplica el indicador NextWave (Length:31, Mult:0.89, Source:hlc3),
calcula features técnicas en cada señal y etiqueta el Target de IA.

Salida: dataset_okx_ml.csv

Uso:
    python generador_dataset_ml_okx.py
"""

import time
import math
from datetime import datetime, timezone, timedelta

import ccxt
import numpy as np
import pandas as pd

# ── Importar lógica NextWave ya validada ──────────────────────────────────────
from indicators import calculate_nextwave_signals


# =============================================================================
# CONFIGURACIÓN
# =============================================================================
SYMBOL         = "SOL/USDT"
TIMEFRAME      = "5m"
DAYS           = 365          # 1 año — llevamos OKX al límite
NEXTWAVE_CFG   = dict(length=31, sensitivity_mult=0.89, source_type="hlc3", offset=-1)
FUTURE_CANDLES = 12          # 1 hora de futuro para etiquetar Target
TARGET_PCT     = 0.005       # 0.5% de movimiento para definir éxito
OUTPUT_FILE    = "dataset_okx_ml_MAX.csv"
MS_PER_5MIN    = 5 * 60 * 1000


# =============================================================================
# PASO 1 — DESCARGA PAGINADA DESDE OKX
# =============================================================================
def _find_earliest_since(exchange: ccxt.Exchange, target_since_ms: int) -> int:
    """
    Si OKX no tiene datos desde target_since_ms, busca hacia adelante en
    ventanas de 30 días hasta encontrar la primera vela disponible.
    Retorna el timestamp real más antiguo disponible.
    """
    MS_30D   = 30 * 24 * 60 * 60 * 1000
    probe_ms = target_since_ms
    now_ms   = int(datetime.now(timezone.utc).timestamp() * 1000)

    print("  [OKX] Buscando el histórico más antiguo disponible...")
    while probe_ms < now_ms:
        try:
            probe = exchange.fetch_ohlcv(SYMBOL, TIMEFRAME, since=probe_ms, limit=1)
        except Exception:
            probe = []

        if probe:
            real_dt = datetime.fromtimestamp(probe[0][0] / 1000, tz=timezone.utc)
            print(f"  [OKX] Primera vela disponible: {real_dt.strftime('%Y-%m-%d %H:%M')} UTC")
            return probe[0][0]

        probe_ms += MS_30D
        time.sleep(exchange.rateLimit / 1000)

    return now_ms   # fallback: iniciar desde ahora (no debería ocurrir)


def fetch_okx_paginated(days: int) -> pd.DataFrame:
    """Descarga velas históricas con paginación hasta cubrir `days` días.
    Si OKX no ofrece datos desde el inicio solicitado, arranca desde
    la vela más antigua disponible y continúa sin arrojar error.
    """
    exchange = ccxt.okx({"enableRateLimit": True})
    target_since_ms = int(
        (datetime.now(timezone.utc) - timedelta(days=days)).timestamp() * 1000
    )
    limit       = 300
    all_candles = []
    page        = 0

    print(f"\n{'='*65}")
    print(f"  [OKX] Descargando hasta {days} días × 5m de {SYMBOL}")
    print(f"  Solicitado desde : {datetime.fromtimestamp(target_since_ms/1000, tz=timezone.utc).strftime('%Y-%m-%d %H:%M')} UTC")
    print(f"  Velas teóricas   : {days * 24 * 60 // 5:,}")
    print(f"{'='*65}")

    # ── Verificación elegante: ¿OKX tiene datos tan antiguos? ────────────────
    try:
        probe = exchange.fetch_ohlcv(SYMBOL, TIMEFRAME, since=target_since_ms, limit=1)
    except Exception:
        probe = []

    if probe:
        since = target_since_ms
        print(f"  [OKX] ✅ Histórico de {days} días confirmado.")
    else:
        print(f"  [OKX] ⚠ No hay datos desde hace {days} días. Buscando el primer punto disponible...")
        since = _find_earliest_since(exchange, target_since_ms)
        real_days = (int(datetime.now(timezone.utc).timestamp() * 1000) - since) / (24*60*60*1000)
        print(f"  [OKX] Iniciando desde el dato más antiguo ({real_days:.0f} días de histórico disponible).")

    # ── Bucle de paginación principal ────────────────────────────────────────
    while True:
        page += 1
        try:
            batch = exchange.fetch_ohlcv(SYMBOL, TIMEFRAME, since=since, limit=limit)
        except ccxt.RateLimitExceeded as e:
            print(f"  ⚠  RateLimitExceeded — esperando 10s: {e}")
            time.sleep(10)
            continue
        except ccxt.NetworkError as e:
            print(f"  ⚠  NetworkError — reintentando en 5s: {e}")
            time.sleep(5)
            continue
        except Exception as e:
            print(f"  ❌ Error fatal: {type(e).__name__}: {e}")
            break

        if not batch:
            print(f"  [Pág {page:>3}] Respuesta vacía — fin de datos.")
            break

        all_candles.extend(batch)
        last_ts = batch[-1][0]
        last_dt = datetime.fromtimestamp(last_ts / 1000, tz=timezone.utc)
        print(f"  [Pág {page:>3}] {len(batch):>3} velas | hasta {last_dt.strftime('%Y-%m-%d %H:%M')} | Total: {len(all_candles):,}")

        now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
        if last_ts >= now_ms - MS_PER_5MIN:
            print(f"  [OKX] Presente alcanzado — descarga completa.")
            break

        since = last_ts + MS_PER_5MIN
        time.sleep(exchange.rateLimit / 1000)

    df = pd.DataFrame(all_candles, columns=["timestamp", "open", "high", "low", "close", "volume"])
    df["datetime"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    df = df.drop_duplicates(subset="timestamp").sort_values("timestamp").reset_index(drop=True)

    print(f"\n  ✅ Descarga OKX completada: {len(df):,} velas")
    print(f"     Rango: {df['datetime'].iloc[0]} → {df['datetime'].iloc[-1]}\n")
    return df


# =============================================================================
# PASO 2 — FEATURES TÉCNICAS
# =============================================================================
def add_rsi(df: pd.DataFrame, period: int = 14) -> pd.Series:
    """RSI estándar Wilder."""
    delta  = df["close"].diff()
    gain   = delta.clip(lower=0)
    loss   = (-delta).clip(lower=0)
    avg_g  = gain.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    avg_l  = loss.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    rs     = avg_g / avg_l.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def add_atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
    """Average True Range."""
    hl  = df["high"] - df["low"]
    hcp = (df["high"] - df["close"].shift(1)).abs()
    lcp = (df["low"]  - df["close"].shift(1)).abs()
    tr  = pd.concat([hl, hcp, lcp], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()


def add_volume_relative(df: pd.DataFrame, period: int = 20) -> pd.Series:
    """Volumen relativo: vol / SMA(vol, 20)."""
    sma_vol = df["volume"].rolling(period).mean()
    return df["volume"] / sma_vol.replace(0, np.nan)


def compute_features(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega todas las columnas de features al DataFrame."""
    df = df.copy()
    df["rsi_14"]        = add_rsi(df, 14)
    df["atr_14"]        = add_atr(df, 14)
    df["vol_relativo"]  = add_volume_relative(df, 20)
    # Features de precio adicionales útiles para ML
    df["returns_1"]     = df["close"].pct_change(1)
    df["returns_3"]     = df["close"].pct_change(3)
    df["spread_hl_pct"] = (df["high"] - df["low"]) / df["close"]   # rango de vela normalizado
    return df


# =============================================================================
# PASO 3 — ETIQUETADO DE TARGET (IA Label)
# =============================================================================
def label_target(df: pd.DataFrame, signal_idx: int, signal_type: str) -> int:
    """
    Analiza las siguientes FUTURE_CANDLES velas desde signal_idx.
    Compra  → Target=1 si sube TARGET_PCT antes de caer TARGET_PCT.
    Venta   → Target=1 si cae  TARGET_PCT antes de subir TARGET_PCT.
    Retorna 0 si el umbral contrario se toca primero o no se alcanza ninguno.
    """
    entry_price = df.at[signal_idx, "close"]
    tp = entry_price * (1 + TARGET_PCT)   # take-profit
    sl = entry_price * (1 - TARGET_PCT)   # stop-loss

    end_idx = min(signal_idx + FUTURE_CANDLES, len(df) - 1)

    for i in range(signal_idx + 1, end_idx + 1):
        high_i  = df.at[i, "high"]
        low_i   = df.at[i, "low"]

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


# =============================================================================
# PASO 4 — PIPELINE PRINCIPAL
# =============================================================================
def build_dataset() -> pd.DataFrame:
    # 4.1 Descarga
    df_raw = fetch_okx_paginated(DAYS)

    # 4.2 Indicador NextWave
    print("  [NextWave] Calculando señales...")
    df_ind = calculate_nextwave_signals(df_raw, **NEXTWAVE_CFG)
    total_longs  = int(df_ind["long_signal"].sum())
    total_shorts = int(df_ind["short_signal"].sum())
    print(f"  [NextWave] LONG: {total_longs} | SHORT: {total_shorts} | Total: {total_longs + total_shorts}")

    # 4.3 Features técnicas
    print("  [Features] Calculando RSI, ATR, Volumen Relativo...")
    df_feat = compute_features(df_ind)

    # 4.4 Filtrar solo filas con señal y reindexar para acceso por entero
    df_feat = df_feat.reset_index(drop=True)
    signal_mask = df_feat["long_signal"] | df_feat["short_signal"]
    signal_rows = df_feat[signal_mask].index.tolist()

    print(f"  [Label]    Calculando Target para {len(signal_rows)} señales...")

    records = []
    for idx in signal_rows:
        row         = df_feat.loc[idx]
        signal_type = "LONG" if row["long_signal"] else "SHORT"

        # Descartar señales sin suficiente futuro para etiquetar
        if idx + FUTURE_CANDLES >= len(df_feat):
            continue

        target = label_target(df_feat, idx, signal_type)

        records.append({
            # ── Identificador ──────────────────────────────────────────────
            "datetime"      : row["datetime"],
            "signal_type"   : signal_type,
            # ── Precio base ────────────────────────────────────────────────
            "open"          : round(row["open"],   4),
            "high"          : round(row["high"],   4),
            "low"           : round(row["low"],    4),
            "close"         : round(row["close"],  4),
            "volume"        : round(row["volume"], 2),
            # ── HMA NextWave ───────────────────────────────────────────────
            "hma_slow"      : round(row["hma_slow"], 6),
            "hma_fast"      : round(row["hma_fast"], 6),
            # ── Features técnicas ──────────────────────────────────────────
            "rsi_14"        : round(row["rsi_14"],       2),
            "atr_14"        : round(row["atr_14"],       6),
            "vol_relativo"  : round(row["vol_relativo"],  4),
            "returns_1"     : round(row["returns_1"],     6),
            "returns_3"     : round(row["returns_3"],     6),
            "spread_hl_pct" : round(row["spread_hl_pct"], 6),
            # ── Target ─────────────────────────────────────────────────────
            "target"        : target,
        })

    dataset = pd.DataFrame(records)

    # 4.5 Limpieza de nulos
    before = len(dataset)
    dataset = dataset.dropna()
    after  = len(dataset)
    print(f"  [Limpieza] Eliminadas {before - after} filas con NaN. Quedan: {after}")

    return dataset


# =============================================================================
# MAIN
# =============================================================================
def main():
    print("=" * 65)
    print("  NEXTWAVE ML DATASET GENERATOR — MAX HISTORY")
    print(f"  {SYMBOL} | {TIMEFRAME} | hasta {DAYS} días | OKX")
    print(f"  NextWave: Length={NEXTWAVE_CFG['length']} | Mult={NEXTWAVE_CFG['sensitivity_mult']}")
    print(f"  Target  : ventana={FUTURE_CANDLES} velas | umbral={TARGET_PCT*100:.1f}%")
    print(f"  Velas teóricas: {DAYS * 24 * 60 // 5:,} (real depende del histórico de OKX)")
    print("=" * 65)

    t0 = time.perf_counter()

    dataset = build_dataset()

    # ── Guardar CSV ────────────────────────────────────────────────────────────
    dataset.to_csv(OUTPUT_FILE, index=False)
    elapsed = time.perf_counter() - t0

    # ── Reporte Final ──────────────────────────────────────────────────────────
    longs  = dataset[dataset["signal_type"] == "LONG"]
    shorts = dataset[dataset["signal_type"] == "SHORT"]

    print(f"\n{'='*65}")
    print("  DATASET GENERADO EXITOSAMENTE")
    print(f"{'='*65}")
    print(f"  Archivo     : {OUTPUT_FILE}")
    print(f"  Total señales: {len(dataset)}")
    print(f"  LONG        : {len(longs)}  | Target=1: {longs['target'].sum()} ({longs['target'].mean()*100:.1f}%)")
    print(f"  SHORT       : {len(shorts)} | Target=1: {shorts['target'].sum()} ({shorts['target'].mean()*100:.1f}%)")
    print(f"  Balance     : {dataset['target'].mean()*100:.1f}% éxitos globales")
    print(f"  Tiempo total: {elapsed:.1f}s")
    print(f"{'='*65}")
    print(f"\n  Preview (últimas 5 filas):")
    print(dataset.tail().to_string(index=False))
    print(f"{'='*65}\n")


if __name__ == "__main__":
    main()
