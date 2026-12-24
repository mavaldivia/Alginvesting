HIPOTESIS = {
    'id': 'H003',
    'activo': 'ANT',
    'compara_con': 'H002',
    'cambio': 'Pérdida máxima en 400, 550, 800 y 1.200 USD (4 corridas); lo demás igual a H002: A en 1,5, factor_B en 0,5, '
              'grilla de 180 niveles regenerada cada 24 horas. La de 400 es la ganadora de H002 otra vez.',
    'mecanismo': 'En H002 el puntaje subió cada vez que subió la pérdida máxima (de -3,23 con 30 a 0,65 con 400) y la de 400 '
                 'es lo más alto que se probó. Como stop no actúa: ANT compró entre 96,70 y 141,06 y con 400 USD el precio '
                 'tendría que caer bajo cero, así que solo pesa en el cupo de OA (0,85 x cuenta / pérdida máxima por lote). '
                 'Subirla deja menos compras (793 con 30, 275 con 400) y menos caída (de 72,5 % a 5,5 %), a costa de valor '
                 'final (de 3.683 con 200 a 3.419 con 400). Ejemplo: con 3.000 USD caben unas 6 OA con 400 y 3 con 800. '
                 'No se sabe dónde el cupo ya deja de comprar lo que da la ganancia, y son 32 días con un solo camino de '
                 'precios: la diferencia puede ser suerte.',
    'comprobacion': 'La de 400 tiene que dar lo mismo que la ganadora de H002 (3.419 USD, peor caída de 5,5 % y puntaje '
                    '0,649). Cuenta como mejora un valor que supere ese puntaje. Si la ganadora queda en 1.200, la '
                    'siguiente lo pasa otra vez. Si la diferencia entre valores es menos de 50 USD de valor final y menos '
                    'de un punto de caída, no se separa de la suerte y la siguiente repite la mejor con niveles al azar y '
                    '10 semillas o más. Sin azar, cada valor es una corrida.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 1,5 USD', 'inicial': 1.5, 'rango': (1.5, 1.5)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 400, 550, 800 o 1.200 USD', 'inicial': 400.0,
                        'rango': (400.0, 1200.0), 'opciones': [400.0, 550.0, 800.0, 1200.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Grilla equidistante entre el mínimo y el máximo vistos', 'azar': False, 'semilla': None},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles)
