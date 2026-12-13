"""
X5_sampleo_config.py

Parámetros configurables del sampleo de X5 v4 (`scripts/X5V4_sampleo.py`, `[X5V4-A4]`). Se leen al llamar a `muestrear`:
cambiar un valor aquí cambia la siguiente iteración, sin tocar el código. Cambiarlos entre corridas mezcla iteraciones
con reglas distintas: `[X5V4-A5]` guarda `T` por iteración, y el resto queda en la versión del código y de este archivo.

Los ocho parámetros de primera categoría (C1) se sortean uniformes dentro de su rango (mínimo, máximo).
"""

# ─── Horizonte y puntos de la iteración ────────────────────────────────────────

T_DIAS = 365         # largo del futuro simulado, en días corridos (24 velas por día en BTCUSD)
MESES_PREVIOS = 2    # historia mínima antes del primer `t` (`t1 = t0 + MESES_PREVIOS`)
K_CONFIGS = 5        # configuraciones rápidas sorteadas sobre un mismo (`t`, `t2`, `N`, `η_t`)
CAPITAL = 3000.0     # USD con que parte cada cuenta

# ─── Rangos de los parámetros C1 ───────────────────────────────────────────────

# Rápidos (G_fast): los que cambian en C2 y que el simulador usa.
A_RANGO = (1.0, 20.0)             # USD a lotaje mínimo; piso 1 decidido en `[X5V4-A3b]`
FACTOR_B_RANGO = (0.2, 0.7)       # B = factor_B · A
PERDIDA_MAX_RANGO = (150.0, 400.0)  # USD por cada MIN_LOTAJES; `[X5V4-P3]` (antes 100 a 300)
TOPE_RANGO = (0.5, 4.0)           # fracción de la cuenta para el tope de OA; = NIVEL_RIESGO 0 a 100 de config.py (antes 0,5 a 3,0; en P3 0,5 a 1,0)
P_SIN_TOPE = 0.05                 # probabilidad de que una configuración no tenga tope (como X1 hoy); control (antes 1/3)

# Lentos (G_slow): N define cuántos soportes se sortean; K, N_EXP y LAMBDA actúan sobre la función objetivo de X0 y el
# sampleo no los usa (los soportes son al azar). Quedan declarados para `[X5V4-D4]`.
N_RANGO = (40, 180)               # enteros, ambos extremos incluidos
K_RANGO = (0.5, 2.0)              # del `X5_PARAM_RANGES` del X5 anterior (producción: 1)
N_EXP_RANGO = (0.5, 3.0)          # del `X5_PARAM_RANGES` del X5 anterior (producción: 1,3)
LAMBDA_RANGO = (1 / 1000, 1 / 2)  # PROVISORIO: el rango anterior (1/1000 a 1/50) no cubría la producción (1/5)

# ─── Rangos propios de otros activos (`[X5V4-F4a]`) ────────────────────────────

# Lo de arriba es BTCUSD. Aquí solo van las constantes que cambian en otro activo; el resto se hereda. Escala respecto de
# BTCUSD (mediana del valor del lote mínimo en los `t` sorteables: BTCUSD 630 USD, ETHUSD 227, TSLA 272):
#   pérdida máxima = BTCUSD × valor del lote × volatilidad anual relativa  (ETHUSD 0,36 × 1,33; TSLA 0,43 × 1,16)
#   A              = BTCUSD × valor del lote × rango mediano por minuto relativo  (ETHUSD 0,36 × 1,22; TSLA 0,43 × 1,68)
# El capital sigue en 3.000: X1 calcula el tope de cada activo contra el valor completo de la cuenta (`cupo_oa`).
# Detalle y margen de TSLA en `docs/context/decisiones.md` (2026-12-12).
POR_ACTIVO = {
    'ETHUSD': {'A_RANGO': (0.45, 9.0), 'PERDIDA_MAX_RANGO': (70.0, 190.0)},
    'TSLA': {'A_RANGO': (0.7, 14.5), 'PERDIDA_MAX_RANGO': (75.0, 200.0)},
}


def de_activo(activo: str) -> dict:
    """Las constantes de este archivo con los rangos propios de `activo` aplicados. Se lee al llamar, no al importar."""
    base = {k: v for k, v in globals().items() if k.isupper() and k != 'POR_ACTIVO'}
    return {**base, **POR_ACTIVO.get(activo, {})}
