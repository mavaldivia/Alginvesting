# Ejecución de prueba en Windows: mi mejor hipótesis en X1 (`[X5V5-W4]`)

Qué quiero: dejar de usar los soportes de X0 y que X1 opere los 8 activos, cada uno con su mejor hipótesis, en la demo.

Todo se corre desde la carpeta `Alginvesting/`. Si estás en la carpeta de arriba, los comandos van al final.

## Antes de partir, tener claro

- Esto **reemplaza la demo actual**. La comparación de `[X5V4-P5]` queda cortada.
- Las OA (órdenes abiertas) que ya existan pasan a manejarse con los parámetros de la hipótesis. **Si una ya pierde más que la pérdida máxima nueva, se cierra al tiro.** El chequeo del paso 3 las marca.
- **Cada activo calcula su tope de OA con el saldo completo de la cuenta**, así que el riesgo de los 8 juntos puede ser varias veces el que probé (cada hipótesis se probó sola con 3.000 USD).

## Paso 1: traer el código

```
git status
git pull --ff-only
```

Si `git status` muestra cambios o el `pull` falla, para ahí y mándame lo que dice. Nada de `git reset --hard`.

## Paso 2: datos

Detén X0 (Ctrl+C) y pártelo en el modo solo datos, en su propia terminal. Se queda andando:

```
python scripts/X0_data_supports.py --solo-datos
```

Espera a que diga `Vuelta 1 en ... Espero 60 min`.

## Paso 3: chequeo (no envía ni cancela nada)

En otra terminal, con la demo de siempre todavía andando:

```
python scripts/windows/w1_w3.py
```

Toma unos minutos. Trae `windows_w1_w3.zip` a la carpeta del repo en el Mac, sin descomprimirlo, y escribe "dejé el zip". **Espera mi revisión antes del paso 4.**

## Paso 4: partir X1 con la hipótesis

Detén la demo actual (`X1_demo.py`, Ctrl+C) y:

```
python scripts/X1_trading.py --hipotesis
```

Si alguna vez quieres solo algunos: `--hipotesis --activos BTCUSD ETHUSD`. Los que no nombres cancelan sus OE (órdenes en espera) y solo se les cuidan las OA.

Al partir recorre toda la historia de cada activo (unos 2 minutos en total en el Mac, casi todo BTCUSD y ETHUSD; en Windows puede ser más) y avisa `historia recorrida en X s: N niveles`. Mientras tanto no mueve trailing stops.

Qué esperar:
- Una línea por activo, como `[BTCUSD] hipótesis H055 (...)`.
- Puede reemplazar las OE de la demo por las de los niveles nuevos.
- Si dice `sin OE nuevas: ...`, los datos no están al día o algo falló: copia la línea.

## Paso 5: después de unas horas

```
python scripts/windows/w1_w3.py
```

Trae el zip de nuevo y escribe "dejé el zip".

## Volver a como estaba

Ctrl+C en las dos terminales y parte X0 y X1 como siempre (`python scripts/X0_data_supports.py` y `python scripts/X1_demo.py correr`).

## Desde la carpeta de arriba

```
git -C Alginvesting status
git -C Alginvesting pull --ff-only
python Alginvesting\scripts\X0_data_supports.py --solo-datos
python Alginvesting\scripts\windows\w1_w3.py
python Alginvesting\scripts\X1_trading.py --hipotesis
```
