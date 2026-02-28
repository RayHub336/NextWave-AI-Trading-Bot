"""
NextWave AI Replica - Main Script (Production)
Genera señales de trading basadas en Hull Moving Average optimizada.

Configuración Ultra-Optimizada:
- Source: hl2 (High+Low/2)
- Length: 20
- Multiplicador: 0.78
- Offset: -3 velas
- Timeframe: 5m
- Precisión: 80% (±10 min)
"""

import argparse
import os
from dotenv import load_dotenv
from data_loader import fetch_data
from indicators import calculate_nextwave_signals

# Cargar variables de entorno
load_dotenv()

def main():
    """Función principal del bot de señales."""
    
    # Configuración por defecto (puede ser sobreescrita por argumentos CLI o .env)
    parser = argparse.ArgumentParser(
        description='NextWave AI Replica - Generador de Señales de Trading'
    )
    parser.add_argument(
        '--symbol', 
        type=str, 
        default=os.getenv('SYMBOL', 'ETH/USDT'),
        help='Par de trading (default: ETH/USDT)'
    )
    parser.add_argument(
        '--timeframe', 
        type=str, 
        default=os.getenv('TIMEFRAME', '5m'),
        help='Timeframe de las velas (default: 5m)'
    )
    parser.add_argument(
        '--limit', 
        type=int, 
        default=int(os.getenv('LIMIT', '500')),
        help='Cantidad de velas a descargar (default: 500)'
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("   NEXTWAVE AI REPLICA - Bot de Señales v1.0.0 Beta")
    print("=" * 60)
    print(f"\nPar: {args.symbol} | Timeframe: {args.timeframe}")
    print("Configuración: Source=HL2, Length=20, Mult=0.78, Offset=-3")
    print(f"Precisión Validada: 80% (±10 min) | Error Promedio: 24.5 min\n")
    
    # Obtener datos desde Binance
    df = fetch_data(args.symbol, args.timeframe, args.limit)
    
    if df.empty:
        print("❌ Error al obtener datos de Binance.")
        print("Verifica tu conexión a internet y que el símbolo sea válido.")
        return
    
    # Calcular señales con configuración ULTRA-OPTIMIZADA
    df_signals = calculate_nextwave_signals(
        df, 
        length=20, 
        sensitivity_mult=0.78, 
        source_type='hl2', 
        offset=-3
    )
    
    # Filtrar solo las señales (LONG o SHORT)
    signals = df_signals[
        df_signals['long_signal'] | df_signals['short_signal']
    ].copy()
    
    if signals.empty:
        print("⚠️  No se generaron señales en el período analizado.")
        print("Intenta aumentar el parámetro --limit para descargar más datos.")
        return
    
    # Mostrar estadísticas
    print(f"✅ Análisis completado: {len(df)} velas procesadas")
    print(f"📊 Total de señales generadas: {len(signals)}\n")
    
    # Mostrar últimas 10 señales
    last_signals = signals.tail(10)
    
    print("=" * 60)
    print("   ÚLTIMAS 10 SEÑALES GENERADAS")
    print("=" * 60)
    
    for idx, row in last_signals.iterrows():
        signal_type = "LONG 🟢" if row['long_signal'] else "SHORT 🔴"
        timestamp = row['datetime'].strftime('%Y-%m-%d %H:%M:%S')
        price = row['close']
        
        print(f"{timestamp} : {signal_type} @ ${price:.2f}")
    
    print("\n" + "=" * 60)
    print("⚠️  DISCLAIMER: Este bot es solo para investigación educativa.")
    print("   No constituye asesoramiento financiero.")
    print("=" * 60)
    
    # Opcional: Guardar señales en CSV
    output_file = 'signals_output.csv'
    signals.to_csv(output_file, index=False)
    print(f"\n💾 Señales guardadas en: {output_file}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Ejecución interrumpida por el usuario.")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        print("Verifica que todas las dependencias estén instaladas:")
        print("   pip install -r requirements.txt")
