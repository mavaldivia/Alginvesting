# `[X5V4-F4]` Otros activos: con qué tope partir en la demo (2026-12-14)

TSLA (2026-12-14) y ETHUSD (2026-12-17, más abajo).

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

## ETHUSD (2026-12-17)

Mismo script, con `--activo ETHUSD --solo-entrena`: 106.610 configuraciones de entrenamiento (21.322 iteraciones). El examen final (3.678 iteraciones, 14,7 %) no se abrió.

    caffeinate -i python X5/verificaciones_v4/14_biobjetivo.py --activo ETHUSD --solo-entrena

La pérdida máxima se sorteó entre 70 y 190 y X1 usa 200 en ETHUSD (queda fuera por poco), así que miro el tramo 170 a 190:

| tope | casos | quema | casi quema | ganancia media | peor 10 % (CVaR) |
|---|---|---|---|---|---|
| 0,50 a 0,60 | 494 | 0 % | 5,3 % | +233 | −1.240 |
| 0,60 a 0,675 | 382 | 0 % | 9,7 % | +283 | −1.448 |
| 0,675 a 0,75 | 351 | 0 % | 19,4 % | +313 | −1.681 |
| 0,75 a 0,85 | 479 | 0 % | 22,1 % | +259 | −1.786 |
| 0,85 a 1,00 | 699 | 0 % | 27,3 % | +419 | −2.098 |
| 1,00 a 1,25 | 1.235 | 1,7 % | 33,1 % | +442 | −2.552 |

- Pasa lo mismo que en TSLA: subir el tope de 0,55 a 0,93 agrega unos 185 USD al año (de +233 a +419) y lleva la casi quema de 5 % a 27 %. En BTCUSD la ganancia subía más (de +708 a +969).
- No hay quema hasta tope 1,0; aparece en 1,0 a 1,25 (1,7 %). Sin tope se quema entre 10 % y 22 %.
- Por año, con tope 0,50 a 0,60 la casi quema es 12 % (2022), 0 % (2023), 6 % (2024) y 4 % (2025). Con 0,85 a 1,00 es 22 %, 0 %, 46 % y 45 %: al subir el tope los años malos pasan a ser 2024 y 2025 (en TSLA era 2022).
- Con 160 a 180 soportes (X1 usa 180) quedan entre 57 y 196 casos por tramo y la ganancia salta sin orden (de +159 a +761). No saco conclusión de ahí.
- Hoy ETHUSD corre en la demo con `NIVEL_RIESGO` 10 (tope 0,85): según esta tabla, casi quema entre 22 % y 27 %.

Propuesta: partir ETHUSD igual que TSLA, con `NIVEL_RIESGO` = 0 (tope 0,50) y la pérdida máxima de hoy.

`[Mauricio: aprobar el nivel de partida de ETHUSD. Recomiendo 0.]`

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
