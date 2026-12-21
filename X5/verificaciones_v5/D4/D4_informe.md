# D4: BTCUSD con 20 hipótesis

Informe corto de `[X5V5-D4]`, 2026-12-21. Solo el tramo de aprendizaje (hasta el 2026-06-18), con el criterio v2 (puntaje = ln(valor final / 3.000) menos la peor caída) y 3.000 USD de partida. El tramo reservado no se abrió.

## Resumen

- H000 a H019: 20 hipótesis, 1.432 corridas, ninguna perdida. Cada una tiene su `corrida.json` y se puede reconstruir desde lo guardado. Hubo un error técnico (H002, dos niveles al azar caían en el mismo tick), corregido antes de ver algún resultado.
- La mejor es H019: puntaje 0,369. Promedio de 30 desfases: 7.600 USD y peor caída de 55,5 %. La referencia H000 terminó en 1.091 USD y 88,9 %.
- Contra ticks (enero a junio de 2026) el motor de minutos se sostiene: mismo orden entre las tres hipótesis que se probaron y una diferencia de unos 14 USD al mes. Lo que no se pudo ver ahí es que H019 le gane a H015, porque en ese semestre perdió más.
- Ninguna hipótesis protege la cuenta del todo: la peor caída no baja de 52 %.

## Qué mejoró

Cada paso partió de la mejor anterior y cambió una sola familia. Salvo donde dice USD, los números son el puntaje: el promedio de los desfases de la mejor combinación de cada hipótesis.

| Hipótesis | Qué se cambió | Antes | Después |
|---|---|---|---|
| H003 | Δ de 7 días en vez de 24 horas (con 20 desfases) | 1.371 USD | 2.670 USD |
| H004 | Pérdida máxima 400 en vez de 250 o 150 | 806 USD (150) y 2.157 USD (250) | 4.201 USD (400) |
| H006 | 40 niveles en vez de 180 | -0,252 | -0,044 |
| H008 | factor_B 0,2 en vez de 0,5 | -0,039 | 0,051 |
| H009 | 80 % de los niveles entre la mitad del precio y el precio | 0,051 | 0,129 |
| H011 | Δ de 7 días en vez de 14 con ese reparto | 0,129 | 0,190 |
| H013 | A 3 en vez de 4,5 | 0,190 | 0,252 |
| H014 y H015 | Δ de 5 a 10 días (meseta) | 0,252 | 0,270 |
| H017 | Más niveles cerca del precio dentro del tramo | 0,270 | 0,322 |
| H019 | 95 % de los niveles en el tramo | 0,322 | 0,369 |

Un caso con números, para ver qué hace el reparto. Con el precio en 60.000 y el mínimo visto en 20.000, una grilla pareja de 40 niveles deja uno cada 2.000 USD y la mitad queda sobre el precio, esperando sin trabajar. El reparto de H009 pone 32 niveles entre 30.000 y 60.000, uno cada 940 USD. H017 los junta más cerca de 60.000. Entre H016 (parejo en el tramo) y H017 (más cerca del precio) las compras pasan de 2.170 a 2.774 en el periodo y el valor final promedio de 6.858 a 7.336 USD.

## Qué no mejoró

- Niveles sorteados en vez de regulares: 0,141 contra 0,270 con 30 semillas cada uno (H016; en H002 también, con 180 niveles, pero con un solo desfase de la grilla).
- Reparto pareja en porcentaje o la mitad de los niveles pegados al precio (H005 y H009): peor que la grilla pareja.
- Δ de 24 horas, 3 días y 30 días. Entre 5 y 10 días no se distingue (H015).
- Más niveles con el reparto nuevo: 60, 80 y 120 dan 0,148, 0,072 y -0,188 contra 0,190 con 40 (H012).
- Más lejos del precio dentro del tramo (0,035) y más o menos pendiente que la de H017 (H018). Otro piso del tramo o menos parte en él también empeoran (H010 y H019).
- A y factor_B más altos (H008 y H013).

## Ideas que se repiten

1. Las mejores combinaciones quedan en el borde de lo permitido en cuatro parámetros: pérdida máxima 400 (el tope del rango), 40 niveles (el piso), A 3 (el mínimo que se le cree al motor contra ticks) y factor_B 0,2 (el piso). No sé si con valores fuera de esos rangos sigue mejorando.
2. Hay que poner los niveles donde el precio puede llegar pronto, y que estén parejos entre sí. Una de las dos cosas sola no alcanza (H016).
3. La suerte de a qué hora cae cada regeneración mueve el resultado casi tanto como muchas de las ideas. Con 10 desfases, Δ de 5, 7 y 10 días parecían tener un orden (0,256, 0,252 y 0,269) y con 30 resultó una meseta. Por eso desde H015 se corren 30. La "mejor" cambió entre H014 y H015 por 0,001, que es ruido.
4. El resultado depende del año. La mejor gana en 2024 y 2025 y pierde en 2022 y 2026: con H019, 2022 -1.429, 2023 +1.545, 2024 +2.221, 2025 +3.728 y 2026 -1.568 (corrida guardada, semilla 0).

## Contra ticks

Script: `X5/verificaciones_v5/D4/ticks_mejor.py`. Tres hipótesis, de enero a junio de 2026 (los ticks parten el 2026-01-01 y el tramo reservado no se mira), mes a mes y con la cuenta partiendo igual cada mes. Resultado en USD, suma de los 6 meses:

| Hipótesis | Minutos | Ticks | Diferencia |
|---|---|---|---|
| H015 (parejo, Δ 5 días) | -620 | -774 | 154 |
| H019 (la mejor) | -1.419 | -1.506 | 87 |
| H000 (referencia) | -2.056 | -2.142 | 86 |

- El orden entre las tres es el mismo en minutos y en ticks.
- El motor de minutos gana de más casi todos los meses: 14 USD al mes en promedio con H019 (los 6 meses) y con H000 (5 de 6, uno en cero). H015 sale peor por junio (87 USD de diferencia, 16 cierres en minutos contra 7 en ticks); sin ese mes serían 13 USD al mes. El criterio de `[X5V5-A3]` pedía menos de 50 USD al mes.
- Ninguna cuenta se quemó. Las cerradas por hipótesis son parecidas (354 contra 360 en H019).
- En ese semestre H019 pierde 1.419 USD y H015 pierde 620, así que la mejor del aprendizaje completo no es la mejor ahí. Es coherente con los años: H019 pierde más en 2026 (-1.568 contra -728 de H015). Con seis meses y una sola dirección del mercado no se puede decir más.

Un hallazgo en el camino: `MotorSobreTicks.correr_ticks` (`scripts/X5V5_ticks.py`) llama a la política sin pasar por el reloj Δ, porque se escribió antes de `[X5V5-A6]`. Con una hipótesis que espera `actualiza` (de H015 en adelante) no recibe niveles y no compra nada. No toqué el script: el script de arriba aplica el reloj desde una envoltura de la política, y en los 6 meses da lo mismo que el motor de minutos con su reloj propio.

## Qué queda para `[X5V5-D5]`

- Los pesos del puntaje (1 y 1) están sin tocar. Con ellos la mejor cambia por diferencias de 0,001, así que conviene mirar el promedio menos 2 errores estándar.
- Decidir si se dejan los rangos como están o se abren los cuatro bordes del punto 1. Abrirlos solo tiene sentido si Mauricio acepta más riesgo por posición (pérdida máxima sobre 400) o niveles que el motor no verifica bien contra ticks (A bajo 3).
