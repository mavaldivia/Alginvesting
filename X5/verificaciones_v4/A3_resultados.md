# [X5V4-A3] ¿El simulador es correcto? — resultados (2026-11-30)

BTCUSD. (a): `tests/test_x4_v4_contra_x1.py`. (b) a (e): `8_a3_simulador.py`; CSV en `resources/x5/v4_a3/`.

**Minutos del simulador (decidido por Mauricio, aplicado):** los reales de esa hora si `Data_minuto` tiene al menos 55;
si no, una hora real al azar entre las 30 más parecidas en forma (cuerpo y apertura dentro del rango) y tamaño. En los
dos casos ajustados al OHLC de la vela H1. Antes: 60 minutos cualesquiera (X4 sigue así).

| | Prueba | Resultado con los minutos nuevos |
|---|---|---|
| (a) | Mismas órdenes que X1 | Sin diferencias: 40 escenarios de 400 ciclos (1.048 OE, 717 compras, 471 stops tocados, 190 cierres por pérdida máxima). 4 errores puestos a propósito fueron detectados. |
| (b) | Atajo contra minutos siempre | 400 configuraciones al azar (271 con tope), 260.545 velas sin minutos: **1 distinta**; 1 mes cambia en 0,01 USD. |
| (c) | N soportes = suma de cada uno | Piloto: idéntico en los 4 meses. 40 configuraciones al azar (6.694 compras): 2 soportes distintos, ambos en saltos de 2 o más OE (0,12 USD). |
| (d) | 4 meses del piloto | Cada diferencia explicada (tabla abajo). |
| (e) | Cómo recorrer cada minuto | **Pendiente de decidir.** |

(a) se probó con velas de un solo precio y un bróker que llena los saltos como el simulador: compara las decisiones, no
el recorrido dentro de la vela.

## (d) De X4 al simulador (USD, cada fila agrega un cambio a la anterior)

| Cambio | 2022-06 | 2023-10 | 2025-02 | 2025-06 |
|---|---|---|---|---|
| Piloto publicado (soportes nuevos cada semana) | -2.991 | 400 | 931 | 1.335 |
| X4 con los soportes del día 1 fijos | -3.001 | 391 | 1.026 | 1.232 |
| Sin stop-out ni freno por margen | -3.387 | 391 | 1.026 | 1.232 |
| Minutos siempre, en vez del atajo de X4 | -3.385 | 574 | 1.029 | 1.251 |
| 2 decimales y pérdida máxima solo sin stop | -3.385 | 574 | 1.029 | 1.251 |
| Sin OE mientras es OA | -2.057 | 436 | 816 | 944 |
| Una OA por cada OE de un salto | -2.114 | 438 | 825 | 950 |
| O0→OE al instante (con el máximo, no el cierre) | -2.769 | 554 | 1.065 | 1.264 |
| **Minutos reales o de hora parecida = `X4_v4`** | **-2.910** | **337** | **-1.565** | **573** |

Controles: el piloto publicado se reproduce idéntico; una copia de X4 hecha sobre el simulador da lo mismo que X4
(diferencia de redondeo, mismas operaciones cerradas); la última fila coincide exacto con `X4_v4`, con y sin atajo. El
orden de las filas cambia cuánto se atribuye a cada una.

## Por qué se cambiaron los minutos

Julio a octubre de 2026, los únicos meses con minutos reales para comparar. Suma de 4 meses y 2 juegos de 180 soportes.
La referencia es "minutos reales recorridos por dirección"; las demás columnas son veces esa cifra. "Hora parecida" se
midió quitando de la bolsa los minutos del mes que se simula.

| `A` | Referencia (USD) | Reales, hoy | Al azar, hoy | Al azar, dirección | Hora parecida, hoy | Hora parecida, dirección |
|---|---|---|---|---|---|---|
| 1 | 8.169 | 1,5 | **5,5** | 4,2 | 1,8 | 1,3 |
| 3 | 3.627 | 0,9 | **4,9** | 4,8 | 1,2 | 1,5 |
| 10 | 5.803 | 1,0 | 1,0 | 1,0 | 0,8 | 0,8 |

- Parecida solo en forma queda a medias (1,7 veces en total). Sin minutos (solo la vela H1 por dirección): 1,7 veces.
- En los datos reales las horas grandes son más direccionales; 60 minutos cualesquiera se mueven igual en todas.
  Recorrido dentro de la hora en rangos de la hora (agosto 2026, mediana): horas de 105 / 203 / 355 / 637 USD → real
  4,50 / 3,87 / 3,73 / 3,29; al azar 4,53 / 4,45 / 4,49 / 4,59.
- Además, 60 minutos cualesquiera podían cruzar un hueco de datos (0,71 % de los casos, dejaba saltos falsos) y su
  último cierre quedaba forzado fuera del rango (87 % de los casos).

**Alcance.** Solo BTCUSD y 4 meses; las horas sin minutos reales (2 a 12 %) se procesaron como una sola vela en la
referencia. Estos meses caen en el tramo que se propuso dejar intocable (desde abril de 2026): se usaron para medir el
simulador, no para elegir parámetros. La bolsa de horas parecidas tiene solo unos 5 meses (14 de junio a 3 de noviembre de
2026). X4 y el piloto siguen con 60 minutos al azar; el tamaño del efecto en X4 con soportes semanales no se midió.

## (e) Cómo recorrer cada minuto (pendiente)

**Hoy** el simulador aplica a todo minuto, suba o baje: compra las OE que toca el mínimo, sube el trailing stop con el
máximo y cierra si el mínimo toca ese stop. Con una OE en 60.000, `A` = 3 (300 en precio) y `B` = 1,5 (150): un minuto que
baja de 60.400 a 59.990 compra en 60.000 y vende en 60.250 con un máximo anterior a la compra. Uno que sube de 59.990 a
60.400 y cierra en 60.350 también vende en 60.250, aunque el precio no volvió a bajar hasta ahí.

**Por dirección:** si el minuto baja, apertura → máximo → mínimo → cierre; si sube, apertura → mínimo → máximo → cierre
(el camino más corto compatible con la vela). En los dos ejemplos queda la OA abierta.

Suma de los 4 meses del piloto con los minutos nuevos (USD y operaciones cerradas):

| `A` / `factor_B` | Hoy | Por dirección | Mínimo primero | Máximo primero |
|---|---|---|---|---|
| 1 / 0,2 | -2.452 (3.546) | -2.679 (2.561) | -1.493 (3.161) | -1.396 (3.123) |
| 3 / 0,5 | -3.565 (1.049) | -3.241 (868) | -2.972 (941) | -3.416 (936) |
| 10 / 0,5 | -3.641 (260) | -3.197 (250) | -3.192 (252) | -3.276 (254) |
| 20 / 0,7 | -2.686 (95) | -2.686 (95) | -2.686 (95) | -2.686 (95) |

**Los minutos reales no sirven para elegir entre las dos reglas.** Dentro de un minuto real tampoco se sabe el orden: con
`A` = 1, los mismos minutos reales dan 1,5 veces más con la regla de hoy que por dirección. Cada regla contra su propia
versión con minutos reales tiene casi el mismo error (hoy 206 USD, dirección 198). La cifra anterior (200 contra 368)
salía de usar "reales por dirección" como referencia para las dos.
