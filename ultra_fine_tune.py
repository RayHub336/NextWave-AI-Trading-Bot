import pandas as pd
import numpy as np
from data_loader import fetch_data
from indicators import calculate_nextwave_signals

def ultra_fine_tuning():
    """
    Ajuste ultra-fino usando los 10 targets más recientes validados (30 Ene).
    Variación mínima alrededor de la config ganadora: HL2, L=20, M=0.79, Off=-3
    """
    
    # TARGETS RECIÉN VERIFICADOS (30 Ene - Horas Reales)
    latest_targets = [
        ('2026-01-30 14:30:00', 'long_signal'),
        ('2026-01-30 14:50:00', 'short_signal'),
        ('2026-01-30 15:35:00', 'long_signal'),
        ('2026-01-30 16:00:00', 'short_signal'),
        ('2026-01-30 16:25:00', 'long_signal'),
        ('2026-01-30 17:00:00', 'short_signal'),
        ('2026-01-30 17:20:00', 'long_signal'),
        ('2026-01-30 17:55:00', 'short_signal'),
        ('2026-01-30 18:25:00', 'long_signal'),
        ('2026-01-30 20:05:00', 'short_signal'),
    ]
    
    print("--- Ajuste Ultra-Fino (10 Targets Más Recientes) ---")
    print("Base: HL2, Length=20")
    print("Variando: Offset (-2 a -4) y Multiplicador (0.77 a 0.81)")
    
    df = fetch_data('ETH/USDT', '5m', limit=1000)
    if df.empty:
        print("Error descargando datos.")
        return
    
    # Micro Grid Search
    source = 'hl2'  # Fijo
    length = 20      # Fijo
    offsets = [-2, -3, -4]
    multipliers = [round(x, 2) for x in np.arange(0.77, 0.82, 0.01)]  # 0.77, 0.78, 0.79, 0.80, 0.81
    
    total = len(offsets) * len(multipliers)
    print(f"Probando {total} micro-combinaciones...\n")
    
    results = []
    
    for off in offsets:
        for mult in multipliers:
            df_res = calculate_nextwave_signals(df, length, mult, source, off)
            
            total_error_min = 0
            perfect = 0
            near = 0  # ±5 min
            
            for target_time, target_type in latest_targets:
                target_ts = pd.to_datetime(target_time)
                
                # Ventana de búsqueda: ±30 min
                start_w = target_ts - pd.Timedelta(minutes=30)
                end_w = target_ts + pd.Timedelta(minutes=30)
                
                mask = (df_res['datetime'] >= start_w) & (df_res['datetime'] <= end_w)
                candidates = df_res[mask & df_res[target_type]]
                
                if candidates.empty:
                    total_error_min += 100  # Penalización
                else:
                    diffs = (candidates['datetime'] - target_ts).abs()
                    min_diff = diffs.min()
                    min_diff_min = min_diff.total_seconds() / 60
                    
                    total_error_min += min_diff_min
                    
                    if min_diff_min == 0:
                        perfect += 1
                    elif min_diff_min <= 5:
                        near += 1
            
            avg_error = total_error_min / len(latest_targets)
            
            results.append({
                'off': off,
                'mult': mult,
                'perfect': perfect,
                'near': near,
                'avg_error': avg_error,
                'score': (perfect * 100) + (near * 50) - avg_error
            })
    
    # Ordenar por mejor score
    results.sort(key=lambda x: x['score'], reverse=True)
    
    print("--- TOP 3 CONFIGURACIONES ---")
    for r in results[:3]:
        print(f"Offset: {r['off']:+d} | Mult: {r['mult']:.2f} -> Perfect: {r['perfect']}/10 | Near(±5m): {r['near']}/10 | Avg: {r['avg_error']:.1f}min | Score: {r['score']:.0f}")
    
    if results:
        best = results[0]
        print(f"\n--- CONFIGURACIÓN ULTRA-OPTIMIZADA ---")
        print(f"Source: hl2")
        print(f"Length: 20")
        print(f"Multiplicador: {best['mult']:.2f}")
        print(f"Offset: {best['off']:+d} velas")
        print(f"\nMatches Perfectos: {best['perfect']}/10")
        print(f"Matches Muy Cercanos (±5min): {best['near']}/10")
        print(f"Error Promedio: {best['avg_error']:.1f} minutos")
        
        # Guardar
        with open('config_ultra_optimizada.txt', 'w') as f:
            f.write(f"# Configuración Ultra-Optimizada - NextWave AI Replica\n")
            f.write(f"# Ajuste fino basado en 10 targets más recientes (30 Ene 2026)\n\n")
            f.write(f"source=hl2\n")
            f.write(f"length=20\n")
            f.write(f"multiplier={best['mult']:.2f}\n")
            f.write(f"offset={best['off']}\n")
            f.write(f"timeframe=5m\n")
            f.write(f"\n# Resultados:\n")
            f.write(f"# Matches perfectos: {best['perfect']}/10\n")
            f.write(f"# Matches cercanos (±5min): {best['near']}/10\n")
            f.write(f"# Error promedio: {best['avg_error']:.1f} min\n")
        
        print("\n✅ Configuración guardada en: config_ultra_optimizada.txt")

if __name__ == "__main__":
    ultra_fine_tuning()
