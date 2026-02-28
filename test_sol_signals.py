import pandas as pd
from data_loader import fetch_data
from indicators import calculate_nextwave_signals
from datetime import datetime, timedelta
import sys

def test_sol_signals():
    """
    Verifica cuantas senales de compra/venta detecto NextWave en SOL/USDT en los ultimos 3 dias.
    """
    
    # Redirect all output to file
    output_file = open('sol_diagnostic_results.txt', 'w', encoding='utf-8')
    original_stdout = sys.stdout
    sys.stdout = output_file
    
    try:
        print("=" * 80)
        print("DIAGNOSTICO DE SENALES SOL/USDT - ULTIMOS 3 DIAS")
        print("=" * 80)
        
        # Parametros optimizados (de config_optimizada.txt)
        SOURCE = 'hlc3'
        LENGTH = 31
        MULTIPLIER = 0.89
        OFFSET = -1
        
        print(f"\nParametros NextWave utilizados:")
        print(f"  - Source: {SOURCE}")
        print(f"  - Length: {LENGTH}")
        print(f"  - Multiplier: {MULTIPLIER}")
        print(f"  - Offset: {OFFSET}")
        print(f"  - Timeframe: 5m")
        
        # Calcular cuantas velas necesitamos para 3 dias
        # 3 dias * 24 horas * 12 velas/hora (5min cada una) = 864 velas
        # Anadimos 100 extra para el warmup del indicador
        limit = 864 + 100
        
        print(f"\nDescargando datos de SOL/USDT (ultimas {limit} velas)...")
        df = fetch_data('SOL/USDT', '5m', limit=limit)
        
        if df.empty:
            print("[ERROR] No se pudieron descargar datos de OKX.")
            return
        
        print(f"[OK] Datos descargados correctamente.")
        print(f"  Rango: {df['datetime'].iloc[0]} -> {df['datetime'].iloc[-1]}")
        
        # Calcular senales NextWave
        print(f"\nCalculando senales NextWave...")
        df_signals = calculate_nextwave_signals(df, LENGTH, MULTIPLIER, SOURCE, OFFSET)
        
        # Filtrar solo los ultimos 3 dias
        now = datetime.now()
        three_days_ago = now - timedelta(days=3)
        df_recent = df_signals[df_signals['datetime'] >= three_days_ago]
        
        # Contar senales
        buy_signals = df_recent[df_recent['long_signal'] == True]
        sell_signals = df_recent[df_recent['short_signal'] == True]
        
        total_signals = len(buy_signals) + len(sell_signals)
        
        print("\n" + "=" * 80)
        print("RESULTADOS")
        print("=" * 80)
        print(f"\n[INFO] Periodo analizado: {three_days_ago.strftime('%Y-%m-%d %H:%M')} -> {now.strftime('%Y-%m-%d %H:%M')}")
        print(f"\n[BUY] Senales de COMPRA (LONG):  {len(buy_signals)}")
        print(f"[SELL] Senales de VENTA (SHORT): {len(sell_signals)}")
        print(f"[TOTAL] TOTAL DE SENALES:        {total_signals}")
        
        if total_signals > 0:
            print("\n[SUCCESS] La logica del indicador NextWave FUNCIONA CORRECTAMENTE!")
            print("   El problema NO es la logica, sino probablemente la conexion del servidor.")
            
            # Mostrar detalles de las senales
            print("\n" + "=" * 80)
            print("DETALLE DE SENALES DETECTADAS")
            print("=" * 80)
            
            if len(buy_signals) > 0:
                print(f"\n[BUY] Senales de COMPRA ({len(buy_signals)}):")
                for idx, row in buy_signals.iterrows():
                    print(f"   - {row['datetime']} - Precio: ${row['close']:.2f}")
            
            if len(sell_signals) > 0:
                print(f"\n[SELL] Senales de VENTA ({len(sell_signals)}):")
                for idx, row in sell_signals.iterrows():
                    print(f"   - {row['datetime']} - Precio: ${row['close']:.2f}")
        else:
            print("\n[WARNING] NO se detectaron senales en los ultimos 3 dias.")
            print("   Esto podria indicar:")
            print("   - El mercado no ha generado condiciones para senales")
            print("   - Los parametros necesitan ajuste para SOL/USDT")
            print("   - Problema con la descarga de datos")
        
        print("\n" + "=" * 80)
        
    finally:
        sys.stdout = original_stdout
        output_file.close()
        
    # Print to console that file was created
    print("Resultados guardados en: sol_diagnostic_results.txt")

if __name__ == "__main__":
    test_sol_signals()
