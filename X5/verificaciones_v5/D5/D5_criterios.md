# D5: qué ganaría con cada criterio (105 candidatas de 20 hipótesis)

Candidata = una combinación de una hipótesis, promedio de sus semillas. Solo el tramo de aprendizaje.

## Criterio vigente v2 (w1 = 1, w2 = 1)

| # | Candidata | p_1_1 | valor final | peor caída |
|---|---|---|---|---|
| 1 | H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 | 0.369 | 7,600 USD | 55.5 % |
| 2 | H019, comb 0, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_80 | 0.322 | 7,336 USD | 56.7 % |
| 3 | H017, comb 1, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d creciente | 0.322 | 7,336 USD | 56.7 % |
| 4 | H018, comb 1, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d creciente | 0.322 | 7,336 USD | 56.7 % |
| 5 | H018, comb 0, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d suave | 0.294 | 7,091 USD | 56.2 % | 

## v2 con la caída pesando la mitad (w2 = 0,5)

| # | Candidata | p_1_0.5 | valor final | peor caída |
|---|---|---|---|---|
| 1 | H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 | 0.646 | 7,600 USD | 55.5 % |
| 2 | H017, comb 1, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d creciente | 0.605 | 7,336 USD | 56.7 % |
| 3 | H019, comb 0, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_80 | 0.605 | 7,336 USD | 56.7 % |
| 4 | H018, comb 1, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d creciente | 0.605 | 7,336 USD | 56.7 % |
| 5 | H018, comb 0, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d suave | 0.575 | 7,091 USD | 56.2 % | 

## v2 con la caída pesando el doble (w2 = 2)

| # | Candidata | p_1_2 | valor final | peor caída |
|---|---|---|---|---|
| 1 | H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 | -0.187 | 7,600 USD | 55.5 % |
| 2 | H019, comb 0, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_80 | -0.246 | 7,336 USD | 56.7 % |
| 3 | H017, comb 1, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d creciente | -0.246 | 7,336 USD | 56.7 % |
| 4 | H018, comb 1, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d creciente | -0.246 | 7,336 USD | 56.7 % |
| 5 | H018, comb 0, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d suave | -0.269 | 7,091 USD | 56.2 % | 

## v2 con la caída pesando el triple (w2 = 3)

| # | Candidata | p_1_3 | valor final | peor caída |
|---|---|---|---|---|
| 1 | H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 | -0.742 | 7,600 USD | 55.5 % |
| 2 | H019, comb 0, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_80 | -0.813 | 7,336 USD | 56.7 % |
| 3 | H018, comb 1, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d creciente | -0.813 | 7,336 USD | 56.7 % |
| 4 | H017, comb 1, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d creciente | -0.813 | 7,336 USD | 56.7 % |
| 5 | H018, comb 0, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d suave | -0.831 | 7,091 USD | 56.2 % | 

## v3 propuesta: puntaje v2 menos 2 errores estándar

| # | Candidata | v3 | valor final | peor caída |
|---|---|---|---|---|
| 1 | H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 | 0.329 | 7,600 USD | 55.5 % |
| 2 | H019, comb 0, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_80 | 0.284 | 7,336 USD | 56.7 % |
| 3 | H017, comb 1, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d creciente | 0.284 | 7,336 USD | 56.7 % |
| 4 | H018, comb 1, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d creciente | 0.284 | 7,336 USD | 56.7 % |
| 5 | H018, comb 0, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d suave | 0.260 | 7,091 USD | 56.2 % | 

## Calmar: ln(valor final / capital) dividido por la peor caída

| # | Candidata | calmar | valor final | peor caída |
|---|---|---|---|---|
| 1 | H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 | 1.674 | 7,600 USD | 55.5 % |
| 2 | H019, comb 0, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_80 | 1.577 | 7,336 USD | 56.7 % |
| 3 | H017, comb 1, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d creciente | 1.577 | 7,336 USD | 56.7 % |
| 4 | H018, comb 1, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d creciente | 1.577 | 7,336 USD | 56.7 % |
| 5 | H018, comb 0, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d suave | 1.530 | 7,091 USD | 56.2 % | 

## Máximo valor final con peor caída promedio de 50 % o menos

Ninguna candidata cumple (la de menor peor caída promedio tiene 52.7 %).

## Máximo valor final con peor caída promedio de 55 % o menos

| # | Candidata | valor_con_tope_55 | valor final | peor caída |
|---|---|---|---|---|
| 1 | H013, comb 1, 10 semillas, n 40, a 3, factor_b 0.3, perdida_max 400, delta_h 168, d <NA> | 6385.868 | 6,386 USD | 54.8 % |
| 2 | H013, comb 7, 10 semillas, n 40, a 9, factor_b 0.3, perdida_max 400, delta_h 168, d <NA> | 6074.807 | 6,075 USD | 54.9 % |
| 3 | H013, comb 4, 10 semillas, n 40, a 6, factor_b 0.2, perdida_max 400, delta_h 168, d <NA> | 6031.266 | 6,031 USD | 54.7 % |
| 4 | H017, comb 2, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d decreciente | 5312.279 | 5,312 USD | 53.4 % |
| 5 | H008, comb 4, 10 semillas, n 40, a 4.5, factor_b 0.5, perdida_max 400, delta_h 336, d <NA> | 5181.395 | 5,181 USD | 53.4 % | 

