# X5V4-P2 — Probar X1 con tope de OA en Windows (cuenta demo)

Windows, con MT5 en la cuenta demo:

1. Cambia a la rama:
   ```
   git fetch origin
   git switch x5v4-p2-tope-oa
   ```
2. Para la demo solo de BTCUSD, deja `VALORES = ['BTCUSD']` en `scripts/config.py:39`. No commitees ese cambio. Con los 7 activos, cada uno usaría toda la cuenta.
3. Corre X0 como siempre, para que existan los soportes de BTCUSD.
4. Corre X1 con el registro (guarda en `resources/x1/logs/consola_*.log` lo que X1 imprime, que de otro modo se pierde):
   ```
   python scripts/X1_demo.py correr
   ```
   Se detiene con Ctrl+C como X1. Si lo reinicias, usa el mismo comando: cada corrida deja su propio archivo.

## Cuándo parar

No hay un plazo fijo: se para cuando se vieron los cuatro criterios (con BTCUSD, lo normal es de dos a cuatro días).

1. **Línea periódica** (cada 5000 s): `Tope de OA ... OA/cupo; equity ...`. Con equity 3.000 el cupo es 10. Las OA no pasan del cupo salvo tras un salto.
2. **Cupo lleno**: aparece `tope de OA (n OA, cupo c) — k OE eliminadas` y, mientras siga lleno, no hay OE nuevas.
3. **Cupo liberado**: al cerrar una OA, las OE vuelven a ponerse por la regla de siempre (con un ciclo de retraso si el cierre fue por pérdida máxima).
4. **Sin errores**: nada nuevo en `errores.log`, ni avisos `[X1] Error`, ni fallas de `account_info`.

Los criterios 1 y 4 se ven en las primeras horas; el 2 y el 3 dependen de que BTCUSD baje lo bastante para llenar el cupo. Si pasan unos 4 días sin que se llene, el tope no se probó y no conviene darlo por bueno: baja temporalmente el cupo en `config.py` (sin commitear) o avisa a Claude.

## Al terminar: el zip para Claude

Para revisar cuántos criterios van, sin parar X1 (en otra ventana) o con X1 detenido:

```
python scripts/X1_demo.py empaquetar
```

Imprime el chequeo y deja `resources/x1/entrega/demo_p2_AAAAMMDD_HHMM.zip`. Entrégale ese zip a Claude, entero: trae la consola, `errores.log`, los registros de cambios y de OE eliminadas por el bróker, el estado de la cuenta, las posiciones, las órdenes pendientes y los deals de MT5, la configuración vigente (`config.json` y `config.diff`) y `chequeo.txt`. No hace falta copiar ni pegar nada.

Puedes generar el zip varias veces mientras corre; cada uno queda con su hora.

Al terminar todo: `git restore scripts/config.py` antes de cambiar de rama. Detalle del tope y qué mirar: `docs/plans/x5v4_reglas_ordenes.md`.

## Actualización 2026-12-05: bug del equity 0.00 y qué hacer ahora

La primera corrida (2,3 h) no sirve para validar el tope: X1 leyó equity 0.00 al arrancar (MT5 sin sincronizar), el cupo salió 0 y canceló todas las OE; el chequeo lo contó como "cupo lleno". Ya está corregido (`cupo_de_valor` salta el ciclo si el equity es 0 o menos) y el chequeo cambió. Lo de arriba sigue valiendo, salvo lo que dice esta sección.

Qué hacer, en orden:

**1. Parar la corrida actual**: Ctrl+C en la ventana de `correr`.

**2. Traer el arreglo** (cuando Claude avise que la rama está subida). No pisa tu cambio local de `VALORES` en `scripts/config.py`:

```
git pull origin x5v4-p2-tope-oa
```

**3. Reiniciar X1** con el mismo comando. Se creará un `consola_*.log` nuevo; el anterior se queda y no estorba:

```
python scripts/X1_demo.py correr
```

Al arrancar pueden salir una o dos líneas `[X1] Error ... cuenta sin sincronizar`: es el caso arreglado y no cuenta como error. Si se repiten más allá de los primeros minutos, avisa a Claude.

**4. Dejarlo correr y mirar cada cierto tiempo** (al menos una vez al día), en otra ventana y con la terminal de MT5 abierta y con sesión iniciada (si no, el zip no trae estado de la cuenta ni deals):

```
python scripts/X1_demo.py empaquetar
```

Imprime una línea por prueba:

```
Prueba 1 (...): OK
Prueba 2 (...): No OK aún (tiempo estimado: 45.7 a 93.7 h, ...)
Prueba 3 (...): No OK aún (depende de la prueba 2)
Prueba 4 (...): OK
Resultado: 2 de 4 pruebas OK. Aún no entregues el zip: ...
```

Los tiempos son estimados: la prueba 2 depende de que BTCUSD baje hasta llenar el cupo (la guía habla de 2 a 4 días de corrida) y la 3 ocurre cuando cierre una OA después de eso.

**5. Entregar el zip solo cuando diga** `Resultado: 4 de 4 pruebas OK. Ya puedes entregarle el zip a Claude.` Mientras no, el zip se llama "de avance" y no hace falta mandarlo (si quieres que Claude revise algo antes, igual puedes pasárselo).

**6. Si la prueba 2 sigue sin pasar tras 96 h** de corrida, el comando lo avisa: baja temporalmente el cupo en `config.py` (sin commitear) y avisa a Claude, o simplemente avisa.

**7. Si la prueba 4 falla** (errores en `errores.log` o avisos `[X1] Error` distintos de "cuenta sin sincronizar"), avisa a Claude con el zip.

Al terminar todo sigue valiendo `git restore scripts/config.py` antes de cambiar de rama.
