# `[X5V4-C3]` Techo y distribución de lo óptimo (BTCUSD, 2026-12-06)

Script: `caffeinate -i python X5/verificaciones_v4/17_c3_techo.py` (CSV en `resources/x5/v4_c2/c3_*.csv`). Mismos datos, bloques y medidas que `C2_resultados.md`
(entrenamiento de `[X5V4-B4]`, examen final sin abrir). Criterio de corte anotado antes en `decisiones.md`: se sigue si, conociendo el escenario del futuro (`h_t`), la política
supera a la mejor fija en +150 USD o más (percentil 5 sobre 0) en los colchones 0,15 y 0,25, sin más cuentas quemadas ni más P(casi quemar).
Los datos traen un solo futuro por `t`, no `m` >= 50 escenarios por `t` (eso pediría otra recolección).

## Resultado del criterio, tal como se escribió: SE DETIENE

| Colchón | ΔP&L medio con `h_t` (árboles) | …de la fija | P(casi quemar) con `h_t` (fija) | P(quemar) con `h_t` (fija) | Δ contra la fija [p5] | Condiciones |
|---|---|---|---|---|---|---|
| 0,15 | +1.577 | +571 | 0,115 (0,153) | **1,0 %** (0 %) | +1.008 [+969] | Δ sí, p5 sí, casi quemar sí, **quemar NO** |
| 0,25 | +1.697 | +623 | 0,134 (0,228) | **1,6 %** (0 %) | +1.076 [+1.037] | Δ sí, p5 sí, casi quemar sí, **quemar NO** |

Falla una sola condición: la política quema 1 a 1,6 % de las cuentas contra 0 % de la fija. El Δ es unas 7 veces el umbral. **Leer el "se detiene" como una falla técnica del criterio, no como la evidencia:**
la ganancia es enorme y a la vez no dice nada sobre lo alcanzable (abajo).

## Por qué el techo no es alcanzable

1. **`h_t` es el futuro.** Cada parte de `h_t` por separado ya da casi todo el techo (política viendo solo esa parte, árboles, Δ contra la fija en colchón 0,15 / 0,25):

| Parte de `h_t` visible | Δ (0,15) | Δ (0,25) |
|---|---|---|
| retorno del futuro | +839 | +914 |
| caída máxima del futuro | +863 | +988 |
| volatilidad del futuro | +761 | +1.062 |
| eficiencia | +671 | +626 |
| volatilidad + eficiencia (sin dirección ni caída) | +888 | +966 |

   Con ~4 años de mercado, cualquier número del futuro identifica en qué año cayó el futuro, y los futuros de validación también están en el entrenamiento (con otro `t`). Lo más probable es que la política "sepa en qué año está" y elija
   "sin tope" en los futuros buenos y tope en los malos (no se midió celda por año). Es saber el mercado de los próximos 12 meses.
2. **Visión perfecta** (mejor de las 5 configuraciones de cada iteración, sin mirar `h_t`): sin restricción +1.583 (P(casi quemar) 0,21); sin casi quemar +1.415 (0,13), contra +805 de una configuración al azar y +571 de la fija. El ganador
   varía mucho: la celda más frecuente (sin tope con pérdida máxima 233–300) gana solo el 19 %; 49 % de las ganadoras son sin tope. Resultado del ganador: p10 −939, mediana +1.200, p90 +4.619.
3. **Lo que sí se anticipa hoy** (correlación de Spearman entre el estado al partir el futuro, `s2_*`, y `h_t`; ~4 años): volatilidad futura contra volatilidad actual 0,26–0,28; eficiencia contra volatilidad −0,27 a −0,39;
   retorno futuro −0,10 a +0,13 y caída máxima 0,00 a 0,15: **la dirección y la caída del mercado no se anticipan**, y de ellas viene la ganancia. Lo único anticipable (volatilidad, ρ ≈ 0,3, o 8 % de la varianza) es lo que ya midió
   `[X5V4-P1]` con política tabulada y purga por `t2`: sin señal (Δ de −262 a 0).

## Conclusión

El techo con conocimiento del futuro (+1.000 USD sobre la fija) existe, pero es el valor de saber hacia dónde va BTCUSD, y el estado de hoy no lo anticipa (`[X5V4-C2]`: R² −0,06 con `s_t`; aquí, ρ ≈ 0 para retorno y caída). El criterio, tal como se escribió, no
distingue "techo alto" de "techo alcanzable", por eso el siguiente paso útil no es medir otro techo sino medir cuánto de `h_t` se anticipa, que es `[X5V4-B5]` (pesar los futuros por parecido a hoy; ya se ve ρ ≈ 0,3 en volatilidad).

## Límites

- Solo BTCUSD, 4 años: los años son lo único independiente; las correlaciones del punto 3 son de casi un par de regímenes.
- La visión perfecta mira 5 de las 18 celdas por iteración (un piso del techo); la política con `h_t` elige entre las 18 y por eso puede pasar a la de visión perfecta sin restricción.
- Con la política viendo solo una parte de `h_t` se mide el mismo efecto de identificar el futuro, no una predicción.
