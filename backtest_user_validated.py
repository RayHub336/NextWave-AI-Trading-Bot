import pandas as pd
import numpy as np
from data_loader import fetch_data
from indicators import calculate_nextwave_signals

def optimize_against_user_data():
    """
    Optimización basada en las 20 señales verificadas manualmente por el usuario.
    """
    
    # TARGETS REALES DEL USUARIO (Hora Script -> Hora Real en Gráfico)
    # Format: (hora_generada, tipo, hora_real_grafico)
    user_validated = [
        ('2026-01-25 09:30:00', 'long_signal', '2026-01-25 09:30:00'),   # Match perfecto
        ('2026-01-26 01:45:00', 'short_signal', '2026-01-26 02:05:00'),  # +20min
        ('2026-01-26 06:25:00', 'long_signal', '2026-01-26 04:15:00'),   # -130min (!!)
        ('2026-01-26 07:30:00', 'short_signal', '2026-01-26 09:00:00'),  # +90min
        ('2026-01-26 10:10:00', 'long_signal', '2026-01-26 09:25:00'),   # -45min
        ('2026-01-26 13:05:00', 'short_signal', '2026-01-26 12:40:00'),  # -25min
        ('2026-01-26 14:55:00', 'long_signal', '2026-01-26 14:30:00'),   # -25min
        ('2026-01-26 17:40:00', 'short_signal', '2026-01-26 17:10:00'),  # -30min
        ('2026-01-26 22:35:00', 'short_signal', '2026-01-26 22:15:00'),  # -20min
        ('2026-01-26 23:45:00', 'long_signal', '2026-01-26 23:30:00'),   # -15min
        ('2026-01-27 04:20:00', 'long_signal', '2026-01-27 01:25:00'),   # -175min (!!)
        ('2026-01-27 07:25:00', 'long_signal', '2026-01-27 07:30:00'),   # +5min (casi)
        ('2026-01-27 09:30:00', 'long_signal', '2026-01-27 11:30:00'),   # +120min
        ('2026-01-27 16:00:00', 'long_signal', '2026-01-27 15:45:00'),   # -15min
        ('2026-01-27 17:00:00', 'short_signal', '2026-01-27 17:05:00'),  # +5min (casi)
        ('2026-01-27 22:55:00', 'long_signal', '2026-01-27 23:20:00'),   # +25min
        ('2026-01-28 08:25:00', 'long_signal', '2026-01-28 09:30:00'),   # +65min
        ('2026-01-28 09:05:00', 'long_signal', '2026-01-28 09:30:00'),   # +25min
        ('2026-01-28 15:35:00', 'long_signal', '2026-01-28 15:35:00'),   # Match perfecto!
        ('2026-01-28 17:20:00', 'short_signal', '2026-01-28 16:40:00'),  # -40min
    ]
    
    print("--- Optimización Basada en Validación Manual (20 Targets) ---")
    print(f"Buscando configuración que minimice error temporal...")
    
    df = fetch_data('ETH/USDT', '5m', limit=5000)
    if df.empty: return
    
    # Grid Search (Expandido para capturar variaciones temporales)
    sources = ['hlc3', 'close', 'hl2', 'ohlc4']
    offsets = range(-5, 6)  # De -5 a +5 velas
    lengths = range(25, 40)
    multipliers = [round(x, 2) for x in np.arange(0.80, 0.96, 0.02)]  # Paso más grueso (más rápido)
    
    total = len(sources) * len(offsets) * len(lengths) * len(multipliers)
    print(f"Probando {total} combinaciones...")
    
    results = []
    count = 0
    
    for src in sources:
        for off in offsets:
            for L in lengths:
                for M in multipliers:
                    count += 1
                    if count % 2000 == 0:
                        print(f"  {count}/{total}...")
                    
                    df_res = calculate_nextwave_signals(df, L, M, src, off)
                    
                    total_error_min = 0
                    matched = 0
                    
                    # Para cada target del usuario
                    for _, signal_type, real_time in user_validated:
                        real_ts = pd.to_datetime(real_time)
                        
                        # Buscar señales de ese tipo cerca (+/- 180 min = 3 horas de ventana)
                        start_w = real_ts - pd.Timedelta(minutes=180)
                        end_w = real_ts + pd.Timedelta(minutes=180)
                        
                        mask = (df_res['datetime'] >= start_w) & (df_res['datetime'] <= end_w)
                        candidates = df_res[mask & df_res[signal_type]]
                        
                        if candidates.empty:
                            total_error_min += 500  # Penalización grande
                        else:
                            # Encontrar la más cercana
                            diffs = (candidates['datetime'] - real_ts).abs()
                            min_diff_min = diffs.min().total_seconds() / 60
                            total_error_min += min_diff_min
                            
                            if min_diff_min <= 5:  # Match "perfecto" (1 vela de margen)
                                matched += 1
                    
                    # Promedio de error
                    avg_error = total_error_min / len(user_validated)
                    
                    results.append({
                        'src': src, 'off': off, 'len': L, 'mult': M,
                        'avg_error_min': avg_error,
                        'total_error': total_error_min,
                        'perfect_matches': matched
                    })
    
    # Ordenar por: más matches perfectos, luego menor error promedio
    results.sort(key=lambda x: (-x['perfect_matches'], x['avg_error_min']))
    
    print("\n--- TOP 5 CONFIGURACIONES ---")
    for r in results[:5]:
        print(f"Matches: {r['perfect_matches']}/20 | Avg Error: {r['avg_error_min']:.1f}min | Total: {r['total_error']:.0f}min")
        print(f"   Config: Src={r['src']}, L={r['len']}, M={r['mult']}, Offset={r['off']:+d}")
        
    # Mostrar el mejor en detalle
    if results:
        best = results[0]
        print(f"\n--- MEJOR CONFIGURACIÓN ENCONTRADA ---")
        print(f"Source: {best['src']}, Length: {best['len']}, Mult: {best['mult']}, Offset: {best['off']:+d}")
        print(f"Matches Perfectos: {best['perfect_matches']}/20")
        print(f"Error Promedio: {best['avg_error_min']:.1f} minutos")

if __name__ == "__main__":
    optimize_against_user_data()
