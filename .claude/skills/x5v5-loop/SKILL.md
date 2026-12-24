---
name: x5v5-loop
description: Loop autónomo de X5 v5 para un activo (por defecto BTCUSD). Cada iteración formula una hipótesis nueva, la corre en simulación, la analiza, actualiza el panel y la memoria y sigue sola. Usar cuando el usuario invoque /x5v5-loop, pida "sigue el loop", "retoma el loop de BTCUSD" o "corre N hipótesis".
---

# x5v5-loop

Una sesión por activo. Argumentos: `[ACTIVO] [N]`. `ACTIVO` por defecto `BTCUSD`; `N` es cuántas iteraciones hacer antes de parar (sin `N`, sigue hasta que Mauricio diga que pares o haya un error sin resolver). Solo simulación: no envía órdenes ni toca X0/X1.

Diseño completo en `docs/plans/x5v5_plan.md` (apartados 5, 7, 9, 11 y 15). Esta skill es solo el procedimiento.

## Dónde se gastan los tokens

Solo en el paso 2, formular la hipótesis. Todo lo demás lo hace `scripts/X5V5_iteracion.py` con computador. Lo único que queda en esta sesión fuera del paso 2 son dos llamadas mecánicas que Python no puede hacer (publicar en claude.ai y mandar el aviso al celular), sin análisis. No releas lo que el script ya hizo ni repitas sus números.

Python siempre con `/opt/anaconda3/envs/revenAI/bin/python` y `caffeinate -i` delante.

## Reglas que no se rompen

- No hay tramo reservado (`[X5V5-R1]`, 2026-12-23): cada corrida va de principio a fin y puedes mirar todo el periodo para pensar hipótesis. Los scripts de validación (`X5V5_validar.py`, `X5V5_brecha.py`, `X5V5_panel_reservado.py`) están archivados en `scripts/archivo_x5v5/`: no se corren. Una hipótesis que aún tiene carpeta `reservado/` es del formato anterior y no se usa como base hasta que Mauricio la rehaga (`X5V5_correr.py --rehacer-todas`).
- No editar una hipótesis sellada que ya tiene corrida. Una idea nueva va en otra hipótesis.
- No tocar otro activo, `X0`, `X1`, `config.py` ni los scripts `X5V5_*`. Si algo del código parece mal, pararlo y avisar a Mauricio.
- Nunca hacer push, y no hacer commit a mano. El único commit del loop lo hace `X5V5_iteracion.py` cuando hay un aviso para el celular (Mauricio lo pidió el 2026-12-20): local, solo `H*.py` y `sellos.json` del activo. Lo demás que cambie en el repo lo guarda Mauricio con `/guardar`.
- Una pregunta de Mauricio mientras corre se responde corta y el loop sigue. Solo una instrucción explícita ("pausa", "para", "cambia a ...") lo frena o lo reorienta, y lo que se haga por eso se anota como lección o en el resumen.

## Una iteración

**1. Estado.** `caffeinate -i /opt/anaconda3/envs/revenAI/bin/python scripts/X5V5_memoria.py --activo ACTIVO` dice al final `Sigue: formular|correr|analizar H00k`. Si sigue `correr` o `analizar` (un corte anterior), salta al paso 3: el script retoma desde ahí. Lee además `resources/x5/v5/ACTIVO/resumen.md`.

**2. Formular H_(k+1)** (lo único que piensa Claude). Escribe `X5/v5/hipotesis/ACTIVO/H00k.py` copiando el de la mejor vigente (`mejor` de la memoria) y cambiando solo esto:

