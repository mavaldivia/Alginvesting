# X5V4-P2 — Probar X1 con tope de OA en Windows (cuenta demo)

Windows, con MT5 en la cuenta demo:

1. Cambia a la rama:
   ```
   git fetch origin
   git switch x5v4-p2-tope-oa
   ```
2. Para la demo solo de BTCUSD, deja `VALORES = ['BTCUSD']` en `scripts/config.py:39`. No commitees ese cambio. Con los 7 activos, cada uno usaría toda la cuenta.
3. Corre X0 como siempre, para que existan los soportes de BTCUSD.
4. Corre X1:
   ```
   python scripts/X1_trading.py
   ```

Qué mirar en la consola de X1:
- Cada 5000 s sale `Tope de OA ... OA/cupo; equity ...`. Con equity 3.000 el cupo es 10.
- Al llegar al cupo aparece `tope de OA (n OA, cupo c) — k OE eliminadas`, y no debe haber OE nuevas mientras siga lleno.
- Al cerrar una OA, las OE vuelven a ponerse por la regla de siempre.

Al terminar: `git restore scripts/config.py` antes de cambiar de rama. Detalle del tope y qué mirar: `docs/plans/x5v4_reglas_ordenes.md`.
