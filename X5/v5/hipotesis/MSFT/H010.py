HIPOTESIS = {
    'id': 'H010',
    'activo': 'MSFT',
    'compara_con': 'H009',
    'cambio': 'Cuántos niveles: 4, 6, 8, 12 y 20 (5 corridas). Lo demás igual a la ganadora de H009: grilla pareja entre el mínimo y '
              'el máximo vistos, A en 6 USD, factor_B en 0,2, pérdida máxima en 270 USD, regenerados cada 24 horas. Los 6 son '
              'la ganadora de H009 otra vez.',
    'mecanismo': 'En MSFT N salió de H004 (8, 6, 4, 3 y 2 niveles) cuando A era 3 USD, y con A en 6 no se volvió a mover. La '
                 'ganadora de H009 hace 15 compras al año, apenas sobre el mínimo de 12, y gana pocos USD por año (35, 213, 51, '
                 '47 y 112), así que el puntaje viene de la caída de 6,4 %, no del valor final. Ejemplo: con el rango visto de '
                 'unos 340 USD, 6 niveles quedan a 57 USD uno del otro; con 12 quedan a 28 USD y con 20 a 17 USD. Más niveles '
                 'es más compras y más OA a la vez (con 8 en H003 nunca hubo más de 8 OA), pero en H002 pasar de 40 a 6 niveles '
                 'bajó la caída de 35 % a 11 % porque con muchos niveles el tope se llenaba cerca del máximo. Lo que se mira es '
                 'si con A en 6 el punto de quiebre se movió: más compras sin que la caída suba, o menos compras y quedar bajo '
                 '12 al año. No se sabe cuánto es suerte: una sola corrida por N y un solo camino de precios.',
    'comprobacion': 'Los 6 tienen que dar lo mismo que la ganadora de H009 (3.458 USD, peor caída de 6,4 % y puntaje 0,857); si no '
                    'calza, la política está mal. Cuenta como mejora un N que supere ese puntaje y opere 12 compras al año o '
                    'más. Mirar compras al año, máximo de OA, valor final y peor caída. Si el ganador queda en 20, la siguiente '
                    'lo pasa otra vez; si queda en 4, ya está cerca del borde de H004 (2 niveles).',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': '4, 6, 8, 12 o 20 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 6,
              'rango': (4, 20), 'opciones': [4, 6, 8, 12, 20]},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 270 USD', 'inicial': 270.0, 'rango': (270.0, 270.0)},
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