- **Lo normal es una familia por hipótesis**, el resto igual a la mejor vigente: parámetros rápidos (`A`, `factor_B`, `PERDIDA_MAX`), `N`, distribución de `N` (forma y modo) o `Δ`. Así se sabe a qué atribuir el efecto. No es una regla: con el mínimo de 500 backtestings (más abajo) lo habitual es que una familia se abra en muchas opciones, o que se crucen dos o tres; si mueves cosas juntas, dilo en el `mecanismo`. La meta es superar el puntaje, no atribuir.
- **La meta es superar el puntaje de la mejor vigente** (el criterio v4, la función Tri-Objetivo: valor final, peor caída con peso ½ y error estándar entre semillas; solo cuenta la que opera al menos 12 compras al año, así que una cuenta quieta no es una mejora). Toda hipótesis se formula para eso, en este activo y con sus propios datos; si no lo supera, lo que se aprendió queda en la lección.
- **No hay máximos ni mínimos fijos** (Mauricio, 2026-12-22). Los rangos de la ficha son dónde mirar primero, no topes. Si el valor ganador de un parámetro es un borde de lo que se probó (la opción más baja o la más alta), la siguiente hipótesis de esa familia lo desafía: lo demás igual a la mejor, opciones que pasen el borde (por ejemplo 1,5 a 2 veces el borde, o la mitad si es el mínimo) y se repite hasta que el ganador quede adentro de lo probado. Solo hay pisos de validez (`A` desde `a_minimo` y nunca bajo 0,5 USD porque con menos MT5 se satura de solicitudes, `N` desde 2, `PERDIDA_MAX` mayor que cero). **`factor_B` es la excepción y es rígido: entre 0 y 1** (Mauricio, 2026-12-24): es una proporción de `A` (`B = factor_B · A`). Con `B` mayor que `A` el primer stop queda bajo el precio de compra y hay trailing stops que cierran en pérdida; eso ya no es el mecanismo del sistema. Si el ganador queda en 1, ahí se queda: no se pasa el borde. Una hipótesis con `factor_B` sobre 1 (en `opciones`, `rango` o `inicial`) se elimina del sistema. Cuida también que `B = factor_B · A` no baje de unos 0,25 USD (un trailing así de pegado mueve el stop casi en cada tick y satura MT5 de solicitudes): no es un piso del revisor, es criterio tuyo; si la mejor lo necesita, dilo en el análisis. Si la mejor queda pegada a `a_minimo`, no se baja: es hasta dónde se le cree al motor (`[X5V5-F6]`); se anota en el análisis.
- **El `nivel_riesgo` también se elige** (entero de 0 a 100; parte del de la ficha). Es una familia más y la juzga el mismo puntaje: no hay nivel que se deba mantener porque sea el de la demo. El techo de 14 es para la plata real, no para la búsqueda: si la mejor lo pasa, el análisis lo dice.
- **Parámetros dinámicos con el estado** (Mauricio, 2026-12-24: "es parte de lo que debes ir tanteando... tienes un df con precios, drawdown, X2, X3 y otras cosas... busca ocuparlas, inteligencia ahí siempre"). Hasta hoy los C1 casi siempre son fijos (ninguna hipótesis mueve `A`, `factor_B` ni el tope; solo `PERDIDA_MAX` se movió, sobre todo en ETHUSD). Parte de lo que se explora en cada activo es que `A`, `factor_B`, `PERDIDA_MAX`, el tope, `N` y `Δ` dependan del `Estado` que recibe la política: precios, caída desde el máximo, X2, X3 y lo demás que trae. Con razón y sin adornos: cada regla se ata a una variable del estado elegida con argumento (mira antes cómo se relaciona con lo que quieres decidir) y el `mecanismo` dice cuál es y por qué. Lo fijo sigue siendo el punto de comparación. La `regla` de cada parámetro se escribe en una frase que se entienda sola, con la variable y los umbrales: es la descripción que muestra la ficha del panel (`[X5V5-C10]`).
- **Modelos** (apartado 15 del plan): la política también puede usar regresión lineal múltiple, clasificación logística, random forests, redes neuronales u otros (`scikit-learn` está en el entorno). Con creatividad pero centrado: cada modelo responde una pregunta concreta, mueve una familia y trae su mecanismo. Primero lo simple. Reglas:
  - Se entrena dentro de `politica`, solo con los `Estado` que ya recibió (hasta `t−1`), reentrenando cada cierto tiempo simulado. La política no lee archivos de datos.
  - Un ejemplo (variables de la hora `j`, lo que pasó en las `h` horas siguientes) entra al entrenamiento solo cuando `j + h ≤ t − 1`: si su resultado cae después, todavía no se sabe.
  - Lo acumulado se borra cuando `e.ts` no avanza (`e.ts <=` el último visto). El mismo módulo corre varias combinaciones y semillas seguidas, y sin eso la segunda corrida ve el futuro.
  - Semilla fija. Mientras no hay datos suficientes, se comporta como la mejor vigente.
  - Molde probado: `X5/verificaciones_v5/D7/hipotesis/BTCUSD/H900.py` (una RLM que decide `A`; `tests/test_x5v5_modelos.py` trae las pruebas de que no ve el futuro y de que da lo mismo sola, en lote y en paralelo). Copia su `_Visto` y cambia el modelo y la variable que decide. Informe: `X5/verificaciones_v5/D7/D7_informe.md`.
  - Reentrena cada Δ (cuando se regeneran los niveles), no cada hora: la RLM de H900 cada 24 h alarga la corrida 2,6 veces (9 s a 24 s) y cada 120 h, 1,5 veces. La opción sin modelo no debe ver ni entrenar nada (`if p.d == 'rlm'`), para que cueste lo mismo que la mejor vigente.
  - La `comprobacion` dice contra qué se compara. Antes del paso 3, mide una corrida con `X5/verificaciones_v5/D7/D7_tiempo.py` como guía y calcula cuánto alarga la tanda completa (corridas por segundos de cada una, entre los procesos).
  - Los scripts de entrada (`X5V5_correr.py`, `X5V5_iteracion.py`) fijan `VECLIB_MAXIMUM_THREADS=1` antes de cargar numpy: sin eso, ajustar un modelo lineal grande en un hijo del pool se cae con segmentation fault en este Mac. Si usas un modelo con hilos propios (random forest con `n_jobs`, boosting con OpenMP, redes con PyTorch), pruébalo antes en el pool con 2 corridas.
  - Si no se puede sin cambiar los scripts `X5V5_*`, no los cambies: avisa a Mauricio.
