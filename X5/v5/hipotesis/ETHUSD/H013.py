HIPOTESIS = {
    'id': 'H013',
    'activo': 'ETHUSD',
    'compara_con': 'H011',
    'cambio': 'N en 10, 30, 60, 180, 360 y 720 niveles (6 corridas) en la mitad de abajo del rango visto; lo demás igual a la '
              'combinación sin filtro de H011: regenerados cada 12 horas, A en 6 USD, factor_B en 0,2 y pérdida máxima en '
              '1.000 USD. Con 180 es esa combinación otra vez.',
    'mecanismo': 'En H009 las compras repiten los mismos pocos niveles (2.484,83, 2.494,24 y 2.919,60 USD) y se cierran con unos '
                 '6 USD. Con 180 niveles en la mitad de abajo del rango, que ronda los 1.500 USD de ancho, quedan separados '
                 'unos 8 USD: la OA sale cuando el precio sube 6 USD de ganancia (unos 60 USD de precio con 0,1 ETH), y entre '
                 'un nivel y el siguiente hay menos que eso. Con 10 niveles quedarían a unos 150 USD de precio uno del otro: '
                 'se compra menos veces, y más abajo en cada caída. Con 720 hay un nivel cada 2 USD y, como las OA cuentan '
                 'dentro de N, casi no cambia: con 1 OA a la vez solo importa el primer nivel que toca el precio. En H010 '
                 'cambiar A movió las compras de 242 a 7 sin mover el puntaje; no se sabe si N mueve algo o solo mueve el '
                 'nivel exacto donde se entra. La grilla de BTCUSD usa 180 de partida; no se sabe cuál es el '
                 'número bueno para ETHUSD.',
    'comprobacion': 'La de 180 tiene que dar lo mismo que la combinación sin filtro de H011 (3.253 USD, caída de 9,6 %, 65 '
                    'compras); si no calza, la política está mal. Mirar cuántas compras hay con cada N. Cuenta como mejora un N '
                    'que suba el puntaje contra 0,560 y, para superar la mejor de H006 (0,650, que no opera), la cuenta tiene '
                    'que ganar plata con menos caída. Si la ganadora cae en 10 o 720, los bordes, sigue otra hipótesis. No '
                    'hay azar: cada valor es una corrida.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'N de 10, 30, 60, 180, 360 o 720 niveles', 'inicial': 180, 'rango': (10, 720),
              'opciones': [10, 30, 60, 180, 360, 720]},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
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
