HIPOTESIS = {
    'id': 'H017',
    'activo': 'BTCUSD',
    'compara_con': 'H016',
    'cambio': 'Cómo se reparte el 80 % que va entre la mitad del precio y el precio: parejo (la ganadora de H015), más '
              'denso cerca del precio o más denso lejos de él. El otro 20 % sigue pareja entre el mínimo y el máximo '
              'vistos. Lo demás igual a la ganadora de H015 (40 niveles, A 3, factor_B 0,2, pérdida máxima 400, Δ de 5 '
              'días), con los mismos 30 desfases.',
    'mecanismo': 'En H010 se movió el ancho del tramo y la parte que se junta en él, y la ganadora quedó en un máximo '
                 'local: no se movió cómo se reparten los niveles dentro del tramo, que siempre fue parejo. Digamos '
                 'precio 60.000 y tramo de 30.000 a 60.000 con 32 niveles: parejo deja uno cada 940 USD; más denso '
                 'cerca del precio puede dejar uno cada 500 USD cerca de 60.000 y uno cada 1.500 cerca de 30.000, y '
                 'más denso lejos al revés. Cerca del precio las OE se llenan más seguido (más compras, más '
                 'exposición); lejos del precio atrapan caídas fuertes. En H016 se vio que lo parejo importa, así que '
                 'no se sabe si una pendiente ayuda o rompe lo que lo parejo daba.',
    'comprobacion': 'La opción "plano" tiene que dar lo mismo que la combinación de Δ de 5 días de H015 y la opción '
                    'regular de H016, semilla por semilla (promedio de 30: puntaje 0,270, 6.858 USD, 2.170 compras). Si '
                    'no calza, la política está mal. Para cada otra opción, promedio y error estándar de las 30 '
                    'semillas contra "plano": mejora si la diferencia pasa de 2 errores estándar. Además, compras y OA '
                    'a la vez. 3 opciones por 30 semillas, 90 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 5 días; la primera vez se espera entre 1 hora y 5 días según el desfase',
                    'inicial': 120.0, 'rango': (1.0, 120.0)},
        'd': {'regla': '80 % de los niveles entre la mitad del precio y el precio, parejo (plano), más denso cerca del '
                       'precio (creciente) o más denso lejos de él (decreciente); el resto pareja entre el mínimo y '
                       'el máximo vistos. No hay azar en los niveles: la semilla de cada corrida (0 a 29) solo fija el '
                       'desfase de la primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 30, 'opciones': ['plano', 'creciente', 'decreciente']},
    },
}

import numpy as np

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']


def _tramo(perfil, precio):
    # Entre la mitad del precio y el precio. t va de 0 (la mitad del precio) a 1 (el precio). El 0,1 deja algo de peso en
    # el extremo menos denso para que ningún nivel quede sin tramo.
    if perfil == 'plano':
        return niv.tramo(0.5 * precio, precio)

    def forma(p):
        t = np.clip((p - 0.5 * precio) / (0.5 * precio), 0.0, 1.0)
        w = t + 0.1 if perfil == 'creciente' else 1.1 - t
        return np.where((p >= 0.5 * precio) & (p <= precio), w, 0.0)
    return forma


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    forma = niv.mezcla((0.8, _tramo(p.d, e.precio)), (0.2, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Desfase de k/30 de Δ, como en H015 y H016; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