- **Lo que ya se descartó no se repite**: mira el historial y las lecciones de la memoria antes de elegir. Una idea que repite otra ya corrida solo se justifica si dice qué cambió en el supuesto.
- **Se mira todo el mapa de las vigentes** (`[X5V5-F10b]`): la tabla de la memoria trae solo las hipótesis vigentes. Las que Mauricio retiró (tenían un supuesto falso en cómo se formularon o se midieron) salen de la tabla, del panel y del resumen y aparecen al final con su razón: no son concluyentes, así que no se parte de ellas, de su análisis ni de lo que dicen las lecciones marcadas, y no se copia su `H*.py` aunque siga en la carpeta. Antes de elegir qué probar recorre todo el mapa de vigentes, no solo la mejor y la última. Si la memoria dice `Reformular: ...`, la mejor viene de una retirada: no se la sigue ajustando, la siguiente se formula desde las vigentes. Retirar es decisión de Mauricio (`X5V5_memoria.py retirar`): el loop no retira ninguna. Salvo las repetidas (`[X5V5-F12]`): `X5V5_iteracion.py` las retira solo al cerrar cada iteración, sin gastar tokens. Dos hipótesis se repiten si quedan en el mismo punto del panel (valor final dentro de 1 %, peor caída dentro de 0,5 puntos y puntaje dentro de 0,02) y de cada grupo queda la de mejor puntaje si son parecidas, o la de ID más reciente si son idénticas (tu hipótesis nueva puede ser la que se retira si es parecida a una anterior que rinde más). Una repetida no tiene supuesto falso: aparece en la memoria como `Repetidas (...)`, sus lecciones valen y lo formulado sobre ella no se reformula. Se le borra la carpeta de corrida (queda su `H###.py` y su línea en la memoria). Si formulas una hipótesis que termina en el mismo punto que otra, no es un error: es una repetida, y lo que se aprende es que esa idea no movió nada. Después de retirar las repetidas, el mismo script deja solo las 8 mejores de cada activo (`[X5V5-F13]`): a las que quedan fuera les borra la corrida y la memoria las lista aparte, en `Fuera de las 8 mejores`, con su idea y sus números. Sirven para no repetir lo ya probado; no están en el panel ni en la tabla, y sus carpetas ya no existen (si hiciera falta verlas, `X5V5_correr.py --rehacer`). Una hipótesis tuya puede quedar fuera de las 8 apenas se analiza: su análisis queda anotado igual.
- **Mínimo de 500 backtestings y tope de 2 horas** (Mauricio, 2026-12-24, `[X5V5-R4]`): una hipótesis nueva trae `opciones` por decisión y, con niveles al azar, `d.semillas` por combinación, y las combinaciones por semillas suman **al menos 500 corridas** y como máximo 5.000. Elige cómo llegar según lo que necesita saber: amplitud (muchas combinaciones: cuántas ideas distintas dentro de la familia, o cruzando familias) o profundidad (pocas combinaciones, muchas semillas: cuánto pesa la suerte; el promedio de H002 tenía 52 % de confiabilidad con 20 semillas), o las dos. Sin azar no hay semillas y las 500 salen de combinaciones. El revisor rechaza lo que quede bajo el mínimo o pase de lo que cabe en 2 horas, y `X5V5_hipotesis.py revisar` dice las horas estimadas y el rango del activo. Lo que cabe sale del tiempo que toma un backtesting en cada activo (`SEG_BACKTESTING` en `X5V5_activos.py`, con 8 procesos): ETHUSD y BTCUSD unos 90 s (caben 632), NVDA 20 s (2.872), ANT 1 s (5.000); si 500 no cupieran en 2 horas, el mínimo baja a los que caben. Las hipótesis que ya corrieron (selladas) no se revisan contra el mínimo.
- **Criterio** (v4, `[X5V5-D5]`, `[X5V5-F16]`, `[X5V5-F17]`): `puntaje = w1·F1 − w2·F2 − w3·F3`, con `w_i = α_i / promedio(F_i)` y `α` = (1, ½, 1) en la ficha, con `F1` = valor final / 3.000, `F2` = peor caída y `F3` = error estándar entre semillas (pesos fijos en la ficha de cada activo: `peso_valor`, `peso_caida`, `peso_error`; el loop no los cambia). Cuánto suma cada cosa depende de los pesos de la ficha: míralos ahí antes de comparar.
- **Profundizar una anterior es una hipótesis válida**: mismas decisiones, misma `d.semilla` y más `d.semillas`. Las semillas son consecutivas, así que corren las de antes más otras nuevas, todas distintas (repetir las mismas daría lo mismo). Con el mismo desvío `F3` baja con la raíz de las semillas y el puntaje sube: en H015, pasar de 30 a 100 semillas le suma cerca de 0,19. Cambiar `d.semilla` sin sumar semillas no profundiza.
- **Con azar, 10 semillas o más**: con una sola no hay dispersión que medir, `F3` sale 0 y el puntaje queda inflado.
- **Texto** (`cambio`, `mecanismo`, `comprobacion`, y las lecciones que agregues) en el estilo de Mauricio: frases cortas, lenguaje sencillo, un caso con números antes de la regla, sin remates ni títulos dramáticos, sin "es importante destacar". Si no sabes algo, dilo ("no se sabe cuánto de esto es suerte"). El `mecanismo` es donde va la lectura de por qué pasó la hipótesis anterior, porque el script solo anota los números.
- Si de la hipótesis anterior sale algo que sirve más allá de ella, agrégalo: `X5V5_memoria.py --activo ACTIVO leccion "..." --origen "ACTIVO H00k"`.
- Verifica: `X5V5_hipotesis.py revisar ACTIVO H00k`. Si no pasa, corrige y repite. Un archivo recién escrito y sin sellar se puede corregir.

