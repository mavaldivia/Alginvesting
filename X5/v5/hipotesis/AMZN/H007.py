HIPOTESIS = {
    'id': 'H007',
    'activo': 'AMZN',
    'compara_con': 'H002',
    'cambio': 'Cómo se reparten los 180 niveles entre el mínimo y el máximo vistos: pareja en dólares, el 80 % entre la mitad del '
              'precio y el precio, el 80 % en la banda del 15 % bajo el precio o todos en el tercio de abajo del rango (4 '
              'corridas). Lo demás igual a la ganadora de H002: A en 3 USD, factor_B en 0,5, pérdida máxima en 140 USD, '
              'regenerados cada 24 horas. La pareja en dólares es la ganadora de H002 otra vez.',
    'mecanismo': 'En AMZN el reparto de los niveles nunca se movió: siempre pareja en dólares. El precio pasó de 81 a 287 USD, así '
                 'que 180 niveles parejos quedan a 1,1 USD uno del otro en cualquier altura: son 0,5 % del precio cuando vale '
                 '230 y 1,4 % cuando vale 80, y con A en 3 caben unos 3 niveles dentro de un A. En la ganadora de H002 hay '
                 '1.256 compras, 1.248 trailing stops que suman +4.543 USD (3,6 cada uno), hasta 41 OA a la vez y un 2022 de '
                 '-1.541 USD por las OA del primer día cerca de 169 (L004). Ejemplo: con el precio en 230, el 80 % de los '
                 'niveles en la banda del 15 % bajo el precio son 144 niveles en 34 USD, uno cada 0,24 USD, así que cada baja '
                 'de 1 USD compra unas 4 veces en vez de 1; con todos los niveles en el tercio de abajo del rango (81 a 150) '
                 'no hay niveles sobre 150 y se deja de comprar mientras el precio está arriba. No se sabe si comprar más '
                 'veces cerca del precio o dejar de comprar arriba le sirve a AMZN. Una sola corrida por forma.',
    'comprobacion': 'La pareja en dólares tiene que dar lo mismo que la ganadora de H002 (7.506 USD, peor caída de 52,6 % y '
                    'puntaje 0,631). Cuenta como mejora una forma que supere ese puntaje y siga operando (12 compras al año o '
                    'más). Mirar compras, máximo de OA y el 2022. Sin azar, cada forma es una corrida y no se sabe cuánto es '
                    'suerte de la grilla.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con una forma que junta niveles en un tramo angosto, dos pueden caer en el '
                       'mismo precio y queda uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 140 USD', 'inicial': 140.0, 'rango': (140.0, 140.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Reparto de los niveles: uniforme (pareja en dólares), bajo_el_precio (80 % entre la mitad del precio y el '
                       'precio, 20 % pareja), banda_15 (80 % en la banda del 15 % bajo el precio, 20 % pareja) o tercio_abajo '
                       '(todos en el tercio de abajo del rango visto)',
              'azar': False, 'semilla': None,
              'opciones': ['uniforme', 'bajo_el_precio', 'banda_15', 'tercio_abajo']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def _forma(nombre, e):
    if nombre == 'uniforme':
        return niv.uniforme
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    if nombre == 'bajo_el_precio':
        return niv.mezcla((0.8, niv.tramo(0.5 * e.precio, e.precio)), (0.2, niv.uniforme))
    if nombre == 'banda_15':
        return niv.mezcla((0.8, niv.tramo(0.85 * e.precio, e.precio)), (0.2, niv.uniforme))
    if nombre == 'tercio_abajo':
        return niv.tramo(e.minimo, e.minimo + (e.maximo - e.minimo) / 3.0)
    raise ValueError(f'reparto desconocido: {nombre}')


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=_forma(p.d, e), oa=e.niveles_oa).niveles)
