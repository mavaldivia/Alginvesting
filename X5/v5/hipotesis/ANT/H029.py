HIPOTESIS = {
    'id': 'H029',
    'activo': 'ANT',
    'compara_con': 'H027',
    'cambio': 'Se mueve la fecha de partida con una espera antes de poner niveles: el rango visto tiene que llegar a 0, 20, 40 o 45 % del precio, con A en 1,75 o 1,875 USD (8 combinaciones). '
              'Lo demás es la ganadora de H027: 99 % de los niveles en la banda de 3 % bajo el precio y el resto parejo, 250 niveles al azar, pérdida máxima base de 2.400 USD que baja a la mitad con el precio en el 50 % de arriba del rango visto, Δ de 2 días, factor_B en 1 y nivel de riesgo 14. '
              'Cada combinación corre 68 semillas (544 corridas).',
    'mecanismo': 'ANT tiene 32 días y un solo camino de precios (cierre semanal de 87,8, 84,3, 125,0, 121,4 y 155,0 USD desde el 2026-11-22 hasta el 2026-12-20), y casi todo el 1,2 de H027 puede venir de la primera semana, cuando el precio baja de unos 100 a 77,8 USD el 2026-11-24. '
                 'El rango visto llega a 20 % el 2026-11-19 (con el precio en 96,7 USD) y a 40 y 45 % el 2026-11-24 (con el precio en 83,8 y 77,8 USD); en corridas de prueba la primera actualización de niveles es el 2026-11-18 sin espera, el 2026-11-20 con 20 %, el 2026-11-24 con 40 % y el 2026-11-25 con 45 %. '
                 'En H019 (grilla pareja y sin banda) esperar 45 % dio +0,007, o sea nada; con niveles al azar y la banda de 3 % no se ha probado, y con 20 a 45 % de espera lo que cambia es cuánto de la caída del 2026-11-19 al 11-24 se compra. '
                 'No se sabe si el resultado depende de partir antes o después de ese fondo; la prueba mide cuánto se mueve el puntaje con la fecha de partida, no busca una espera mejor: con un solo camino cualquier espera que suba se está ajustando a la caída de esa semana.',
    'comprobacion': 'La combinación sin espera y A en 1,75 USD es la de H027 otra vez (1,228; 4.297 USD, peor caída de 0,7 %; el promedio de sus 45 semillas fue 1,222) y tiene que dar parecido con 68 semillas. Mirar el promedio por espera (0, 20, 40 y 45 %) y por A, las compras, el valor final y la peor caída (pesa la mitad en el puntaje). '
                    'Si todas las esperas quedan a menos de 0,05 de diferencia, el resultado no depende de la primera semana; si alguna se separa más, ANT depende de la fecha de partida y su 1,2 no sirve como referencia. Cuenta como mejora una combinación sobre 1,333 (la grilla de H024) con 12 compras al año o más, aunque aquí no es el objetivo.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 1,75 o 1,875 USD', 'inicial': 1.75, 'rango': (1.75, 1.875), 'opciones': [1.75, 1.875]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad (1.200 USD)',
                        'inicial': 2400.0, 'rango': (1200.0, 2400.0)},
        'delta_h': {'regla': 'Cada 2 días', 'inicial': 48.0, 'rango': (48.0, 48.0)},
        'd': {'regla': 'Espera antes de poner niveles: "e40" espera a que el rango visto llegue a 40 % del precio; "e00" no espera. '
                       'El 99 % de los niveles va en la banda de 3 % bajo el precio y el resto parejo, al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 68, 'opciones': ['e00', 'e20', 'e40', 'e45']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = 0.50
PESO = 0.99
ANCHO = 0.03
RATIO_PM = 2


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 50 % de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - UMBRAL:
        pm = p.perdida_max / RATIO_PM
    espera = int(p.d[1:]) / 100
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < espera):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    return Ajuste(niveles=niveles, perdida_max=pm)
