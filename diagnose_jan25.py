import pandas as pd
from data_loader import fetch_data
from indicators import calculate_nextwave_signals
import sys

def diagnose_failures(symbol='ETH/USDT', timeframe='5m', limit=3000):
    print("--- Diagnóstico de Fallos: 25 de Enero ---")
    
    # 1. Obtener datos que incluyan el 25 de Enero
    df = fetch_data(symbol, timeframe, limit)
    if df.empty: return

    # Rango a analizar: 25 Enero 18:00 a 20:00 (donde ocurrieron los fallos)
    mask = (df['datetime'] >= '2026-01-25 18:00:00') & (df['datetime'] <= '2026-01-25 20:00:00')
    df_window = df.loc[mask]
    
    if df_window.empty:
        print("No se encontraron datos para la ventana de tiempo del fallo.")
        return

    # Configuraciones a probar: Variaciones alrededor de la ganadora (Len 29, Mult 0.9)
    # Probaremos Lengths más largos (suavizan ruido) y Mults más bajos.
    test_configs = [
        {'len': 29, 'mult': 0.9, 'src': 'hlc3'}, # La actual (Falla)
        {'len': 35, 'mult': 0.8, 'src': 'hlc3'}, # Más suave
        {'len': 40, 'mult': 0.8, 'src': 'hlc3'}, # Original sugerida
        {'len': 31, 'mult': 0.9, 'src': 'close'}, # Alternativa previa
        {'len': 45, 'mult': 0.7, 'src': 'hlc3'}, # Muy suave
    ]

    print(f"\nAnalizando comportamiento en ventana de fallo (25 Ene 18:00 - 20:00)...")
    
    for cfg in test_configs:
        print(f"\nProbando Config: L={cfg['len']}, M={cfg['mult']}, Src={cfg['src']}")
        
        df_res = calculate_nextwave_signals(
            df, 
            length=cfg['len'], 
            sensitivity_mult=cfg['mult'], 
            source_type=cfg['src']
        )
        
        # Recortar a la ventana
        res_window = df_res.loc[mask]
        signals = res_window[res_window['long_signal'] | res_window['short_signal']]
        
        if signals.empty:
            print("  -> SIN SEÑALES (Posible solución si eran falsas alarmas)")
        else:
            for idx, row in signals.iterrows():
                t = row['datetime']
                typ = "LONG" if row['long_signal'] else "SHORT"
                print(f"  -> {t} : {typ}")
                
    print("\n--- Verificación de Integridad ---")
    print("¿Alguna de estas arregla el 25 Ene y mantiene el 28 Ene?")
    # Vamos a chequear las configs contra el 28 Ene (los 3 puntos OK)
    targets_28 = [
        ('2026-01-28 13:35:00', 'long_signal'),
        ('2026-01-28 14:10:00', 'short_signal'),
        ('2026-01-28 15:35:00', 'long_signal') # aprox aceptado
    ]
    
    for cfg in test_configs:
        print(f"\nVerificando Config L={cfg['len']} M={cfg['mult']} en 28 Ene:")
        df_res = calculate_nextwave_signals(df, cfg['len'], cfg['mult'], cfg['src'])
        
        hits = 0
        for t_date, t_type in targets_28:
            # Buscar coincidencia exacta o cercana
            start_search = pd.to_datetime(t_date) - pd.Timedelta(minutes=15)
            end_search = pd.to_datetime(t_date) + pd.Timedelta(minutes=15)
            
            mask_28 = (df_res['datetime'] >= start_search) & (df_res['datetime'] <= end_search)
            found = df_res.loc[mask_28 & df_res[t_type]]
            
            if not found.empty:
                print(f"  OK: {t_date} -> Encontrado {found.iloc[0]['datetime']}")
                hits += 1
            else:
                print(f"  FAIL: {t_date} -> No encontrada cerca")

if __name__ == "__main__":
    diagnose_failures()
