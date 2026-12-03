# `[X5V4-B1]` Evidencia para las variables de `s_t` (BTCUSD, 2026-12-03)

Script: `caffeinate -i python X5/verificaciones_v4/10_b1_estado.py` (tablas CSV en `resources/x5/v4_b1/`). Catálogo y fórmulas:
`scripts/X5V4_estado.py`. Datos: 25.000 iteraciones de `resources/x5/v4/BTCUSD_s0/`; futuros de 365 días sobre todas las velas
posibles como `t2` (32.901). Spearman total y, entre paréntesis, en cuántos de los 4 años de `t2` coincide el signo con el total.

**Lista base aprobada:** `vol_7d`, `vol_56d`, `rango_30d`, `vol_rel`, `dd_30d` (`ESTADO_BASE`; decisión en `decisiones.md`).

## Qué se mide en cada una (valores en el día de la crisis de 2022-06-18, calma de 2023-06-01 y alza de 2024-03-14)

| Variable | Mide | 2022-06-18 | 2023-06-01 | 2024-03-14 |
|---|---|---|---|---|
| `vol_7d` | volatilidad diaria de los últimos 7 días | 6,6 % | 1,5 % | 2,3 % |
| `vol_56d` | ídem, 56 días | 4,4 % | 2,2 % | 2,6 % |
| `rango_30d` | (máx − mín del mes) / precio | 71,3 % | 15,0 % | 35,0 % |
| `dd_30d` | precio contra el máximo del mes | −40,9 % | −9,7 % | −1,3 % |
| `vol_rel` | volumen de 7 días contra el de 56 | +34,1 % | +7,3 % | +10,8 % |

## Resultados

- **Redundancia** (|Spearman| > 0,85): distancia a la media móvil, posición en el rango, caída desde el máximo y retorno forman un
  solo grupo (0,86 a 0,95); `vol_30d` y `vol_56d` también (0,86). Entre las 5 elegidas el mayor es `ret_30d`/`dd_30d` = 0,84
  (por eso `ret_30d` no entra) y `vol_7d`/`rango_30d` = 0,67.
- **Contra el futuro**: `vol_7d` → volatilidad de los 365 días siguientes +0,28 (3/4); `vol_56d` +0,26 (2/4); `rango_30d` +0,27 (2/4);
  `vol_rel` → retorno +0,12 (3/4) y mayor subida +0,19 (2/4). Tendencia, distancia a la media y caída: entre 0,00 y +0,08 con el
  retorno, varios con 0/4 (signo contrario en cada año: el total sale de diferencias entre años).
- **Contra el resultado medio de las configuraciones**: `rango_56d` +0,23 (3/4), `rango_30d` +0,16 (3/4), `vol_7d` +0,16 (2/4),
  `vol_30d` +0,14 (2/4), `vol_rel` +0,10 (3/4); `dd_30d` +0,04 (1/4).

## Límites

- Con `T` = 365 los futuros de `t2` vecinos casi se solapan por completo y hay 4 años calendario: el tamaño efectivo de la
  muestra es de unos pocos. Sirve para descartar y ordenar variables, no para demostrar que una funciona.
- Solo BTCUSD. Las ventanas en días corridos están pensadas para cripto (24 h); para acciones habrá que pasarlas a días de mercado
  (`[X5V4-F4]`).
- `dd_30d` entra por el mecanismo de riesgo, no por evidencia: probar su aporte antes de entrenar y sacarla si no suma.