## Máximo valor final con peor caída promedio de 60 % o menos

| # | Candidata | valor_con_tope_60 | valor final | peor caída |
|---|---|---|---|---|
| 1 | H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 | 7600.253 | 7,600 USD | 55.5 % |
| 2 | H019, comb 0, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_80 | 7336.139 | 7,336 USD | 56.7 % |
| 3 | H018, comb 1, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d creciente | 7336.139 | 7,336 USD | 56.7 % |
| 4 | H017, comb 1, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d creciente | 7336.139 | 7,336 USD | 56.7 % |
| 5 | H019, comb 2, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso70_80 | 7143.183 | 7,143 USD | 57.4 % | 

## v0: máximo valor final (sin quemar)

| # | Candidata | valor_m | valor final | peor caída |
|---|---|---|---|---|
| 1 | H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 | 7600.253 | 7,600 USD | 55.5 % |
| 2 | H019, comb 0, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_80 | 7336.139 | 7,336 USD | 56.7 % |
| 3 | H018, comb 1, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d creciente | 7336.139 | 7,336 USD | 56.7 % |
| 4 | H017, comb 1, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d creciente | 7336.139 | 7,336 USD | 56.7 % |
| 5 | H019, comb 2, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso70_80 | 7143.183 | 7,143 USD | 57.4 % | 

## v1: frontera de valor final y peor caída (sin una sola mejor)

| Candidata | valor final | peor caída |
|---|---|---|
| H007, comb 3, 10 semillas, n 40, a 3, factor_b 0.5, perdida_max 400, delta_h 336, d <NA> | 4,904 USD | 52.7 % |
| H017, comb 2, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d decreciente | 5,312 USD | 53.4 % |
| H013, comb 4, 10 semillas, n 40, a 6, factor_b 0.2, perdida_max 400, delta_h 168, d <NA> | 6,031 USD | 54.7 % |
| H013, comb 1, 10 semillas, n 40, a 3, factor_b 0.3, perdida_max 400, delta_h 168, d <NA> | 6,386 USD | 54.8 % |
| H014, comb 1, 10 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d <NA> | 6,749 USD | 55.4 % |
| H015, comb 0, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d <NA> | 6,858 USD | 55.4 % |
| H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 | 7,600 USD | 55.5 % |

## Quién gana con cada criterio

| Criterio | Ganadora |
|---|---|
| Criterio vigente v2 (w1 = 1, w2 = 1) | H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 |
| v2 con la caída pesando la mitad (w2 = 0,5) | H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 |
| v2 con la caída pesando el doble (w2 = 2) | H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 |
| v2 con la caída pesando el triple (w2 = 3) | H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 |
| v3 propuesta: puntaje v2 menos 2 errores estándar | H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 |
| Calmar: ln(valor final / capital) dividido por la peor caída | H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 |
| Máximo valor final con peor caída promedio de 50 % o menos | ninguna cumple |
| Máximo valor final con peor caída promedio de 55 % o menos | H013, comb 1, 10 semillas, n 40, a 3, factor_b 0.3, perdida_max 400, delta_h 168, d <NA> |
| Máximo valor final con peor caída promedio de 60 % o menos | H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 |
| v0: máximo valor final (sin quemar) | H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 |

## Cuánto tendría que pesar la caída para que gane otra (w1 = 1)

Ganadora: H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95 (7,600 USD, 55.5 %).

| Candidata con menos caída | valor final | peor caída | w2 con el que empata |
|---|---|---|---|
| H007, comb 3, 10 semillas, n 40, a 3, factor_b 0.5, perdida_max 400, delta_h 336, d <NA> | 4,904 USD | 52.7 % | 15.2 |
| H008, comb 1, 10 semillas, n 40, a 3, factor_b 0.5, perdida_max 400, delta_h 336, d <NA> | 4,904 USD | 52.7 % | 15.2 |
| H017, comb 2, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d decreciente | 5,312 USD | 53.4 % | 17.0 |
| H008, comb 7, 10 semillas, n 40, a 6, factor_b 0.5, perdida_max 400, delta_h 336, d <NA> | 4,802 USD | 52.8 % | 17.0 |
| H008, comb 4, 10 semillas, n 40, a 4.5, factor_b 0.5, perdida_max 400, delta_h 336, d <NA> | 5,181 USD | 53.4 % | 18.2 |

## Qué tan cerca están las dos primeras (v2, w1 = w2 = 1)

- H019, comb 4, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_95: puntaje 0.369, error estándar 0.020
- H019, comb 0, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d piso50_80: puntaje 0.322, error estándar 0.019
- H017, comb 1, 30 semillas, n 40, a 3, factor_b 0.2, perdida_max 400, delta_h 120, d creciente: puntaje 0.322, error estándar 0.019
