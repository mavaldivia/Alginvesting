HIPOTESIS = {
    'id': 'H014',
    'activo': 'ETHUSD',
    'compara_con': 'H011',
    'cambio': 'Pérdida máxima en 250, 300, 400, 500, 750 y 1.000 USD (6 corridas) con la mitad de abajo del rango visto; lo '
              'demás igual a la combinación sin filtro de H011: 180 niveles regenerados cada 12 horas, A en 6 USD y factor_B '
              'en 0,2. Con 1.000 USD es esa combinación otra vez.',
    'mecanismo': 'En H005 y H006 subir la pérdida máxima mejoró el puntaje sobre todo porque bajaba el tope de OA (cupo = '
                 '0,5 x cuenta / pérdida máxima: 1.000 USD deja 1 OA, 750 deja 2, 500 deja 3, 400 deja 3, 300 deja 5, 250 '
                 'deja 6). Pero eso fue con los niveles repartidos en todo el rango. En H008, con el 50 % de abajo, 500 USD '
                 'dio 3.602 USD con caída de 28,8 % (puntaje 0,349) y 1.000 USD dio 3.244 USD con 9,7 % (0,558), pero no se '
                 'miraron los valores intermedios ni los de abajo, donde la pérdida máxima sí corta: con 0,1 ETH, una '
                 'caída de 2.500 USD de precio es 250 USD de pérdida. Con 250 la OA de enero de 2022 se corta al llegar a '
                 '1.260 USD en vez de quedar abierta hasta marzo de 2024, así que se pierde 250 USD en vez de bajar 250 '
                 'flotando y recuperar. No se sabe si esos cortes y las compras que siguen salen mejor o peor que '
                 'esperar. Se trata de ver dónde queda el equilibrio entre ganar más con más OA y la caída.',
    'comprobacion': 'La de 1.000 USD tiene que dar lo mismo que la combinación sin filtro de H011 (3.253 USD, caída de 9,6 %, 65 '
                    'compras) y la de 500 lo mismo que la de H008 con 500 (3.602 USD, caída de 28,8 %); si no calza, la '
                    'política está mal. Mirar el máximo de OA a la vez y cuántas compras hay con cada valor. Cuenta como '
                    'mejora una pérdida máxima que suba el puntaje contra 0,560 y, para superar la mejor de H006 (0,650, que '
                    'no opera), la cuenta tiene que ganar plata con menos caída. Si la ganadora cae en 250, el borde, sigue '
                    'otra hipótesis. No hay azar: cada valor es una corrida.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Pérdida máxima de 250, 300, 400, 500, 750 o 1.000 USD', 'inicial': 1000.0,
                        'rango': (250.0, 1000.0), 'opciones': [250.0, 300.0, 400.0, 500.0, 750.0, 1000.0]},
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