**3. Cerrar la iteración (sin tokens).**

```
caffeinate -i /opt/anaconda3/envs/revenAI/bin/python scripts/X5V5_iteracion.py --activo ACTIVO
```

Corre la hipótesis, anota el análisis con los números (contra H000, la hipótesis base y la mejor de antes, por año, efecto de cada decisión y confiabilidad si tenía semillas), arma el panel y reescribe `resumen.md`. Hasta 20 corridas va en primer plano; con más, con `run_in_background` y espera el aviso de que terminó, sin consultarlo a cada rato.

Si hay algún aviso, el mismo script guarda las hipótesis del activo en git con un commit local (sin push) y lo dice en la última línea del informe (`Git: ...`); una falla de git se informa y no frena el loop.

El informe que imprime es lo único que se lee. Sale con código 1 si hubo un error técnico o la hipótesis no pasa la revisión (ver "Errores").

**4. Publicar y avisar (mecánico).** Del informe:

- Si dice `Panel: falta publicar ...`: `publish_files` con `slug` del panel, `mode: patch`, los `files` que imprime y `base_version` de `get_artifact`; después `X5V5_panel.py publicado --version V`. Si hay conflicto de versión (HTTP 409, no publica nada y trae la versión viva en `live`; probado en `[X5V5-G3]`), vuelve a correr `X5V5_panel.py` para rearmar `datos/` desde el disco y reintenta una vez con `base_version` = `live`. Si falla, se anota y la iteración sigue: aparece de nuevo la próxima vez.
- Por cada línea `AVISO [tipo]: texto`: una notificación al celular con ese texto tal cual, que ya viene de menos de 200 caracteres, en una línea y sin markdown (herramienta `PushNotification`, se carga una vez con `ToolSearch select:PushNotification`). Llega al celular solo si Remote Control está conectado, y la herramienta la salta si Mauricio está mirando la terminal: "no enviada" es un resultado normal, no un error. El resumen completo queda siempre en `resumen.md`.

**5. Seguir.** Si hay `N` y ya se hicieron, parar y decir en una línea qué quedó. Si no, vuelve al paso 1 sin esperar respuesta ni aprobación.

## Errores

- **La hipótesis no pasa la revisión**: corrige el archivo (sin sello, se puede) y repite el paso 3.
- **Error técnico de la hipótesis** (la política devuelve algo fuera de su rango, `FueraDeLimites`): el error queda en `resources/x5/v5/ACTIVO/errores/`. Si aún no hay corrida, nadie vio un resultado: corrige el archivo, borra su entrada de `X5/v5/hipotesis/ACTIVO/sellos.json` y repite el paso 3.
- **Cualquier otro error** (datos, código, disco), o la misma hipótesis fallando dos veces: para el loop y cuéntale a Mauricio qué pasó, en pocas líneas, con la ruta del archivo de error. No corrijas scripts.

## Cuando se corta

Las sesiones tienen un tope de uso del plan, y el contexto se compacta solo. Nada depende de lo que recuerde la sesión: la memoria (`memoria.json`) y el disco guardan el punto de reanudación. Al volver, empieza otra vez por el paso 1.
