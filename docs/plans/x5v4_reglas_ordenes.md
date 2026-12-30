# X5 v4 — Reglas de órdenes (lo que X1 hace hoy)

`[X5V4-A1]` · 2026-11-29 · **Aprobado por Mauricio.** Código: `scripts/reglas_ordenes.py`. Pruebas: `tests/`
(`conda run -n revenAI python -m pytest tests -q`). X1 todavía no usa la receta (`[X5V4-F1]`).

Estados de un soporte: O0 (sin orden) → OE (orden en espera) → OA (orden abierta) → OC (orden cerrada). Tras OC, el soporte
vuelve a O0.

## Ejemplo base

BTCUSD, `A` = 3, `B` = 1,5, pérdida máxima 200 USD, lote 0,01, spread 0. En precio: `A` = 300, `B` = 150,
pérdida máxima = 20.000. Soporte en 60.000.

## Reglas

1. **O0 → OE.** Cuando el precio está 300 o más sobre el soporte. Con 60.299 sigue O0; con 60.300 pasa a OE. Se mira en
   todo momento. Una OE no vuelve a O0 porque el precio se acerque o se aleje. (`crear_ordenes_espera`, `_distancia_ok`)
2. **Un soporte tiene un solo estado.** Mientras es OA no hay OE en ese soporte, aunque el trailing stop ya esté activo.
   Al pasar a OC vuelve a O0 y rige la regla 1: si la OA cierra por trailing stop en 60.150, pasa a OE cuando el precio
   llegue a 60.300; si cierra en 60.400, pasa a OE de inmediato.
3. **Trailing stop de una OA.** La OA nace sin stop. Cuando el precio llega a precio de compra + 300, el stop queda en
   precio − 150 (60.150). Después solo sube: con 60.500 pasa a 60.350; si baja a 60.400 sigue en 60.350. Al tocarlo,
   OA → OC. (`trailing_stop`)
4. **Pérdida máxima.** OA → OC a mercado si la pérdida es **mayor** que 200 USD (precio bajo 40.000; en 40.000 exacto no).
   Con lote 0,02 el límite es 400 USD. (`controlar_perdida_max`)
5. **Reemplazo (cambian los soportes).** Actúa si alguna OE está en un soporte que salió de la lista (OE saliente).
   - Umbral = punto medio entre el precio y la OE saliente más alta.
   - Los soportes nuevos bajo el umbral pasan a OE **aunque estén a menos de 300** (precio 50.000, OE saliente 49.900,
     soporte nuevo 49.940: pasa a OE).
   - Si al menos uno queda bajo el umbral, se cancelan todas las OE salientes. Los nuevos sobre el umbral siguen la regla 1.
   - Si ninguno queda bajo el umbral, **no se toca nada**: las OE salientes siguen (y pueden pasar a OA) y ningún O0 pasa
     a OE. Ejemplo: OE saliente 49.000, soporte nuevo 49.600, precio 50.000: nada; recién cambia sobre 50.200.
   - Si no hay soportes nuevos, solo se cancelan las OE salientes.
   - Las OA en soportes que salieron no se tocan. (`reemplazar_ordenes_espera`)
6. **Pausa por trailing stop.** Si alguna OA con trailing stop, de cualquier activo, tiene el precio más de 75 (`B`/2)
   sobre su stop, no hay reemplazo ni poda. Si además hay OE salientes, ningún O0 pasa a OE. (loop principal)
7. **Poda.** Si hay más OE que `N`, se cancelan las más bajas. Con la lista consistente casi no actúa.
8. **Identidad del soporte.** Redondeado a 2 decimales, sin repetidos. OE y OA se reconocen por ese valor exacto:
   60.000,00 y 60.000,37 son distintos (pueden quedar dos OA casi pegadas).
9. **Mercado cerrado.** No hay O0 → OE, ni cancelaciones, ni trailing stop.

Orden dentro de cada ciclo, por activo: reemplazo (u O0 → OE y poda), trailing stop, pérdida máxima.

Una OE solo sale sin pasar a OA por: reemplazo (5), poda (7), límite de órdenes de la cuenta, tope de posiciones o porque
el bróker la elimina.

## Tope de posiciones — aprobado; X1 lo aplica desde `[X5V4-P2]` (rama `x5v4-p2-tope-oa`, unida a `master` el 2026-12-07)

Definición: cupo = parte entera de (fracción × valor de la cuenta / pérdida máxima, escalada por lote). Con las OA en
el cupo se cancelan todas las OE y ningún O0 pasa a OE; no cierra OA.

