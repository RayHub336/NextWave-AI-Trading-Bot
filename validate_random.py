import pandas as pd
import random
from data_loader import fetch_data
from indicators import calculate_nextwave_signals

def validate_random(symbol='ETH/USDT', timeframe='5m', limit=5000):
    print(f"--- Generando Señales Aleatorias para Validación ---")
    print(f"Config: {symbol} {timeframe} | Source=HLC3, Len=29, Mult=0.9")
    
    # 1. Obtener más historia
    df = fetch_data(symbol, timeframe, limit)
    
    if df.empty:
        print("Error obteniendo datos.")
        return

    # 2. Calcular señales (Configuración Ganadora)
    df_res = calculate_nextwave_signals(
        df, 
        length=29, 
        sensitivity_mult=0.9, 
        source_type='hlc3', 
        offset=0
    )
    
    # 3. Filtrar señales
    signals = df_res[df_res['long_signal'] | df_res['short_signal']]
    
    print(f"Total señales encontradas en {limit} velas: {len(signals)}")
    
    if len(signals) < 30:
        print("Pocas señales para aleatorizar, mostrando todas:")
        sample = signals
    else:
        # Selección aleatoria de 20 señales
        print("Seleccionando 20 señales al azar del historial...")
        sample = signals.sample(20).sort_index()
        
    print("\n--- MUESTRA DE SEÑALES PARA VALIDAR ---")
    print("(Busca estas fechas en tu gráfico)")
    
    for idx, row in sample.iterrows():
        ts = row['datetime']
        sig = "LONG 🟢" if row['long_signal'] else "SHORT 🔴"
        price = row['close']
        print(f"fecha: {ts} | {sig} | precio_cierre: {price:.2f}")

if __name__ == "__main__":
    validate_random()
