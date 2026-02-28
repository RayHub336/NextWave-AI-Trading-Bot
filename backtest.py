import pandas as pd
import numpy as np
from data_loader import fetch_data
from indicators import calculate_nextwave_signals
import sys

def run_optimization(symbol='ETH/USDT', timeframe='5m', limit=1000):
    # Definir targets
    targets = [
        ('2026-01-28 13:35:00', 'long_signal'),
        ('2026-01-28 14:10:00', 'short_signal'),
        ('2026-01-28 15:35:00', 'long_signal')
    ]
    
    print(f"--- Optimización Rigurosa (Source + HighRes Mult + Offset) para {symbol} 5m ---")
    
    # 1. Obtener Datos
    df = fetch_data(symbol, timeframe, limit)
    if df.empty: return

    matches = []
    
    # Grid Search Specs
    sources = ['close', 'hl2', 'hlc3', 'ohlc4']
    offsets = [-1, 0, 1]
    
    # High Res Multipliers: focus around 0.9 (0.75 to 0.96 steps of 0.01)
    multipliers = [round(x, 2) for x in np.arange(0.75, 0.97, 0.01)]
    
    # Lengths: focus around 31 (25 to 45)
    lengths = range(25, 46)
    
    total_combinations = len(sources) * len(offsets) * len(multipliers) * len(lengths)
    print(f"Probando {total_combinations} combinaciones. Espere...")

    # Iteration
    count = 0
    for src_type in sources:
        for offset in offsets:
            for length in lengths:
                for mult in multipliers:
                    count += 1
                    if count % 2000 == 0:
                        print(f"  Progreso: {count}/{total_combinations}...")

                    # Run Calculation
                    df_res = calculate_nextwave_signals(df, length, sensitivity_mult=mult, source_type=src_type, offset=offset)
                    
                    hits = 0
                    error_min = 0.0
                    
                    # Target Check
                    valid_config = True
                    for target_ts_str, target_type in targets:
                        target_ts = pd.to_datetime(target_ts_str)
                        signals = df_res[df_res[target_type]]
                        
                        if signals.empty:
                            valid_config = False
                            break
                        
                        diffs = (signals['datetime'] - target_ts).abs().dt.total_seconds() / 60
                        best_diff = diffs.min()
                        
                        # Queremos exactitud total (0 diff)
                        # Pero sumamos error para rankear los "casi perfectos"
                        if best_diff == 0:
                            hits += 1
                        else:
                            error_min += best_diff
                            
                        # Si el error ya es muy grande (> 60m), descartar rápido
                        if error_min > 60:
                            valid_config = False
                            break
                            
                    if valid_config:
                        # Guardamos candidatos decentes (al menos 2 hits perfectos o error muy bajo)
                        if hits >= 2 or error_min <= 10:
                             matches.append({
                                'source': src_type,
                                'offset': offset,
                                'length': length,
                                'mult': mult,
                                'hits': hits,
                                'error': error_min
                            })

    # Sort
    matches.sort(key=lambda x: (-x['hits'], x['error']))
    
    print("\n--- RESULTADOS TOP (100% Precisión Buscada) ---")
    perfect_exists = False
    
    for m in matches[:10]:
        print(f"Src: {m['source']} | Off: {m['offset']} | Len: {m['length']} | Mult: {m['mult']} -> Hits: {m['hits']}/3 | Error: {m['error']:.0f}m")
        if m['hits'] == 3:
            perfect_exists = True
            
    if perfect_exists:
        print("\n¡FELICIDADES! Se ha encontrado al menos una configuración con 100% de precisión.")
    else:
        print("\nNo se encontró match 100% perfecto. El mejor sigue teniendo un pequeño error.")

if __name__ == "__main__":
    run_optimization()
