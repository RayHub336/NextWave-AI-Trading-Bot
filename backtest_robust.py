import pandas as pd
import numpy as np
from data_loader import fetch_data
from indicators import calculate_nextwave_signals

def run_optimization_with_negatives(symbol='ETH/USDT', timeframe='5m', limit=3000):
    # POSITIVE TARGETS (Must Hit)
    pos_targets = [
        ('2026-01-28 13:35:00', 'long_signal'),
        ('2026-01-28 14:10:00', 'short_signal'),
        ('2026-01-28 15:35:00', 'long_signal')
    ]
    
    # NEGATIVE TARGETS (Must Avoid) - Times where we know signals are False Positives
    # We will penalize if a signal appears within +/- 30 mins of these
    neg_targets = [
        ('2026-01-25 18:30:00', 'short_signal'),
        ('2026-01-25 19:15:00', 'long_signal')
    ]
    
    print(f"--- Optimización Robusta (Positivos + Negativos) ---")
    
    df = fetch_data(symbol, timeframe, limit)
    if df.empty: return

    matches = []
    
    # Grid Search Specs (Expanded)
    sources = ['close', 'hlc3', 'hl2', 'ohlc4']
    offsets = [0, -1, 1]
    lengths = range(25, 45) # 29 was good, try around it
    lengths = range(25, 45) # 29 was good, try around it
    multipliers = [round(x, 2) for x in np.arange(0.80, 0.96, 0.01)]
    
    total = len(sources) * len(offsets) * len(lengths) * len(multipliers)
    print(f"Probando {total} combinaciones...")
    
    count = 0
    for src in sources:
        for off in offsets:
            for L in lengths:
                for M in multipliers:
                    count += 1
                    if count % 1000 == 0: print(f"  {count}/{total}...")
                    
                    df_res = calculate_nextwave_signals(df, L, M, src, off)
                    
                    # 1. Check Positives
                    pos_hits = 0
                    pos_error = 0
                    
                    clean_run = True
                    
                    for pt_str, pt_type in pos_targets:
                         pt_ts = pd.to_datetime(pt_str)
                         sigs = df_res[df_res[pt_type]]
                         if sigs.empty:
                             clean_run = False
                             break
                             
                         diff = (sigs['datetime'] - pt_ts).abs().min().total_seconds() / 60
                         if diff == 0:
                             pos_hits += 1
                         elif diff <= 15: # Tolerance
                             pos_error += diff
                         else:
                             clean_run = False # Too far
                    
                    if not clean_run or pos_hits < 2: # At least 2 perfect positives
                        continue
                        
                    # 2. Check Negatives (The Filter)
                    neg_hits = 0 # Count how many we AVOIDED successfully
                    
                    for nt_str, nt_type in neg_targets:
                        nt_ts = pd.to_datetime(nt_str)
                        # Check strictly around window
                        start_w = nt_ts - pd.Timedelta(minutes=30)
                        end_w = nt_ts + pd.Timedelta(minutes=30)
                        
                        mask = (df_res['datetime'] >= start_w) & (df_res['datetime'] <= end_w)
                        bad_sigs = df_res[mask & df_res[nt_type]]
                        
                        if bad_sigs.empty:
                            neg_hits += 1 # Success! Avoided false positive
                        else:
                            # If it exists, maybe it's shifted? If it's very close, it's a fail.
                            pass
                            
                    # Calculate Score
                    # Priority: Avoid Negatives > Hit Positives
                    score = (neg_hits * 1000) + (pos_hits * 100) - pos_error
                    
                    matches.append({
                        'src': src, 'off': off, 'len': L, 'mult': M,
                        'score': score,
                        'pos_hits': pos_hits,
                        'neg_avoided': neg_hits,
                        'pos_error': pos_error
                    })

    matches.sort(key=lambda x: x['score'], reverse=True)
    
    print("\n--- TOP RESULTADOS ---")
    for m in matches[:5]:
         print(f"Score: {m['score']:.0f} | Avoided: {m['neg_avoided']}/2 | Hits: {m['pos_hits']}/3 | Err: {m['pos_error']:.0f}m")
         print(f"   Config: Src={m['src']}, L={m['len']}, M={m['mult']}, Off={m['off']}")

if __name__ == "__main__":
    run_optimization_with_negatives()
