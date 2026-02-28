import pandas as pd
import numpy as np
from data_loader import fetch_data
from indicators import calculate_nextwave_signals

def final_optimization():
    """
    Optimización FINAL usando los 19 targets verificados por el usuario (28-30 Ene).
    """
    
    # TARGETS VERIFICADOS POR EL USUARIO (Hora Real en su Gráfico)
    verified_targets = [
        ('2026-01-28 12:10:00', 'short_signal'),
        ('2026-01-28 13:35:00', 'long_signal'),
        ('2026-01-28 14:10:00', 'short_signal'),
        ('2026-01-28 15:35:00', 'long_signal'),
        ('2026-01-28 16:40:00', 'short_signal'),
        ('2026-01-28 19:10:00', 'short_signal'),
        ('2026-01-28 19:45:00', 'long_signal'),
        ('2026-01-29 03:00:00', 'long_signal'),
        ('2026-01-29 03:25:00', 'short_signal'),  # Corrección: era SHORT no LONG
        ('2026-01-29 08:25:00', 'long_signal'),  # El LONG real antes del 9:10
        ('2026-01-29 08:40:00', 'short_signal'),
        ('2026-01-29 19:30:00', 'long_signal'),
        # 21:35 OMITIDO (no hay señal)
        ('2026-01-30 01:50:00', 'long_signal'),
        ('2026-01-30 02:05:00', 'short_signal'),
        ('2026-01-30 02:35:00', 'long_signal'),
        ('2026-01-30 10:45:00', 'long_signal'),
        ('2026-01-30 13:50:00', 'long_signal'),
        ('2026-01-30 14:50:00', 'short_signal'),
    ]
    
    print("--- Optimización FINAL (19 Targets Verificados 28-30 Ene) ---")
    
    df = fetch_data('ETH/USDT', '5m', limit=5000)
    if df.empty:
        print("Error: no se pudieron descargar datos.")
        return
    
    # Expanded Grid Search
    sources = ['hlc3', 'close', 'hl2', 'ohlc4']
    offsets = range(-3, 4)  # -3 a +3 velas
    lengths = range(20, 40)  # Amplio rango
    multipliers = [round(x, 2) for x in np.arange(0.75, 1.0, 0.02)]
    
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
                    perfect_matches = 0
                    near_matches = 0  # Dentro de 15 min
                    failed = 0
                    
                    for target_time, target_type in verified_targets:
                        target_ts = pd.to_datetime(target_time)
                        
                        # Buscar ventana amplia (+/- 90 min)
                        start_w = target_ts - pd.Timedelta(minutes=90)
                        end_w = target_ts + pd.Timedelta(minutes=90)
                        
                        mask = (df_res['datetime'] >= start_w) & (df_res['datetime'] <= end_w)
                        candidates = df_res[mask & df_res[target_type]]
                        
                        if candidates.empty:
                            total_error_min += 300  # Penalización fuerte
                            failed += 1
                        else:
                            diffs = (candidates['datetime'] - target_ts).abs()
                            min_diff = diffs.min()
                            min_diff_min = min_diff.total_seconds() / 60
                            
                            total_error_min += min_diff_min
                            
                            if min_diff_min == 0:
                                perfect_matches += 1
                            elif min_diff_min <= 15:  # 3 velas de margen
                                near_matches += 1
                    
                    avg_error = total_error_min / len(verified_targets)
                    
                    # Score: Priorizar matches perfectos y minimizar error
                    score = (perfect_matches * 1000) + (near_matches * 100) - avg_error
                    
                    results.append({
                        'src': src, 'off': off, 'len': L, 'mult': M,
                        'perfect': perfect_matches,
                        'near': near_matches,
                        'failed': failed,
                        'avg_error': avg_error,
                        'score': score
                    })
    
    # Ordenar por score (descendente)
    results.sort(key=lambda x: x['score'], reverse=True)
    
    print("\n--- TOP 5 CONFIGURACIONES ---")
    for r in results[:5]:
        print(f"Perfect: {r['perfect']}/19 | Near: {r['near']}/19 | Fallidas: {r['failed']} | Avg Error: {r['avg_error']:.1f}min")
        print(f"   Config: Src={r['src']}, L={r['len']}, M={r['mult']:.2f}, Off={r['off']:+d} | Score: {r['score']:.0f}")
    
    if results:
        best = results[0]
        print(f"\n--- GANADOR ABSOLUTO ---")
        print(f"Source: {best['src']}")
        print(f"Length: {best['len']}")
        print(f"Multiplicador: {best['mult']:.2f}")
        print(f"Offset: {best['off']:+d} velas")
        print(f"\nMatches Perfectos: {best['perfect']}/19")
        print(f"Matches Cercanos (±15min): {best['near']}/19")
        print(f"Error Promedio: {best['avg_error']:.1f} minutos")
        
        # Guardar en archivo de configuración
        with open('config_optimizada.txt', 'w') as f:
            f.write(f"# Configuración Optimizada - NextWave AI Replica\n")
            f.write(f"# Basado en 19 targets verificados (28-30 Ene 2026)\n\n")
            f.write(f"source={best['src']}\n")
            f.write(f"length={best['len']}\n")
            f.write(f"multiplier={best['mult']:.2f}\n")
            f.write(f"offset={best['off']}\n")
            f.write(f"timeframe=5m\n")
            f.write(f"\n# Resultados:\n")
            f.write(f"# Matches perfectos: {best['perfect']}/19\n")
            f.write(f"# Matches cercanos: {best['near']}/19\n")
            f.write(f"# Error promedio:  {best['avg_error']:.1f} min\n")
        
        print("\n✅ Configuración guardada en: config_optimizada.txt")

if __name__ == "__main__":
    final_optimization()
