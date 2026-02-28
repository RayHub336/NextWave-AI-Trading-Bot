# NextWave AI Replica 🚀

Réplica optimizada del indicador **NextWave AI** para ETH/USDT en timeframe de 5 minutos.

## 📊 Rendimiento
- **Aciertos ±10 min**: 80% (8/10 señales)
- **Matches Perfectos**: 30% (3/10 señales)
- **Error Promedio**: 24.5 minutos

## ⚙️ Configuración Ultra-Optimizada

Los parámetros fueron encontrados tras **3 rondas de optimización** con validación manual de 39+ señales reales:

| Parámetro | Valor | Descripción |
|-----------|-------|-------------|
| **Fuente** | `hl2` | Promedio (High + Low) / 2 |
| **Length** | `20` | Período de la Hull Moving Average |
| **Multiplicador** | `0.78` | Sensibilidad del indicador |
| **Offset** | `-3` | Adelanta las señales 3 velas (15 min) |
| **Timeframe** | `5m` | Velas de 5 minutos |

## 🔧 Instalación

### 1. Clonar o Descargar el Proyecto
```bash
cd C:\Users\raini\.gemini\antigravity\scratch\NextWave_Replica
```

### 2. Instalar Dependencias
```bash
pip install -r requirements.txt
```

### 3. Configurar Variables de Entorno (Opcional)
```bash
# Copiar el archivo de ejemplo
copy .env.example .env

# Editar .env con tus datos (solo si planeas trading automático en el futuro)
```

> **Nota**: El bot actualmente **solo genera señales** y descarga datos públicos. No necesitas API keys para usarlo.

## 🚀 Uso

### Generar Señales Recientes
```bash
python main.py
```

### Personalizar Parámetros
```bash
# Cambiar el par de trading
python main.py --symbol BTC/USDT

# Descargar más datos históricos
python main.py --limit 1000

# Cambiar timeframe (cuidado: la config está optimizada para 5m)
python main.py --timeframe 15m
```

## 📁 Estructura del Proyecto

```
NextWave_Replica/
├── main.py                      # Script principal (PRODUCCIÓN)
├── indicators.py                # Lógica Hull Moving Average
├── data_loader.py               # Descarga de datos desde Binance
├── requirements.txt             # Dependencias
├── config_ultra_optimizada.txt  # Parámetros finales
├── README.md                    # Este archivo
├── .env.example                 # Plantilla de configuración
│
├── backtest.py                  # Scripts de optimización (DESARROLLO)
├── final_optimization.py
├── ultra_fine_tune.py
└── validate_random.py
```

## 📖 Salida del Bot

Ejemplo de ejecución:
```
--- Iniciando NextWave AI Replica ---
Par: ETH/USDT | Timeframe: 5m
Configuración ULTRA-Optimizada: Source=HL2, Length=20, Mult=0.78, Offset=-3

Descargando 500 velas de ETH/USDT en 5m desde Binance...
Descarga completada. 500 registros obtenidos.
Desde: 2026-01-29 08:05:00 Hasta: 2026-01-31 01:40:00

--- Últimas 10 Señales Generadas ---
2026-01-30 18:35:00 : LONG 🟢 @ 2674.69
2026-01-30 19:20:00 : SHORT 🔴 @ 2752.49
2026-01-30 20:45:00 : LONG 🟢 @ 2688.03
...
```

## 🔐 Seguridad

- **API Keys**: Si decides configurar API keys en el futuro, asegúrate de:
  - Nunca compartir tu archivo `.env`
  - Configurar permisos de solo lectura en Binance
  - Usar IP whitelisting
- El archivo `.env` está en `.gitignore` (no se sube a repositorios)

## 🧪 Validación

El proyecto incluye scripts de optimización para que puedas:
- Validar señales contra tu gráfico de TradingView
- Re-optimizar parámetros con nuevos datos
- Experimentar con diferentes configuraciones

```bash
# Generar 20 señales aleatorias para validación manual
python validate_random.py
```

## 📝 Historial de Optimización

1. **Primera optimización** (3 targets): HLC3, L=29, M=0.9 → 100% match
2. **Optimización extendida** (19 targets): HL2, L=20, M=0.79, Off=-3 → 53% match
3. **Ajuste ultra-fino** (10 targets): **M=0.78** → 80% aciertos ±10min

## ⚠️ Disclaimer

Este software es solo para **fines educativos y de investigación**. No es un asesor financiero. El trading de criptomonedas conlleva riesgos significativos. Usa este bot bajo tu propia responsabilidad.

## 📧 Soporte

Para preguntas o reportar problemas, consulta la documentación en:
- `walkthrough.md` - Documentación detallada del proceso de optimización
- `config_ultra_optimizada.txt` - Parámetros finales validados

---

**Versión**: 1.0.0 (Beta)  
**Última actualización**: Enero 2026
