HIPOTESIS = {
    'id': 'H001',
    'activo': 'BTCUSD',
    'compara_con': 'H000',
    'cambio': 'Δ de 7 días (168 horas) en vez de 24 horas; lo demás igual a H000: grilla equidistante de 180 niveles '
              'entre el mínimo y el máximo vistos, con los parámetros de la demo fijos en el tiempo.',
    'mecanismo': 'Regenerar los niveles una vez por semana en vez de todos los días deja las OE esperando más tiempo en su '
                 'lugar y se reemplazan menos veces. Con menos reemplazos hay menos compras que se pierden por mover el nivel '
                 'justo antes de que el precio llegue, pero la grilla sigue más atrasada respecto de un precio que se mueve.',
    'comprobacion': 'Menos actualizaciones con cambio que en H000 (unas 1/7 de las de H000). Si el valor final y la peor '
                    'caída no se mueven más de lo que mueve la semilla, regenerar a diario no aporta nada.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 250 USD', 'inicial': 250.0, 'rango': (250.0, 250.0)},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Grilla equidistante entre el mínimo y el máximo vistos', 'azar': False, 'semilla': None},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(HIPOTESIS['reglas']['n']['inicial'], e.minimo, e.maximo, oa=e.niveles_oa).niveles)
