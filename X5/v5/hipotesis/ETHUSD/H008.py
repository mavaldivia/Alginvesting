HIPOTESIS = {
    'id': 'H008',
    'activo': 'ETHUSD',
    'compara_con': 'H007',
    'cambio': 'Los 180 niveles solo en el tramo de abajo del rango visto (el 100, 75, 50, 35 o 20 % de más abajo) y '
              'pérdida máxima en 500 o 1.000 USD (10 corridas); lo demás igual a H007: regenerada cada 24 horas, A en 6 USD '
              'y factor_B en 0,2. El 100 % con 1.000 USD es la ganadora de H007 otra vez.',
    'mecanismo': 'En H007 las compras caen casi todas en el precio más alto visto: la grilla reparte los niveles parejo '
                 'entre el mínimo y el máximo y, como el rango se arma con lo ya visto, el techo de hoy está pegado al '
                 'precio. Se compra en retrocesos chicos desde el máximo, y si el precio no vuelve, la OA se queda abierta '
                 'meses (la de enero de 2022 cierra en marzo de 2024) y el cupo de 1 OA queda tomado. Con los niveles solo '
                 'en el tramo de abajo del rango, por ejemplo el 35 % inferior, solo se compra cuando el precio cae a esa '
                 'zona, que en la historia vista es lo más barato. Con el rango de 880 a 4.000 USD, el 35 % de abajo llega '
                 'hasta unos 1.970 USD y los 180 niveles quedan a unos 6 USD uno del otro. Se compraría menos y más abajo. '
                 'No se sabe si eso evita las compras que se quedan colgadas o si compra justo cuando ETH sigue cayendo, '
                 'que fue lo que pasó con la mayoría de las pérdidas de H000. La pérdida máxima va en 500 y 1.000 porque '
                 'deja 3 o 1 OA a la vez (cupo = 0,5 x 3.000 / pérdida máxima).',
    'comprobacion': 'El 100 % con 1.000 USD tiene que dar lo mismo que H007 con A de 6 (2.811 USD, caída de 10,7 %, 22 '
                    'compras) y el 100 % con 500 USD lo mismo que H006 con 500 (2.415 USD, 29,7 %); si no calza, la '
                    'política está mal. Mirar cuántas compras hay con cada tramo y si caen más abajo en el rango. Cuenta '
                    'como mejora un tramo que suba el puntaje contra 0,448 (las que operan) y, para superar la mejor de '
                    'H006 (0,650, que no opera), la cuenta tiene que ganar plata. No hay azar: cada combinación es una '
                    'corrida.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Pérdida máxima de 500 o 1.000 USD', 'inicial': 1000.0, 'rango': (500.0, 1000.0),
                        'opciones': [500.0, 1000.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Niveles parejos entre el mínimo visto y ese mínimo más el 100, 75, 50, 35 o 20 % del rango visto',
              'azar': False, 'semilla': None,
              'opciones': ['inferior_100', 'inferior_75', 'inferior_50', 'inferior_35', 'inferior_20']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

FRACCION = {'inferior_100': 1.0, 'inferior_75': 0.75, 'inferior_50': 0.5, 'inferior_35': 0.35, 'inferior_20': 0.2}


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    hasta = e.minimo + FRACCION[p.d] * (e.maximo - e.minimo)
    forma = niv.tramo(e.minimo, hasta)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