Desde `[X5V5-W5]` (2026-12-30) las OE del activo no pasan de (cupo − OA): quedan las más cercanas al precio y una más
cercana desplaza a la más lejana, también en pausa. Así, aunque entren todas juntas, las OA no superan el cupo. Solo
quedan sobre el cupo si el cupo baja (cae el valor de la cuenta o sube `PERDIDA_MAX`).

En X1: `cupo_de_valor` (`scripts/X1_trading.py`) usa `cupo_oa`, `TOPE_OA_FRACCION` de `config.py` (`None` lo apaga), el
`equity` de la cuenta y `PERDIDA_MAX`/`LOTAJES` del activo. Se mira por activo, antes que el reemplazo y la promoción de O0 a
OE, también en pausa. Con varios activos cada uno usa toda la cuenta: el riesgo total es la suma de sus cupos (la demo parte
solo con BTCUSD).

**Qué mirar en demo** (`[X5V4-P2]`, sigue en `[X5V4-P5]`):
- Cada 5000 s X1 imprime `Tope de OA ... OA/cupo; equity ...`: las OA deben quedar en el cupo o por encima solo tras un salto.
- Al llegar al cupo aparece `tope de OA (n OA, cupo c) — k OE eliminadas`; con el cupo lleno no debe haber OE nuevas en ese activo.
- Al cerrar una OA el cupo se libera y las OE vuelven a ponerse por la regla 1 (con un ciclo de retraso si el cierre fue por
  pérdida máxima).
- `PERDIDA_MAX` de BTCUSD pasó de 200 a 250: el cupo baja con ella (con equity 3.000 y tope 0,85: 10 OA con el lote mínimo).
- Si `account_info` falla, X1 salta ese activo ese ciclo y lo avisa; no pone ni cancela nada.

## Límite de órdenes de la cuenta

**Criterio de Mauricio:** salen siempre las OE más lejanas del precio (las más bajas).

**Lo que X1 hace hoy:** al chocar con el límite cancela la OE más lejana (de cualquier activo con mercado abierto, medida en
USD al lote de la posición) y pone la nueva **aunque la nueva esté todavía más lejos**. La cancelada espera 300 s.
Comprobado con límite 5, precio 60.000 y soportes cada 1.000 entre 59.000 y 50.000: quedan OE en 59.000, 58.000, 57.000,
56.000 y 50.000 (no en 55.000); cada 5 minutos la última alterna entre 51.000 y 50.000. (`liberar_orden_lejana`,
`_ejecutar_con_liberacion`)

**Aprobado:** la receta no cancela una OE para poner otra más baja (`oe_a_liberar`); entre activos, "más lejana" se mide en
USD. X1 quedó corregido en `[X5V4-F5]` (probado en la demo de Windows el 2026-12-07, límite de 1024): `liberar_orden_lejana` usa `oe_a_liberar` con la distancia de la OE nueva; con el mismo ejemplo quedan OE en 59.000 a 55.000 (`tests/test_x1_limite_ordenes.py`). El número del límite no está en el repositorio: hasta tenerlo, el simulador no lo aplica.

## Fuera de la receta (bróker u operación)

Spread, rechazos y reintentos, OE que el bróker elimina con la sesión cerrada, margen.

## Dónde X4 difiere hoy

| Regla | X1 | X4 |
|---|---|---|
| 1 | al instante | mira el cierre de la hora o del minuto |
| 2 | sin OE mientras es OA | pone una OE al activar el trailing stop |
| 4 | límite escalado por lote | sin escalar (igual con multiplicador 1) |
| 5 | puede dejar OE salientes vivas | las cancela siempre de inmediato |
| 6 y 7 | existen | no existen |
| tope | decide antes de cerrar por pérdida máxima: el cupo se libera un ciclo después | cierra y decide en el mismo instante |
| 8 | 2 decimales | decimales completos |
| margen | no lo mira | borra OE si falta margen |

Con soportes fijos durante `T` (el recolector), las reglas 5, 6 y 7 nunca actúan: importan para X4 con recálculo y para la
prueba contra X1.

## Comprobación

El loop principal real de X1 corre sobre un MetaTrader5 simulado (`tests/mt5_simulado.py`) y un loop que decide solo con la
receta debe enviar lo mismo: 40 escenarios al azar de 400 ciclos, la mitad con dos activos. Cubre las reglas 1 a 8. La regla
9 (mercado cerrado) y el rechazo por límite de órdenes quedan fuera de esa comparación.

Falla confirmada (`[X5V4-F2]`): al cerrar por pérdida máxima, `cerrar_posicion` vende el lote de `config.py`; una OA de 0,02
con config 0,01 queda a medias. La receta cierra la OA completa.

## Decidido

- Reglas 5 y 6: se copia lo que hace el código; X1 no se toca.
- Límite de órdenes: salen las OE más lejanas; la corrección en X1 va aparte.
- Tope de posiciones: definición de X4.
