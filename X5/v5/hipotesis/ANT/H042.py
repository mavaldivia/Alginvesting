HIPOTESIS = {
    'id': 'H042',
    'activo': 'ANT',
    'compara_con': 'H041',
    'cambio': 'Δ, los días entre regeneraciones de los niveles, deja de ser fijo y pasa a depender del ATR de 14 horas como porcentaje del precio en cada regeneración. Ejemplo: con el precio en 100 y un ATR de 3 USD, el ATR es 3 % del precio; con un umbral de 2,5 % el Δ siguiente es el de ATR alto, y con 2 USD (2 %) es el de ATR bajo. Umbrales de 2,0, 2,5 y 3,0 %. Pares de Δ en días (con ATR alto y con ATR bajo): cuatro con el Δ más corto con ATR alto (1 y 2, 1 y 4, 2 y 4, 3 y 4), cuatro al revés como placebo (2 y 1, 4 y 1, 4 y 2, 4 y 3) y dos de control con Δ fijo de 2 y de 4 días. Siete fechas de partida (11-17, 11-18, 11-19, 11-20, 11-23, 11-24 y 11-25), N de 235 o 250 y pérdida máxima base de 1.800 o 2.400 USD: 728 corridas. Lo demás es H041: banda de 3 % bajo el precio con el 95 % de los niveles, A de 1,4 % del precio con piso de 1,5 USD, factor_B en 1, pérdida máxima a la mitad con el precio en el 50 % de arriba del rango visto y nivel de riesgo 0.',
    'mecanismo': 'Los niveles de ANT quedan en una banda de 3 % bajo el precio. Si el precio baja de la banda, los niveles quedan arriba y no compran hasta la regeneración siguiente; si sube, quedan lejos. Cuánto aguanta una grilla ahí depende de cuánto se mueve el precio. Una lectura posible, no medida, es que con ATR alto conviene regenerar antes y con ATR bajo se puede esperar. El ATR de 14 horas como porcentaje del precio, en la primera vela de cada día (25 días de mercado, del 11-17 al 12-22), va de 1,30 a 4,69 %, con mediana de 2,28 %; pasa de 2,5 % en 8 de los 9 primeros días (hasta el 11-30) y en 2 de los 16 siguientes. Con 25 días la volatilidad y la fecha van juntas, así que un umbral de ATR puede ser solo un corte por fecha y no se puede separar una cosa de la otra. Lo que ya se sabe de Δ en ANT (L017 y L038): con 1 día ninguna celda pasa de 3.427 USD, y con 2, 3 o 4 días el valor alto depende de la fase del reloj (la fecha de partida) y no del Δ. Comprobación antes de correr (N de 250, pérdida máxima base de 2.400 USD, umbral de 2,5 %, las 7 fechas; valor final promedio y entre paréntesis el mínimo, en USD): Δ fijo de 2 días 4.212 (3.437) y Δ fijo de 4 días 3.617 (3.068); ATR alto 2 y bajo 4 días 4.058 (3.069), 1 y 4 días 3.073 (3.069) y 1 y 2 días 3.441 (3.437); placebo 4 y 2 días 4.212 (3.437) y 4 y 1 días 3.431 (3.420). Con esa comprobación el Δ por ATR no supera al Δ fijo de 2 días, y poner 1 día con ATR alto hunde las 7 fechas; no se sabe todavía si cambia con otros umbrales. Un solo camino de precios.',
    'comprobacion': 'El control es H041 (1,387; 4.800 USD, Δ de 4 días y partida del 11-20) y los dos Δ fijos de esta misma hipótesis (2 y 4 días). Cuenta como mejora una combinación con puntaje sobre 1,387 y 12 compras al año o más. Mirar el promedio y el mínimo por par de Δ y por umbral, y cuántas de las 7 fechas pasan de 4.000 USD (con Δ fijo de 2 días son 4 de 7 en la comprobación), no solo la mejor combinación. Si un par con el Δ más corto con ATR alto supera al Δ fijo de 2 días en promedio y en mínimo, y su par al revés (placebo) no, hay una señal de que el ATR dice algo; si el placebo da igual o más, no hay señal y Δ queda como una cuestión de fase.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'De 235 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [235, 250]},
        'a': {'regla': 'A es el mayor entre 1,5 USD y 1,4 % del precio, recalculado en cada regeneración', 'inicial': 1.5, 'rango': (1.5, 6.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 1.800 o 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad (900 a 1.200 USD)',
                        'inicial': 2400.0, 'rango': (900.0, 2400.0), 'opciones': [1800.0, 2400.0]},
        'delta_h': {'regla': 'De 1 a 4 días según el ATR en cada regeneración (la primera usa 2 días; el resto se decide en d)', 'inicial': 48.0, 'rango': (24.0, 96.0)},
        'd': {'regla': 'Δ según el ATR: "u25_14@2026-11-20" mira el ATR de 14 horas como porcentaje del precio en cada regeneración; con 2,5 % o más el Δ siguiente es de 1 día y con menos de 2,5 % de 4 días (las dos cifras son los días: "14" = 1 y 4); y no se ponen niveles hasta el 2026-11-20. "u25_22" y "u25_44" son Δ fijo de 2 y de 4 días. Banda de 3 % bajo el precio, A de 1,4 % del precio (el mayor entre eso y 1,5 USD) recalculado en cada regeneración; el 95 % de los niveles va en la banda y el resto parejo; los niveles son una grilla pareja, sin azar',
              'azar': False, 'semilla': None, 'opciones': ['u20_14@2026-11-17', 'u20_14@2026-11-18', 'u20_14@2026-11-19', 'u20_14@2026-11-20', 'u20_14@2026-11-23', 'u20_14@2026-11-24', 'u20_14@2026-11-25', 'u20_12@2026-11-17', 'u20_12@2026-11-18', 'u20_12@2026-11-19', 'u20_12@2026-11-20', 'u20_12@2026-11-23', 'u20_12@2026-11-24', 'u20_12@2026-11-25', 'u20_24@2026-11-17', 'u20_24@2026-11-18', 'u20_24@2026-11-19', 'u20_24@2026-11-20', 'u20_24@2026-11-23', 'u20_24@2026-11-24', 'u20_24@2026-11-25', 'u20_34@2026-11-17', 'u20_34@2026-11-18', 'u20_34@2026-11-19', 'u20_34@2026-11-20', 'u20_34@2026-11-23', 'u20_34@2026-11-24', 'u20_34@2026-11-25', 'u20_21@2026-11-17', 'u20_21@2026-11-18', 'u20_21@2026-11-19', 'u20_21@2026-11-20', 'u20_21@2026-11-23', 'u20_21@2026-11-24', 'u20_21@2026-11-25', 'u20_41@2026-11-17', 'u20_41@2026-11-18', 'u20_41@2026-11-19', 'u20_41@2026-11-20', 'u20_41@2026-11-23', 'u20_41@2026-11-24', 'u20_41@2026-11-25', 'u20_42@2026-11-17', 'u20_42@2026-11-18', 'u20_42@2026-11-19', 'u20_42@2026-11-20', 'u20_42@2026-11-23', 'u20_42@2026-11-24', 'u20_42@2026-11-25', 'u20_43@2026-11-17', 'u20_43@2026-11-18', 'u20_43@2026-11-19', 'u20_43@2026-11-20', 'u20_43@2026-11-23', 'u20_43@2026-11-24', 'u20_43@2026-11-25', 'u25_14@2026-11-17', 'u25_14@2026-11-18', 'u25_14@2026-11-19', 'u25_14@2026-11-20', 'u25_14@2026-11-23', 'u25_14@2026-11-24', 'u25_14@2026-11-25', 'u25_12@2026-11-17', 'u25_12@2026-11-18', 'u25_12@2026-11-19', 'u25_12@2026-11-20', 'u25_12@2026-11-23', 'u25_12@2026-11-24', 'u25_12@2026-11-25', 'u25_24@2026-11-17', 'u25_24@2026-11-18', 'u25_24@2026-11-19', 'u25_24@2026-11-20', 'u25_24@2026-11-23', 'u25_24@2026-11-24', 'u25_24@2026-11-25', 'u25_34@2026-11-17', 'u25_34@2026-11-18', 'u25_34@2026-11-19', 'u25_34@2026-11-20', 'u25_34@2026-11-23', 'u25_34@2026-11-24', 'u25_34@2026-11-25', 'u25_21@2026-11-17', 'u25_21@2026-11-18', 'u25_21@2026-11-19', 'u25_21@2026-11-20', 'u25_21@2026-11-23', 'u25_21@2026-11-24', 'u25_21@2026-11-25', 'u25_41@2026-11-17', 'u25_41@2026-11-18', 'u25_41@2026-11-19', 'u25_41@2026-11-20', 'u25_41@2026-11-23', 'u25_41@2026-11-24', 'u25_41@2026-11-25', 'u25_42@2026-11-17', 'u25_42@2026-11-18', 'u25_42@2026-11-19', 'u25_42@2026-11-20', 'u25_42@2026-11-23', 'u25_42@2026-11-24', 'u25_42@2026-11-25', 'u25_43@2026-11-17', 'u25_43@2026-11-18', 'u25_43@2026-11-19', 'u25_43@2026-11-20', 'u25_43@2026-11-23', 'u25_43@2026-11-24', 'u25_43@2026-11-25', 'u30_14@2026-11-17', 'u30_14@2026-11-18', 'u30_14@2026-11-19', 'u30_14@2026-11-20', 'u30_14@2026-11-23', 'u30_14@2026-11-24', 'u30_14@2026-11-25', 'u30_12@2026-11-17', 'u30_12@2026-11-18', 'u30_12@2026-11-19', 'u30_12@2026-11-20', 'u30_12@2026-11-23', 'u30_12@2026-11-24', 'u30_12@2026-11-25', 'u30_24@2026-11-17', 'u30_24@2026-11-18', 'u30_24@2026-11-19', 'u30_24@2026-11-20', 'u30_24@2026-11-23', 'u30_24@2026-11-24', 'u30_24@2026-11-25', 'u30_34@2026-11-17', 'u30_34@2026-11-18', 'u30_34@2026-11-19', 'u30_34@2026-11-20', 'u30_34@2026-11-23', 'u30_34@2026-11-24', 'u30_34@2026-11-25', 'u30_21@2026-11-17', 'u30_21@2026-11-18', 'u30_21@2026-11-19', 'u30_21@2026-11-20', 'u30_21@2026-11-23', 'u30_21@2026-11-24', 'u30_21@2026-11-25', 'u30_41@2026-11-17', 'u30_41@2026-11-18', 'u30_41@2026-11-19', 'u30_41@2026-11-20', 'u30_41@2026-11-23', 'u30_41@2026-11-24', 'u30_41@2026-11-25', 'u30_42@2026-11-17', 'u30_42@2026-11-18', 'u30_42@2026-11-19', 'u30_42@2026-11-20', 'u30_42@2026-11-23', 'u30_42@2026-11-24', 'u30_42@2026-11-25', 'u30_43@2026-11-17', 'u30_43@2026-11-18', 'u30_43@2026-11-19', 'u30_43@2026-11-20', 'u30_43@2026-11-23', 'u30_43@2026-11-24', 'u30_43@2026-11-25', 'u25_22@2026-11-17', 'u25_22@2026-11-18', 'u25_22@2026-11-19', 'u25_22@2026-11-20', 'u25_22@2026-11-23', 'u25_22@2026-11-24', 'u25_22@2026-11-25', 'u25_44@2026-11-17', 'u25_44@2026-11-18', 'u25_44@2026-11-19', 'u25_44@2026-11-20', 'u25_44@2026-11-23', 'u25_44@2026-11-24', 'u25_44@2026-11-25']},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = 0.50
PESO = 0.95
RATIO_PM = 2
ANCHO = 0.03
PCT_A = 0.014


def _atr(e):
    """ATR de 14 horas en USD de X3 (atr_14); None si aún no lo trae."""
    v = e.mercado.get('atr_14') if e.mercado else None
    if v is None or v != v:
        return None
    return float(v)


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    cuerpo, fecha = p.d.split('@')
    umbral_txt, par = cuerpo[1:].split('_')
    a = max(p.a, PCT_A * e.precio)
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 50 % de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - UMBRAL:
        pm = p.perdida_max / RATIO_PM
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(a=a, perdida_max=pm)
    ancho = ANCHO
    atr = _atr(e)
    # Sin ATR (las primeras horas) queda el Δ de abajo.
    alto = atr is not None and atr / e.precio * 100 >= int(umbral_txt) / 10
    delta_h = 24.0 * int(par[0] if alto else par[1])
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles, a=a, perdida_max=pm,
                  delta_h=delta_h)
