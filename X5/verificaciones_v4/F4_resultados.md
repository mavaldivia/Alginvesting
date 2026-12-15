# `[X5V4-F4]` Otros activos: con qué tope partir en la demo (2026-12-14)

Por ahora está solo TSLA. ETHUSD se agrega cuando termine su recolección.

## Qué quiero saber

Con qué `NIVEL_RIESGO` sumar TSLA a la demo. Es la misma función biobjetivo de `[X5V4-P4]`:

- **Quema**: % de cuentas que se quemaron en los 365 días.
- **Casi quema**: % de cuentas cuyo valor bajó en algún momento de la mitad del capital (bajo 1.500 de 3.000).
- **Ganancia**: cambio medio del valor de la cuenta a 365 días, en USD.

## Datos

- Recolección `TSLA_s0`: 25.000 iteraciones, 125.000 configuraciones. Control de calidad: 49 OK, 1 aviso (4.795 iteraciones con dos soportes en el mismo centavo), 0 fallas.
- Separación por `t`: 21.160 iteraciones de entrenamiento y 3.840 de examen final (15,4 %; en BTCUSD es 14,1 %).
- Todo lo de abajo sale solo del entrenamiento (105.800 configuraciones). El examen final no se abrió.

    caffeinate -i python X5/verificaciones_v4/14_biobjetivo.py --activo TSLA --solo-entrena

## Resultado

Con la pérdida máxima cerca de la que X1 usa hoy para TSLA (200; tramo 180 a 200):

| tope | casos | quema | casi quema | ganancia media | peor 10 % (CVaR) |
|---|---|---|---|---|---|
| 0,50 a 0,60 | 467 | 0 % | 4,9 % | +387 | −1.111 |
| 0,60 a 0,675 | 360 | 0 % | 9,7 % | +359 | −1.219 |
| 0,675 a 0,75 | 339 | 0,3 % | 18,3 % | +383 | −1.425 |
| 0,75 a 0,85 | 454 | 0,2 % | 22,9 % | +472 | −1.627 |
| 0,85 a 1,00 | 669 | 2,1 % | 28,4 % | +523 | −2.009 |

- Subir el tope de 0,55 a 0,93 agrega unos 135 USD al año y lleva la casi quema de 5 % a 28 %. En BTCUSD la ganancia subía más (de +708 a +969) y sin ninguna quema.
- En TSLA ya hay quemas bajo tope 1,0. Calza con lo que se vio del margen en `[X5V4-F4a]`: con apalancamiento 5 el stop-out llega antes.
- Sin tope se quema entre 24 % y 38 %.
- 2022 es el año malo. Con tope 0,50 a 0,60: casi quema 16 % y ganancia media −251 USD. En 2023, 2024 y 2025 la casi quema queda entre 0 y 3 %.
- Solo con 160 a 180 soportes (X1 usa 180) y pérdida máxima 158 a 200: tope 0,50 a 0,75 da 0,3 % de quema, 17,7 % de casi quema y +399; tope 0,75 a 1,00 da 2,3 %, 37,9 % y +580.

## Propuesta para la demo

Partir TSLA con `NIVEL_RIESGO` = 0 (tope 0,50) y `PERDIDA_MAX` = 200, la de hoy. Con una cuenta de 3.000 son 7 OA como máximo.

`[Mauricio: aprobar el nivel de partida. Recomiendo 0.]`

## Antes de sumar TSLA a `VALORES`

Hoy `NIVEL_RIESGO` es uno solo y X1 aplica el tope a cada activo contra toda la cuenta. Si sumo TSLA tal como está, parte con 0,85, y en el peor caso BTCUSD y TSLA juntos arriesgan 1,70 veces la cuenta.

`[Mauricio: elegir cómo repartir el tope]`

1. **Un `NIVEL_RIESGO` por activo** (mi recomendación): BTCUSD 10 y TSLA 0. Es un cambio chico en `config.py` y X1. En el peor caso suman 1,35 veces la cuenta.
2. **Un cupo compartido entre activos**: controla el riesgo de la cuenta completa, pero hay que cambiar X1 y el simulador y simular los activos juntos, que hoy no está hecho.

Ninguna de las dos está simulada con dos activos a la vez. La suma de topes es el peor caso, con los dos cayendo al mismo tiempo.

## Lo que el simulador no ve

- Spread y swap van en 0. En TSLA las OA pueden quedar abiertas muchos días y el swap podría pesar. `[Mauricio: mirar en MT5 el swap y el spread de TSLA]`
- En la demo el bróker elimina las OE que se tocan con la sesión cerrada; el simulador las compra.
- Son unos 4 años de mercado y los futuros se solapan, así que los 467 casos no son 467 experiencias distintas.
