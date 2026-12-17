# X5V4-P5 — Demo: qué mirar y cuándo subir el tope (BTCUSD)

Se aplica después de `[X5V4-P2w]` (X1 con tope probado en demo). Las cifras vienen de `X5/verificaciones_v4/P3_resultados.md`. **Los umbrales de este archivo son propuesta de Claude, pendientes de tu aprobación** (marcados con "propuesta").

## Cada semana

Corres X1 como siempre con `python scripts/X1_demo.py correr` (es `X1_trading.py` sin cambios, contra tu MT5 de Exness en demo, más el registro). Con X1 corriendo, el registro es automático:

- cada minuto anota equity, balance, OA y cupo en `resources/x1/logs/equity_demo.csv` (suma de los activos y, desde el 2026-12-17, la columna `por_activo` con las OA y el cupo de cada uno);
- cada 7 días arma solo `resources/x1/entrega/demo_p5_*.zip` con todo, incluido `chequeo.txt` con el veredicto (SUBIR, ESPERAR, BAJAR o TECHO) calculado con los criterios de abajo;
- registra cada cambio de `NIVEL_RIESGO` con su fecha (se detecta al reiniciar X1 con `correr`) y fija el capital de referencia con la primera muestra. Para partir `[P5]` de cero se borra `resources/x1/logs/p5_estado.json`.

Cada vez que sale el zip, la consola muestra el veredicto en una línea `[X1_demo] Veredicto: ...`. No hay carpeta sincronizada: el zip se pasa a mano, solo cuando el veredicto sea SUBIR o BAJAR, haya errores, o una vez al mes. También puedes sacarlo cuando quieras con `python scripts/X1_demo.py empaquetar`. Se mira:

| Qué | De dónde sale | Para qué |
|---|---|---|
| Valor de la cuenta (equity) al cierre de la semana y su mínimo | `equity_demo.csv` (cada minuto) | ver cuánto se acercó al colchón |
| OA contra el cupo de cada activo (promedio y máximo de la semana) | `equity_demo.csv`, columna `por_activo` | ver si el tope actúa; si ningún activo llena su cupo, ese paso no se probó |
| Veces que el cupo se llenó y OE eliminadas por eso | `equity_demo.csv` y líneas `tope de OA (n OA, cupo c)` de la consola | ídem |
| Errores nuevos | `errores.log`, avisos `[X1] Error` | X1 sano |
| Ganancia de la semana (cerrado + flotante) | deals y estado de la cuenta | referencia, no decide |

El **colchón** es la mitad del capital. Capital de referencia (propuesta): el equity del día en que parte `[P5]`, fijo durante todo el proceso.

## Pasos de `NIVEL_RIESGO` (propuesta)

Se cambia en `scripts/config.py` de Windows (sin commitear), se reinicia X1 con `correr` y se anota la fecha del cambio. El cupo sale de `floor(tope × equity / pérdida máxima)`; la columna muestra el cupo con equity 3.000 y pérdida máxima 250.

| Paso | `NIVEL_RIESGO` | Tope | Cupo (equity 3.000) | Zona | Quema simulada |
|---|---|---|---|---|---|
| 1 (parte aquí) | 10 | 0,85 | 10 | verde | 0 % |
| 2 | 14 | 0,99 | 11 | verde (techo) | 0 % |
| 3 | 18 | 1,13 | 13 | amarilla | ~1 a 7 % |
| 4 | 21 | 1,235 | 14 | amarilla (techo demo) | ~7 % |

Techo: **21 en demo** (fin de la zona amarilla; el 22 en adelante es roja, el 26 quema 16 % en su tramo), **14 en cuenta real** (lo último sin quema en la simulación). La decisión de pasar a real es tuya.

Zonas rehechas el 2026-12-10 con N de 160 a 180 soportes (el robot usa 180; `P7_resultados.md`): antes el techo de demo era 26 y la amarilla llegaba al nivel 28 (con N de 40 a 180). Con 160 a 180 la casi quema del verde es 13 a 31 % (antes 13 a 24 %): en el nivel 10, la cuenta baja de la mitad del capital en 1 de cada 4 años simulados. Eso es lo que dispara el veredicto BAJAR, así que puede aparecer sin que algo esté roto.

## Cuándo subir un paso

Se sube solo si las **4 semanas seguidas** en el paso actual cumplen todo:

1. El equity nunca bajó de 60 % del capital de referencia (propuesta; el colchón es 50 %).
2. El cupo de al menos un activo se llenó una vez y se liberó después, cada activo contra su propio cupo (si no, el tope no se probó: se espera otras 4 semanas).
3. Sin errores nuevos en `errores.log`.

## Cuándo no subir, o bajar

- Equity mínimo entre 50 % y 60 % del capital de referencia: **se queda** en el paso y se reinicia el conteo de 4 semanas.
- Equity bajó de 50 % del capital de referencia: **baja al paso 1** (`NIVEL_RIESGO` = 10) y se revisa con Claude antes de seguir.
- Errores de X1 o OA sobre el cupo sin que haya habido un salto de precio: se detiene y se avisa a Claude.

## Qué no prueba este proceso

Cuatro semanas por paso no detectan una quema de 1 a 7 % anual (`P7_resultados.md`), y la demo no tiene costo real. Subir pasos sin problemas en demo **no** prueba que el nivel sea seguro en real; por eso el techo de real queda en 14. Con una sola cuenta y un solo año de mercado, la zona amarilla se usa para ver el comportamiento, no para validar la quema.
