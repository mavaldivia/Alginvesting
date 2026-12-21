# D5: qué ganaría con cada criterio (BTCUSD, H000 a H019)

Parte de Claude de `[X5V5-D5]`. Las tablas completas están en `D5_criterios.md` y salen de `D5_criterios.py`. Es solo lectura del aprendizaje (hasta 2026-06-18); no se abrió `reservado/`.

## Resumen

Se comparan 105 candidatas: cada combinación de cada hipótesis, con el promedio de sus semillas. Con el puntaje de hoy (v2) y con las variantes que probé, gana la misma: H019, combinación `piso50_95`, que termina en 7.600 USD de 3.000 con una peor caída de 55,5 %.

Cambiar el criterio casi no cambia quién gana. Lo que sí queda abierto es cuánta caída aceptas, y con lo corrido hasta ahora la caída casi no se mueve.

## Quién gana con cada criterio

| Criterio | Ganadora | Valor final | Peor caída |
|---|---|---|---|
| v2 de hoy (w1 = 1, w2 = 1) | H019 `piso50_95` | 7.600 USD | 55,5 % |
| v2 con la caída pesando 0,5 / 2 / 3 | H019 `piso50_95` | 7.600 USD | 55,5 % |
| v3: v2 menos 2 errores estándar | H019 `piso50_95` | 7.600 USD | 55,5 % |
| Calmar (ln del valor final sobre la caída) | H019 `piso50_95` | 7.600 USD | 55,5 % |
| Máximo valor final sin quemar (v0) | H019 `piso50_95` | 7.600 USD | 55,5 % |
| Máximo valor final con caída de 60 % o menos | H019 `piso50_95` | 7.600 USD | 55,5 % |
| Máximo valor final con caída de 55 % o menos | H013 (A 3, factor_B 0,3, Δ 7 días) | 6.386 USD | 54,8 % |
| Máximo valor final con caída de 50 % o menos | ninguna cumple | | |

## Por qué da lo mismo

Las candidatas buenas están todas en una banda angosta de caída. La de menor caída (H007, 4.904 USD) tiene 52,7 % y la ganadora 55,5 %. Son 2,8 puntos de caída contra 2.700 USD de diferencia en el valor final.

Para que gane H007 con el puntaje de hoy, w2 (el peso de la caída) tendría que ser 15,2 veces el de w1. Con w2 = 3 no cambia nada. En la práctica, mientras la banda sea esa, el criterio elige por valor final.

## Qué pasa con v3 (promedio menos 2 errores estándar)

El error estándar de las primeras es cerca de 0,020. La ganadora saca 0,369 y la segunda 0,322, así que con v3 queda 0,329 contra 0,284: mismo orden. No empuja a profundizar ninguna combinación con pocas semillas, porque las que están arriba ya tienen 30. Las de 10 semillas pierden más: H013 (la de caída de 55 % o menos) baja de 0,204 a 0,140, un descuento de 0,064, contra 0,040 de la ganadora.

## Cosas que vi en las tablas

- El segundo, tercer y cuarto lugar son la misma candidata: H019 `piso50_80`, H017 `creciente` y H018 `creciente` dan 7.336 USD y 56,7 %. Son la misma regla escrita en tres hipótesis, así que ocupan tres de los cinco primeros lugares sin aportar nada distinto.
- Ninguna candidata baja de 52,7 % de caída. No se sabe si eso es el piso de este tipo de reglas con BTC o solo lo que se probó hasta ahora: los cuatro parámetros con más efecto (pérdida máxima 400, N 40, A 3, factor_B 0,2) están en el borde de su rango y no se exploró más allá (ver D4).
- La frontera de valor final y peor caída (v1) tiene 7 candidatas entre 52,7 % y 55,5 %. Es casi una línea vertical, por eso no hay mucho que elegir.

## Qué te toca decidir

1. Cuánta caída aceptas. Hoy el 55,5 % significa que en el peor momento la cuenta pierde algo más de la mitad de lo que había llegado a tener. Si con eso no estás cómodo, el criterio no lo arregla (ninguna baja de 52,7 %): habría que abrir otra familia de hipótesis.
2. Si se queda v2 (puntaje con w1 = w2 = 1) o pasa a v3 (menos 2 errores estándar). Con lo que hay, ambos eligen lo mismo. La diferencia aparece cuando una candidata tenga pocas semillas y un promedio alto por suerte.

No hice el `review-loop` de egm sobre esta propuesta (lo invocas tú).
