"""
test_apis_historicas.py — Benchmark de Extracción de Datos Históricos
=======================================================================
Compara OKX vs Bybit para descarga paginada de 30 días de velas 5m (SOL/USDT).
Métricas: velas descargadas, tiempo total, velocidad, errores.

Uso:
    python test_apis_historicas.py
"""

import time
from datetime import datetime, timezone, timedelta

import ccxt
import pandas as pd


# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURACIÓN
# ─────────────────────────────────────────────────────────────────────────────
SYMBOL      = "SOL/USDT"
TIMEFRAME   = "5m"
DAYS        = 30
MS_PER_5MIN = 5 * 60 * 1000   # milisegundos en 5 minutos

# Timestamp de inicio: hace 30 días desde ahora (UTC)
SINCE_MS = int(
    (datetime.now(timezone.utc) - timedelta(days=DAYS)).timestamp() * 1000
)

EXPECTED_CANDLES = DAYS * 24 * 60 // 5   # 8,640 velas teóricas


# ─────────────────────────────────────────────────────────────────────────────
# FUNCIÓN PRINCIPAL DE DESCARGA PAGINADA
# ─────────────────────────────────────────────────────────────────────────────
def fetch_historical(exchange_id: str, exchange: ccxt.Exchange) -> dict:
    """
    Descarga velas históricas con paginación hasta cubrir los últimos DAYS días.

    Returns dict con métricas: candles, duration_s, candles_per_s, error, gaps
    """
    result = {
        "exchange"      : exchange_id,
        "candles"       : 0,
        "duration_s"    : 0.0,
        "candles_per_s" : 0.0,
        "requests"      : 0,
        "date_from"     : None,
        "date_to"       : None,
        "gaps"          : 0,
        "error"         : None,
    }

    all_candles = []
    since       = SINCE_MS
    limit       = 300   # máximo seguro para ambos exchanges

    print(f"\n{'─'*60}")
    print(f"  [{exchange_id.upper()}] Iniciando descarga paginada...")
    print(f"  Desde : {datetime.fromtimestamp(SINCE_MS/1000, tz=timezone.utc).strftime('%Y-%m-%d %H:%M')} UTC")
    print(f"  Velas esperadas aprox.: {EXPECTED_CANDLES:,}")
    print(f"{'─'*60}")

    t_start = time.perf_counter()

    try:
        while True:
            result["requests"] += 1
            batch = exchange.fetch_ohlcv(
                symbol    = SYMBOL,
                timeframe = TIMEFRAME,
                since     = since,
                limit     = limit,
            )

            if not batch:
                print(f"  [{exchange_id.upper()}] Respuesta vacía — fin de datos.")
                break

            all_candles.extend(batch)
            last_ts = batch[-1][0]

            print(
                f"  [{exchange_id.upper()}] Petición #{result['requests']:>3} → "
                f"{len(batch):>3} velas | "
                f"último: {datetime.fromtimestamp(last_ts/1000, tz=timezone.utc).strftime('%Y-%m-%d %H:%M')} | "
                f"Total acum.: {len(all_candles):,}"
            )

            # Si la última vela es anterior a ahora menos 5 min → continuar
            now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
            if last_ts >= now_ms - MS_PER_5MIN:
                print(f"  [{exchange_id.upper()}] Alcanzado el presente — descarga completa.")
                break

            # Avanzar el cursor al siguiente bloque
            since = last_ts + MS_PER_5MIN

            # Rate limit cortés entre peticiones
            time.sleep(exchange.rateLimit / 1000)

    except ccxt.RateLimitExceeded as e:
        result["error"] = f"RateLimitExceeded: {e}"
        print(f"  [{exchange_id.upper()}] ⚠ RATE LIMIT: {e}")
    except ccxt.BadRequest as e:
        result["error"] = f"BadRequest: {e}"
        print(f"  [{exchange_id.upper()}] ⚠ BAD REQUEST: {e}")
    except ccxt.AuthenticationError as e:
        result["error"] = f"AuthenticationError: {e}"
        print(f"  [{exchange_id.upper()}] ⚠ UNAUTHORIZED: {e}")
    except ccxt.NetworkError as e:
        result["error"] = f"NetworkError (Timeout/ConnectionRefused): {e}"
        print(f"  [{exchange_id.upper()}] ⚠ NETWORK ERROR: {e}")
    except ccxt.ExchangeError as e:
        result["error"] = f"ExchangeError: {e}"
        print(f"  [{exchange_id.upper()}] ⚠ API ERROR: {e}")
    except Exception as e:
        result["error"] = f"{type(e).__name__}: {e}"
        print(f"  [{exchange_id.upper()}] ⚠ ERROR INESPERADO: {e}")

    t_end = time.perf_counter()

    # ── Métricas finales ──────────────────────────────────────────────────────
    result["duration_s"] = round(t_end - t_start, 2)
    result["candles"]    = len(all_candles)

    if all_candles:
        result["candles_per_s"] = round(len(all_candles) / result["duration_s"], 1)
        result["date_from"]     = datetime.fromtimestamp(
            all_candles[0][0] / 1000, tz=timezone.utc
        ).strftime("%Y-%m-%d %H:%M")
        result["date_to"]       = datetime.fromtimestamp(
            all_candles[-1][0] / 1000, tz=timezone.utc
        ).strftime("%Y-%m-%d %H:%M")

        # Detectar gaps (velas con salto >5 min entre timestamps consecutivos)
        ts_series = pd.Series([c[0] for c in all_candles])
        diffs = ts_series.diff().dropna()
        gaps = int((diffs > MS_PER_5MIN * 1.5).sum())
        result["gaps"] = gaps

    return result


