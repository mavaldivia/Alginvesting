HIPOTESIS = {
    'id': 'H004',
    'activo': 'ETHUSD',
    'compara_con': 'H003',
    'cambio': 'factor_B en 0,05, 0,075, 0,1, 0,125, 0,15 y 0,2 (6 corridas); lo demás igual a la mejor de H003: grilla de '
              '180 niveles regenerada cada 24 horas, A en 6 USD y pérdida máxima en 200 USD. La de 0,2 es la ganadora de '
              'H003 otra vez.',
    'mecanismo': 'En H003 el puntaje subió casi cada vez que bajó factor_B: de 0,7 a 0,2 fue de -0,957 a -0,760 y el valor '
                 'final de 0,5 a 0,2 pasó de 1.014 a 1.089 USD. Como el mejor valor (0,2) es el más bajo de lo probado, no '
                 'se sabe si más abajo sigue mejorando o se da vuelta. Con A de 6, factor_B de 0,2 deja el stop a 1,2 USD '
                 'del precio; con 0,1 queda a 0,6 USD y con 0,05 a 0,3 USD. Más pegado asegura más cada vez que se activa '
                 '(5,4 USD con 0,1 contra 4,8 con 0,2), pero cualquier retroceso chico lo saca y se cierra una ganancia que '
                 'podía seguir. El spread de ETHUSD es 0,7 USD, así que bajo 0,3 USD de B el stop queda dentro del ruido. '
                 'No bajo de 0,05 porque B se iría bajo 0,25 USD y MT5 se satura de solicitudes. Con factor_B menor se '
                 'cierran más trailing stops chicos, y la cuenta sigue dependiendo de los 19 cierres por pérdida máxima '
                 'de H000 (-3.815 USD): no se sabe cuánto de la mejora de H003 viene de asegurar más ganancia y cuánto de '
                 'salir antes de una caída.',
    'comprobacion': 'La de 0,2 tiene que dar lo mismo que la ganadora de H003 (1.089 USD y peor caída de 66,5 %); si no '
                    'calza, la política está mal. Cuenta como mejora un factor_B que suba el puntaje contra H003 (-0,760). '
                    'Si la ganadora queda en 0,05, que es el borde de este tramo, sigue otra hipótesis más abajo hasta el '
                    'piso de B. No hay azar: cada valor es una corrida y no se sabe cuánto de la diferencia es suerte de la '
                    'grilla.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'factor_B de 0,05, 0,075, 0,1, 0,125, 0,15 o 0,2', 'inicial': 0.2, 'rango': (0.05, 0.2),
                     'opciones': [0.05, 0.075, 0.1, 0.125, 0.15, 0.2]},
        'perdida_max': {'regla': 'Siempre 200 USD', 'inicial': 200.0, 'rango': (200.0, 200.0)},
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
