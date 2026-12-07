# `[X5V4-B5]` ¿Sirve dar más peso a los futuros de meses parecidos a hoy? (BTCUSD, 2026-12-06)

Script: `caffeinate -i python X5/verificaciones_v4/18_b5_pesos.py` (CSV en `resources/x5/v4_b5/`, unos 50 min). Datos: las 250.000 configuraciones de `resources/x5/v4/BTCUSD_s0/entrenamiento/contexto.parquet`
(las mismas de `[X5V4-P1]`), misma validación: semestres de `t2` con purga de H días a cada lado, H = 90 y 365, Δ = J(pesos) − J(mejor fija), J = 0,5·media + 0,5·CVaR 10 % del ΔP&L.

**Qué se probó**: en vez de promediar todos los futuros por igual, cada futuro pesa según cuánto se parece su estado de partida (`s2_*`) al de "hoy"; con esos pesos se calcula J de cada celda
(pérdida máxima × tope, 12 celdas) y se elige la mejor. Parecido = distancia entre estados en percentiles. Pesos suaves (campana de ancho h) o solo el 20 % más cercano. Estado: solo `vol_56d` o las 5 variables de `ESTADO_BASE`.
Pesos parejos dan exactamente la mejor fija (el rival, Δ = 0).

## Resultado

| Estado | Pesos | H = 90: Δ medio de J | semestres con Δ > 0 | cambia la elección | H = 365: Δ medio de J | semestres con Δ > 0 | cambia la elección |
|---|---|---|---|---|---|---|---|
| `vol_56d` | suaves, h 0,10 | −245 | 0/8 | 31 % | −269 | 2/8 | 50 % |
| `vol_56d` | suaves, h 0,25 | −152 | 0/8 | 21 % | −264 | 2/8 | 40 % |
| `vol_56d` | el 20 % más cercano | −246 | 3/8 | 35 % | −301 | 3/8 | 53 % |
| 5 variables | suaves, h 0,20 | −111 | 0/8 | 4 % | −238 | 2/8 | 31 % |
| 5 variables | suaves, h 0,40 | 0 | 0/8 | 0 % | −34 | 0/8 | 7 % |
| 5 variables | el 20 % más cercano | −213 | 4/8 | 35 % | −318 | 0/8 | 49 % |
| placebo (estados al azar) | suaves | 0 ± 0 | | | −14 ± 5 y −4 ± 5 | | |

Ningún caso supera a la fija. Mientras más cambia la elección según el estado, más pierde; el único Δ de 0 es el que no cambia la elección (pesos casi parejos).

## Con datos reales: qué hace el peso

Con `vol_56d`, h = 0,10, sin purga (solo para ver el mecanismo):

| Hoy | volatilidad media de los futuros con peso | dónde cae el peso (por año de los futuros) | mejor celda |
|---|---|---|---|
| (pesos parejos) | 0,0262 | | PM 233–300, tope 0,50–0,67 (J −340) |
| calmo (percentil 10) | 0,0181 | 2023: 50 %, 2025: 47 % | la misma (J −736) |
| volátil (percentil 90) | 0,0347 | 2022: 55 %, 2024: 25 %, 2025: 15 % | la misma (J −465) |

## Qué significa

1. **El peso sí se mueve, la elección no debería moverse.** Con los pesos por parecido cambian los niveles (J de −736 en mercado calmo contra −465 en volátil), pero la mejor celda es la misma y las dos primeras también (solo la tercera cambia en el mercado volátil): el ordenamiento "menos tope y más pérdida máxima es mejor" de `P1_resultados.md` vale en todos los estados. Para que el dinamismo sirva, la mejor celda tendría que cambiar con el estado, y no cambia.
2. **"Parecido a hoy" son uno o dos años**: con 4 años de BTCUSD, entre el 80 y el 97 % del peso cae en dos años (el calmo: 2023 y 2025; el volátil: 2022 y 2024). Pesar por parecido es casi elegir por año, y el año del futuro pesa más que cualquier configuración (`C1_resultados.md`). Por eso las elecciones que se apartan de la fija son ruido del año y fuera de muestra pierden.
3. **El placebo queda en 0 a −14**, así que la pérdida de −110 a −320 no sale de un defecto del método de prueba: sale de usar el estado real.
4. Coincide con `[X5V4-P1]` (terciles de una variable, Δ de −262 a −44), `[X5V4-C2]` (el modelo simple con `s_t` no le gana a la fija) y `[X5V4-C3]` (la dirección y la caída del mercado no se anticipan con el estado).

## Límites

- Solo BTCUSD, 4 años y 8 semestres: los años son lo único independiente. Con otros activos (`[X5V4-F4]`) o más historia el resultado podría cambiar.
- Los datos son `BTCUSD_s0` (tope 0,50 a 1,00 y sin tope); no incluyen el rango ampliado de `[X5V4-P3]` (tope hasta 3,0 y 4,0), donde el estado podría pesar más (por ejemplo, tope alto solo con volatilidad baja). No se probó.
- Las variables son las 5 de `ESTADO_BASE`; no se probaron otras (`[X5V4-B1]`) ni pesos aprendidos (una red).
- Usa las 50.000 iteraciones, incluido el examen final de `[X5V4-B4]` (que ya no es virgen por P1, P3 y P4); aquí no se usa para elegir parámetros.
