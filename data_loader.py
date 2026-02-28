import ccxt
import pandas as pd
from datetime import datetime
import time

def fetch_data(symbol='SOL/USDT', timeframe='5m', limit=500):
    """
    Descarga datos OHLCV de OKX.
    
    Args:
        symbol (str): Par de trading, ej. 'SOL/USDT'.
        timeframe (str): Intervalo, ej. '1m', '5m', '15m', '1h'.
        limit (int): Número de velas a descargar.
    
    Returns:
        pd.DataFrame: DataFrame con columnas ['timestamp', 'open', 'high', 'low', 'close', 'volume']
    """
    print(f"Descargando {limit} velas de {symbol} en {timeframe} desde OKX...")
    exchange = ccxt.okx({
        'enableRateLimit': True,
    })
    
    try:
        # Descargar datos
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        
        # Convertir a DataFrame
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        
        # Formatear timestamp
        df['datetime'] = pd.to_datetime(df['timestamp'], unit='ms')
        
        print(f"Descarga completada. {len(df)} registros obtenidos.")
        print(f"Desde: {df['datetime'].iloc[0]} Hasta: {df['datetime'].iloc[-1]}")
        return df
        
    except Exception as e:
        print(f"Error descargando datos: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    # Prueba rápida
    df = fetch_data(limit=100)
    print(df.tail())

