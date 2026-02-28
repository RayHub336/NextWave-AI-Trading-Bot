import pandas as pd
import numpy as np
import math

def calculate_hma(series, length):
    """
    Calcula la Hull Moving Average (HMA).
    HMA = WMA(2 * WMA(n/2) - WMA(n), sqrt(n))
    """
    return series.rolling(window=length).apply(lambda x: weighted_average(x), raw=True)

def weighted_average(series):
    """Calcula el promedio ponderado (Weighted Moving Average) de una serie."""
    weights = np.arange(1, len(series) + 1)
    return np.dot(series, weights) / weights.sum()

def wma(series, length):
    """
    Weighted Moving Average vectorizada para Pandas.
    """
    weights = np.arange(1, length + 1)
    # Usamos rolling apply o una implementación más eficiente con convolución si fuera necesario, 
    # pero para simplicidad y alineación con pandas:
    def linear_weight(x):
        return np.dot(x, weights) / weights.sum()
    
    return series.rolling(window=length).apply(linear_weight, raw=True)

def hma_vectorized(series, length):
    """
    Implementación vectorizada y eficiente de HMA.
    Formula: HMA = WMA(2 * WMA(n/2) - WMA(n), sqrt(n))
    """
    # 1. WMA(n/2)
    half_length = int(length / 2)
    wma_half = wma(series, half_length)
    
    # 2. WMA(n)
    wma_full = wma(series, length)
    
    # 3. 2 * WMA(n/2) - WMA(n)
    raw_hma = 2 * wma_half - wma_full
    
    # 4. WMA(sqrt(n)) del resultado anterior
    sqrt_length = int(math.sqrt(length))
    final_hma = wma(raw_hma, sqrt_length)
    
    return final_hma

def calculate_nextwave_signals(df, length, sensitivity_mult=1.0, source_type='close', offset=0):
    """
    Calcula los valores y señales de NextWave AI.
    
    Args:
        source_type: 'close', 'hl2', 'hlc3', 'ohlc4'
        offset: Desplazamiento de velas (+1 o -1)
    """
    # Copia para no modificar el original
    df = df.copy()
    
    # Seleccionar Fuente
    if source_type == 'close':
        src = df['close']
    elif source_type == 'hl2':
        src = (df['high'] + df['low']) / 2
    elif source_type == 'hlc3':
        src = (df['high'] + df['low'] + df['close']) / 3
    elif source_type == 'ohlc4':
        src = (df['open'] + df['high'] + df['low'] + df['close']) / 4
    else:
        src = df['close']
        
    # Aplicar Offset si es necesario (shift de la serie de entrada)
    if offset != 0:
        src = src.shift(offset)

    
    # Calcular HMA Lenta (Trend)
    df['hma_slow'] = hma_vectorized(src, length)
    
    # Calcular HMA Rápida (Fast)
    fast_length = int(round(length * sensitivity_mult))
    df['hma_fast'] = hma_vectorized(src, fast_length)
    
    # Determinar Tendencia Actual y Anterior
    trend = df['hma_fast'] > df['hma_slow']
    trend_prev = df['hma_fast'].shift(1) > df['hma_slow'].shift(1)
    
    # LONG: La tendencia pasa de ser bajista a ser alcista
    df['long_signal'] = trend & (~trend_prev) & df['hma_fast'].notna() & df['hma_fast'].shift(1).notna()
    
    # SHORT: La tendencia pasa de ser alcista a ser bajista
    df['short_signal'] = (~trend) & trend_prev & df['hma_fast'].notna() & df['hma_fast'].shift(1).notna()
    
    return df

if __name__ == "__main__":
    # Test simple
    dates = pd.date_range(start='2024-01-01', periods=100, freq='h')
    data = {'close': np.random.rand(100) * 100}
    df_test = pd.DataFrame(data, index=dates)
    
    result = calculate_nextwave_signals(df_test, length=14)
    print(result[['close', 'hma_slow', 'hma_fast', 'long_signal', 'short_signal']].tail(10))
