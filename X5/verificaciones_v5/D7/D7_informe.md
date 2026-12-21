# D7: un modelo dentro de una hipótesis (prueba con regresión lineal múltiple)

Parte de Claude de `[X5V5-D7]`. Se probó con BTCUSD, solo aprendizaje (hasta 2026-06-18). Todo corre en carpetas temporales: no toca la memoria ni `resources/x5/v5/`.

## Resumen

Un modelo sí cabe dentro de una hipótesis tal como está hoy. No hizo falta cambiar el formato de hipótesis ni el motor. La prueba es H900 (`X5/verificaciones_v5/D7/hipotesis/BTCUSD/H900.py`): mismos niveles que H019 con `piso50_95`, pero `A` lo decide una regresión lineal múltiple (RLM) que predice cuánto se va a mover el precio en las próximas 24 horas (3 USD si espera poco, 6 si espera más que la mediana de lo visto).

- No ve el futuro: 3 pruebas, más una que cambia los datos del futuro y mira que lo ya decidido no se mueva.
- Da lo mismo sola, en lote y en paralelo. Un control negativo (apagar el borrado entre corridas) sí cambia el resultado, así que la prueba detecta la fuga.
- Alarga la corrida: de 9,1 s sin modelo a 23,8 s si reentrena cada 24 horas (2,6 veces) y a 13,2 s si reentrena cada 120 horas (1,5 veces).
- Hallazgo que no esperaba: con `fork` en este Mac, ajustar la RLM dentro de un proceso hijo se cae con un segmentation fault. Ya está corregido en los dos scripts de entrada (ver más abajo).
- Que la RLM de prueba salga peor que `fijo` no dice nada del loop: es una prueba de mecanismo, no una hipótesis.

## Cómo se evita ver el futuro

La política recibe solo el `Estado` de cada hora, así que va guardando lo que ve. Para entrenar necesita pares (variables de la hora `j`, qué pasó en las 24 horas siguientes). Ese "qué pasó" recién se conoce 24 horas después, así que a la hora `t` solo entran los ejemplos con `j + 24 ≤ t − 1`.

Con números: en la hora 1.000 el último cierre conocido es el 999. El ejemplo de la hora 975 usa los cierres 976 a 999, entra. El de la hora 980 necesitaría hasta el 1.004, no entra. A esto se le llama purga en la literatura de validación de series de tiempo (se sacan del entrenamiento las muestras cuyo resultado cae después del momento de predecir). Como aquí solo se entrena con el pasado, no hace falta el embargo, que es para validación cruzada.

Lo guardado vive en el módulo de la hipótesis, y el mismo módulo corre varias combinaciones y semillas seguidas. Por eso se borra cuando `e.ts` no avanza (empieza una corrida nueva). Sin ese borrado, la segunda corrida parte entrenada con el futuro de la primera.

## Qué se probó

`tests/test_x5v5_modelos.py`, 8 pruebas, ~11 s en datos sintéticos con regímenes de volatilidad.

| Prueba | Qué dice |
|---|---|
| `fijo` contra H019 `piso50_95` | misma curva, hora por hora (también con datos reales: 5.378 USD en las dos) |
| la RLM se entrena y cambia `A` | no decide antes de tener 30 días de ejemplos completos; después usa 3 y 6 |
| lo que entrena ya se sabía en `t − 1` | en cada reentrenamiento el último ejemplo termina como máximo en la hora anterior |
| cambiar datos futuros | las decisiones y la curva anteriores al cambio son idénticas; las posteriores cambian |
| sola o en lote | la misma combinación da lo mismo sola y después de otras dos corridas del mismo módulo |
| control negativo | sin el borrado, la corrida en lote da otra curva (la fuga existe y la prueba la ve) |
| serie contra paralelo | `X5V5_correr` con 1 y con 3 procesos da las mismas 6 corridas |
| hijo de `fork` con RLM de 43.000 filas | no se cae (ver abajo) |

Además corrieron las 465 pruebas de X5V5 que ya existían, sin fallas.

## Cuánto alarga (BTCUSD real, 43.305 velas, una corrida, semilla 0)

| | Tiempo | Veces `fijo` |
|---|---|---|
| H019 `piso50_95` | 9,1 s | |
| `fijo` (H900 sin modelo) | 9,1 s | 1,0 |
| RLM, reentrena cada 120 h (el Δ) | 13,2 s | 1,5 |
| RLM, reentrena cada 24 h (lo que trae H900) | 23,8 s | 2,6 |

Cada reentrenamiento cuesta unos 8 a 10 ms (hasta 43.248 ejemplos, 3 variables). Cada 24 horas son 1.773 reentrenamientos y 13,7 s; cada 120 horas, 355 y 3,5 s. Lo demás de la política (guardar y calcular las variables en cada una de las 43.305 horas) son unos 3 s.

Las 6 corridas de H900 con `X5V5_correr` y 4 procesos tardaron 50 s. Para una hipótesis de 500 corridas, con los 4 procesos y esa diferencia: unos 20 min sin modelo, 30 min con la RLM cada 120 h y 50 min con la RLM cada 24 h. Un random forest o una red van a costar bastante más por reentrenamiento: hay que medirlo antes de lanzar la tanda.

Recomendación: reentrenar cuando se regeneran los niveles (cada Δ), salvo que la pregunta pida otra cosa.

## Hallazgo: `fork` y la Accelerate de Apple

Con datos reales el pool se cayó (`BrokenProcessPool`). Con `PYTHONFAULTHANDLER=1` se vio un segmentation fault dentro de `scipy.linalg.lstsq` (la RLM de scikit-learn), en el proceso hijo. Este numpy y este scipy usan la Accelerate de Apple, y un hijo de `fork` que la usa con matrices grandes se cae si puede abrir varios hilos. Con 500 filas de prueba no pasaba; con las 43.000 de BTCUSD pasó siempre (3 de 3 sin la variable).

Con `VECLIB_MAXIMUM_THREADS=1` no se cae. La variable tiene que estar antes de que se cargue numpy, así que quedó como primera línea de `scripts/X5V5_correr.py` y `scripts/X5V5_iteracion.py` (`os.environ.setdefault`), que son las dos entradas del loop. El loop corre con `--procesos` igual a los núcleos (8), así que cualquier hipótesis con un modelo lineal grande habría roto la iteración sin esto. Para scripts propios que corran el motor en paralelo (como `D7_tiempo.py`), `X5V5_correr` tiene que ser el primer import.

## Lo que no cubre

- Modelos con hilos propios (random forest con `n_jobs`, `HistGradientBoostingClassifier`, redes con PyTorch) no se probaron en el pool. Los de scikit-learn con `n_jobs=1` no abren hilos.
- No se probó una clasificación logística: usa otro ajuste (iterativo) que podría tener otro costo.
- El `review-loop` de egm sobre este informe no se hizo.
- Resultado de la RLM de prueba, con 3 semillas: `fijo` 0,289 de puntaje (7.007 USD de promedio) contra RLM 0,194 (6.382 USD). Confiabilidad 87 %. No se usa para nada: H900 no entra al historial del loop.

## Archivos

- `hipotesis/BTCUSD/H900.py`: la hipótesis de prueba, con la estructura que sirve de molde.
- `D7_tiempo.py`: mide los tiempos con datos reales (`caffeinate -i conda run -n revenAI python X5/verificaciones_v5/D7/D7_tiempo.py`, ~2 min).
- `tests/test_x5v5_modelos.py`: las pruebas.
