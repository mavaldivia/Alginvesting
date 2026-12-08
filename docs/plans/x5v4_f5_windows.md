# X5V4-F5 — Probar el límite de órdenes de X1 en Windows (cuenta demo)

**Resultado (2026-12-07): `OK`** con `--tope 1100` (límite 1024, retcode 10040; los dos casos pasan). F5 quedó unido a `master`.

Qué se prueba: con la cuenta en el límite de órdenes del bróker, X1 cancela la OE más lejana solo si la nueva está más cerca (caso 1), y si la nueva es la más lejana no cancela nada y la deja en O0 (caso 2). Dura minutos y se hace **antes de partir `[X5V4-P5]`**, con una sola cosa corriendo en Windows.

Qué hace el script `scripts/X1_prueba_f5.py`: llena la cuenta de OE de prueba lejos del precio de BTCUSD (entre el 40 y el 60 % del precio, nunca se ejecutan) hasta que el bróker rechaza una nueva; ahí llama a `crear_ordenes_espera` de X1 dos veces (soporte al 80 % del precio y soporte al 20 %); mide el número del límite y el retcode real del rechazo; borra todo lo que puso. Solo corre en cuenta demo.

Windows, con MT5 abierto en la cuenta demo:

1. Detén X1 (Ctrl+C) y la demo si estaba corriendo: X1 repondría y podaría las OE de prueba.
2. Cambia a la rama:
   ```
   git fetch origin
   git switch x5v4-f5-codigo
   git pull
   ```
3. Corre la prueba. Si la cuenta ya tiene OE (las que deja X1 al detenerse), agrega `--eliminar-previas`: borra solo buy limit y X1 las repone al arrancar; no toca las posiciones abiertas (OA).
   ```
   python scripts/X1_prueba_f5.py --eliminar-previas --tope 1100
   ```
   Pide escribir `SI` para confirmar. Pone órdenes de a una. En la demo actual el límite es 1024 (pendientes más posiciones) y el tope por defecto (1000) se queda corto: usa `--tope 1100`. Tarda unos 15 minutos.
4. Al terminar imprime `Veredicto: ...` y deja `resources/x1/logs/prueba_f5_AAAAMMDD_HHMMSS.json`. Entrégale ese archivo a Claude entero (más la consola si hubo errores).
5. Si la corrida se corta a medias (Ctrl+C, MT5 caído), borra lo que quedó con:
   ```
   python scripts/X1_prueba_f5.py --limpiar
   ```
6. Vuelve a `master` para la demo (`git switch master`); F5 se une a `master` después de revisar el informe.

## Diagnóstico corto

Si el caso 1 falla (X1 no cancela nada), corre `python scripts/X1_prueba_f5.py --diagnostico --eliminar-previas` (segundos, X1 detenido, no llena la cuenta): pone 5 OE de prueba, llama a `liberar_orden_lejana` y deja en el JSON qué ve X1 (LOTAJES, mercado abierto, distancias) y el retcode exacto de cada `order_send`. Entrégale el JSON a Claude.

## Cómo leer el veredicto

- `OK`: los dos casos pasaron y la cuenta quedó limpia. F5 se une a `master`.
- `NO OK: el bróker rechaza con retcode X, no 10040`: X1 solo reacciona al 10040, así que F5 (y el manejo del límite de antes) no se ejercita con este bróker. Se avisa a Claude: hay que cambiar el retcode que X1 reconoce.
- `NO OK: el bróker no rechazó ninguna OE nueva`: no se encontró el límite con 1000 órdenes de prueba; no hay nada que probar y F5 no tiene efecto en la práctica (`--tope` sube el máximo).
- `NO OK: fallan caso 1 / caso 2`: X1 no se comportó como se esperaba; el JSON trae qué canceló, qué puso y qué bloqueó en cada caso.
- `sin_borrar` con tickets en el JSON: quedaron OE de prueba; usa `--limpiar`.
