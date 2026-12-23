HIPOTESIS = {
    'id': 'H017',
    'activo': 'ETHUSD',
    'compara_con': 'H011',
    'cambio': 'factor_B en 0,2, 0,5, 1, 2 y 4 con A en 6 y en 24 USD (10 corridas); lo demás igual a la combinación sin filtro '
              'de H011: 180 niveles en la mitad de abajo del rango visto, regenerados cada 12 horas y pérdida máxima en 1.000 '
              'USD (1 OA a la vez). Con A de 6 y factor_B de 0,2 es esa combinación otra vez.',
    'mecanismo': 'En H003 un factor_B menor mejoró el puntaje, pero eran 7 OA a la vez y 19 cortes que se llevaban todo. Ahora '
                 'hay 1 OA a la vez, sin cortes, y las compras caen en el 50 % de abajo del rango: lo que hay es una OA que, '
                 'o cierra con unos 6 USD, o queda colgada. Con factor_B de 0,2 el stop queda a 1,2 USD (12 USD de precio con '
                 '0,1 ETH) del precio y saca la OA apenas retrocede; con factor_B de 2 queda a 12 USD (120 USD de precio) '
                 'y, como es más que A, puede quedar bajo el precio de compra y cerrar con pérdida, pero deja correr una '
                 'subida larga como la de 2024. Con 1 OA a la vez no se sabe cuánto da una compra que corre: si cada cierre '
                 'pasa de 6 a 30 USD, 65 compras serían +1.000 USD y no +378. Con A de 24 USD, cada OA necesita subir 24 USD '
                 '(240 USD de precio) antes de que el stop empiece a seguirla, y en H010 eso dejó 16 compras y la caída en '
                 '7,4 %. La política es la misma de H011; solo cambian A y factor_B.',
    'comprobacion': 'Con A de 6 y factor_B de 0,2 tiene que dar lo mismo que la combinación sin filtro de H011 (3.253 USD, caída '
                    'de 9,6 %, 65 compras); si no calza, la política está mal. Mirar el valor de cada cierre por trailing stop y '
                    'si aparecen cierres con pérdida cuando factor_B pasa de 1. Cuenta como mejora una combinación que suba el '
                    'puntaje contra 0,560 y, para superar la mejor de H006 (0,650, que no opera), la cuenta tiene que ganar '
                    'plata con menos caída. Si la ganadora cae en factor_B de 4, el borde, sigue otra hipótesis. No hay azar: '
                    'cada combinación es una corrida.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 6 o 24 USD', 'inicial': 6.0, 'rango': (6.0, 24.0), 'opciones': [6.0, 24.0]},
        'factor_b': {'regla': 'factor_B de 0,2, 0,5, 1, 2 o 4', 'inicial': 0.2, 'rango': (0.2, 4.0),
                     'opciones': [0.2, 0.5, 1.0, 2.0, 4.0]},
        'perdida_max': {'regla': 'Siempre 1.000 USD', 'inicial': 1000.0, 'rango': (1000.0, 1000.0)},
        'delta_h': {'regla': 'Cada 12 horas', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'd': {'regla': 'Niveles parejos entre el mínimo visto y ese mínimo más la mitad del rango visto', 'azar': False,
              'semilla': None},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    hasta = e.minimo + 0.5 * (e.maximo - e.minimo)
    forma = niv.tramo(e.minimo, hasta)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
