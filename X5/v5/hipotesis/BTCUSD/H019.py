HIPOTESIS = {
    'id': 'H019',
    'activo': 'BTCUSD',
    'compara_con': 'H018',
    'cambio': 'Qué parte de los niveles va en el tramo y hasta dónde baja, con la pendiente de H017 (peso t + 0,1): '
              '80 % entre la mitad del precio y el precio (la ganadora de H017), 80 % entre el 30 % y el precio, 80 % '
              'entre el 70 % y el precio, 60 % entre la mitad y el precio y 95 % entre la mitad y el precio. El resto va '
              'pareja entre el mínimo y el máximo vistos. Lo demás igual a H017 (40 niveles, A 3, factor_B 0,2, pérdida '
              'máxima 400, Δ de 5 días), con los mismos 30 desfases.',
    'mecanismo': 'En H010, con el tramo parejo, la ganadora quedó en un máximo local: 80 % entre la mitad del precio '
                 'y el precio le ganó a 70 % y 30 % de piso y a 60 % y 90 % de parte. Después, en H017 y H018, la '
                 'pendiente cambió cómo se reparten los niveles dentro del tramo, y puede que el mejor ancho y la '
                 'mejor parte ya no sean los mismos. Digamos precio 60.000: el tramo de 30.000 a 60.000 con pendiente '
                 'pone la mitad de los niveles del tramo en los últimos 10.000 USD; uno de 18.000 a 60.000 estira la '
                 'cola hacia abajo y deja los niveles cerca del precio más espaciados, y uno de 42.000 a 60.000 los '
                 'junta más. No se sabe si el efecto de la pendiente depende del ancho o son cosas separadas. Si '
                 'ninguna opción le gana a la ganadora, la forma de H017 queda como máximo local en las tres '
                 'direcciones (pendiente, ancho y parte).',
    'comprobacion': 'La opción piso50_80 tiene que dar lo mismo que la opción creciente de H017 y H018, semilla por '
                    'semilla (promedio de 30: puntaje 0,322, 7.336 USD, 2.774 compras). Si no calza, la política está '
                    'mal. Para cada otra opción, promedio y error estándar de las 30 semillas contra piso50_80 '
                    '(pareado, misma semilla): mejora si la diferencia pasa de 2 errores estándar. Además, compras, OA '
                    'a la vez y peor caída promedio. 5 opciones por 30 semillas, 150 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 5 días; la primera vez se espera entre 1 hora y 5 días según el desfase',
                    'inicial': 120.0, 'rango': (1.0, 120.0)},
        'd': {'regla': 'Una parte (60, 80 o 95 %) de los niveles entre una fracción del precio (30, 50 o 70 %) y el '
                       'precio, con más peso cerca del precio (t + 0,1); el resto pareja entre el mínimo y el máximo '
                       'vistos. No hay azar en los niveles: la semilla de cada corrida (0 a 29) solo fija el desfase de '
                       'la primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 30,
              'opciones': ['piso50_80', 'piso30_80', 'piso70_80', 'piso50_60', 'piso50_95']},
    },
}

import numpy as np

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']

# (parte de los niveles que va en el tramo, fracción del precio donde empieza el tramo)
TRAMOS = {
    'piso50_80': (0.8, 0.5),
    'piso30_80': (0.8, 0.3),
    'piso70_80': (0.8, 0.7),
    'piso50_60': (0.6, 0.5),
    'piso50_95': (0.95, 0.5),
}


def _tramo(piso, precio):
    # t va de 0 (donde empieza el tramo) a 1 (el precio); el 0,1 deja algo de peso en el extremo menos denso.
    desde = piso * precio

    def forma(p):
        t = np.clip((p - desde) / (precio - desde), 0.0, 1.0)
        return np.where((p >= desde) & (p <= precio), t + 0.1, 0.0)
    return forma


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    parte, piso = TRAMOS[p.d]
    forma = niv.mezcla((parte, _tramo(piso, e.precio)), (1.0 - parte, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Desfase de k/30 de Δ, como en H015 a H018; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
