# Windows: por qué ETH tiene las OE abajo y BTC ninguna

Foto del 2026-12-31 11:05 (demo, `X1 --hipotesis`): ETHUSD con 2 OA y 12 OE entre ~890 y ~990 USD con el precio en
1.638, y BTCUSD sin OE ni OA con el precio en 50.860. Según las hipótesis (ETH H051, BTC H055) debería haber OE justo
bajo el precio. El script deja a la vista qué hay en MT5 y quién canceló lo que falta. Solo lee: no envía ni cancela
órdenes, y se puede correr con X0 y X1 andando.

## Pasos (en Windows, desde `Alginvesting/`)

1. `git status` (para no perder cambios de Windows).
2. `git pull --ff-only`. Nunca `git reset --hard`.
3. `python scripts/windows/x1_oe_diagnostico.py` (toma unos minutos: recorre la historia de cada activo).
4. Traer `windows_x1_oe.zip` a la carpeta del repo en el Mac, sin descomprimirlo, y escribir "dejé el zip".

Desde la carpeta de arriba: `git -C Alginvesting status`, `git -C Alginvesting pull --ff-only` y
`python Alginvesting\scripts\windows\x1_oe_diagnostico.py`.

Por defecto mira BTCUSD y ETHUSD. Para otros: `--activos BTCUSD ETHUSD TSLA`.

## Qué trae el zip

- `diagnostico.txt`: cuenta (equity, margen usado y libre, órdenes y posiciones en total y por activo); por activo, las
  OE y OA de hoy con su hora, el margen que pide el bróker por una compra cerca del precio y por una lejana, el
  historial de órdenes de 3 días (cuáles se cancelaron y quién: X1 con su comentario, el bróker con el suyo, o el
  celular) y los tratos de 3 días.
- `chequeo.txt`: lo que X1 pondría ahora con la hipótesis vigente, y el cupo de OA.
- `info.txt`, los logs de X0 y X1 y el estado guardado de cada hipótesis.

## Qué se busca

- Si las OE cercanas al precio se cancelaron, y con qué comentario ("Liberacion por limite ordenes" es X1; "no money"
  es el bróker).
- Si el margen que pide el bróker por una compra lejana es mucho menor que por una cercana.
- Si Windows corre el commit esperado (`info.txt`), con el tope de OA (W5) incluido.