# ─────────────────────────────────────────────────────────────────────────────
# EXCHANGES A PROBAR
# ─────────────────────────────────────────────────────────────────────────────
EXCHANGES = {
    "okx":   ccxt.okx({"enableRateLimit": True}),
    "bybit": ccxt.bybit({"enableRateLimit": True}),
}


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────
def main():
    print("=" * 60)
    print("  BENCHMARK: EXTRACCIÓN HISTÓRICA DE DATOS")
    print(f"  Par: {SYMBOL} | TF: {TIMEFRAME} | Período: {DAYS} días")
    print(f"  Velas teóricas esperadas: {EXPECTED_CANDLES:,}")
    print("=" * 60)

    results = []
    for exchange_id, exchange in EXCHANGES.items():
        res = fetch_historical(exchange_id, exchange)
        results.append(res)

    # ── REPORTE FINAL ─────────────────────────────────────────────────────────
    print("\n")
    print("=" * 60)
    print("  REPORTE DE RENDIMIENTO")
    print("=" * 60)

    header = f"{'Métrica':<28} {'OKX':>14} {'Bybit':>14}"
    print(header)
    print("─" * 60)

    def row(label, key, fmt=str):
        vals = [fmt(r[key]) if r[key] is not None else "N/A" for r in results]
        print(f"  {label:<26} {vals[0]:>14} {vals[1]:>14}")

    row("Velas descargadas",    "candles",       lambda x: f"{x:,}")
    row("Cobertura esperada %", "candles",
        lambda x: f"{x / EXPECTED_CANDLES * 100:.1f}%")
    row("Tiempo total (s)",     "duration_s",    lambda x: f"{x:.2f}s")
    row("Velocidad (velas/s)",  "candles_per_s", lambda x: f"{x:,.1f}")
    row("Peticiones HTTP",      "requests",      lambda x: f"{x}")
    row("Gaps detectados",      "gaps",          lambda x: f"{x}")
    row("Fecha inicio datos",   "date_from")
    row("Fecha fin datos",      "date_to")

    print("─" * 60)
    for r in results:
        status = "✅ Sin errores" if not r["error"] else f"❌ {r['error'][:45]}"
        print(f"  {r['exchange'].upper():<8} Estado: {status}")

    print("=" * 60)

    # ── VEREDICTO ──────────────────────────────────────────────────────────────
    print("\n  VEREDICTO:")
    r_okx, r_bybit = results[0], results[1]

    if r_okx["error"] and r_bybit["error"]:
        print("  ⚠  Ambos exchanges devolvieron errores. Revisa la conexión.")
    elif r_okx["error"]:
        print(f"  ✅ Usar BYBIT — OKX falló con: {r_okx['error'][:50]}")
    elif r_bybit["error"]:
        print(f"  ✅ Usar OKX   — Bybit falló con: {r_bybit['error'][:50]}")
    else:
        winner = "OKX" if r_okx["candles"] >= r_bybit["candles"] else "BYBIT"
        faster = "OKX" if r_okx["duration_s"] <= r_bybit["duration_s"] else "BYBIT"
        print(f"  📊 Más velas  : {winner} "
              f"(OKX: {r_okx['candles']:,} | Bybit: {r_bybit['candles']:,})")
        print(f"  ⚡ Más rápido : {faster} "
              f"(OKX: {r_okx['duration_s']:.1f}s | Bybit: {r_bybit['duration_s']:.1f}s)")
        gaps_ok = r_okx["gaps"] <= r_bybit["gaps"]
        print(f"  🔍 Menos gaps : {'OKX' if gaps_ok else 'BYBIT'} "
              f"(OKX: {r_okx['gaps']} | Bybit: {r_bybit['gaps']})")

    print("=" * 60)


if __name__ == "__main__":
    main()
