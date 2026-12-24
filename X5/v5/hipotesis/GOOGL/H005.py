HIPOTESIS = {
    'id': 'H005',
    'activo': 'GOOGL',
    'compara_con': 'H004',
    'cambio': 'Cómo se reparten los 180 niveles entre el mínimo y el máximo vistos: pareja en dólares, pareja en porcentaje, '
              'el 80 % entre la mitad del precio y el precio, o todos en la mitad de abajo del rango (4 corridas). Lo demás '
              'igual a la ganadora de H004: A en 3 USD, factor_B en 0,5, pérdida máxima en 130 USD, regenerados cada 14 '
              'días. La pareja en dólares es la ganadora de H004 otra vez.',
    'mecanismo': 'En GOOGL la forma de repartir los niveles nunca se movió: siempre pareja en dólares. El precio pasó de 84 a '
                 '406 USD en el periodo, así que un reparto pareja en dólares deja los niveles de arriba mucho más juntos en '
                 'porcentaje que los de abajo. Ejemplo: con el rango de 322 USD y 180 niveles hay uno cada 1,8 USD; en 84 '
                 'son 2,1 % de distancia y en 400 son 0,45 %. En la ganadora de H004 llega a 4.929 USD con peor caída de '
                 '39,3 %, y esa caída viene de OA que se compran arriba y quedan abiertas. El reparto en porcentaje separa '
                 'más los niveles de arriba; el "bajo el precio" (80 % entre la mitad del precio y el precio) y la mitad de '
                 'abajo del rango compran solo en retrocesos grandes. A cambio hay menos compras y puede que se pierdan las '
                 'que daban la ganancia. Una sola corrida por forma.',
    'comprobacion': 'La pareja en dólares tiene que dar lo mismo que la ganadora de H004 (4.929 USD, peor caída de 39,3 % y '
                    'puntaje 0,301). Cuenta como mejora una forma que supere ese puntaje. Mirar compras, máximo de OA y cómo '
                    'sale 2026. Sin azar, cada forma es una corrida y no se sabe cuánto es suerte de la grilla.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con una forma que junta niveles en un tramo angosto, dos pueden caer en el mismo precio y queda uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 130 USD', 'inicial': 130.0, 'rango': (130.0, 130.0)},
        'delta_h': {'regla': 'Cada 14 días', 'inicial': 336.0, 'rango': (336.0, 336.0)},
        'd': {'regla': 'Reparto de los niveles: uniforme (pareja en dólares), porcentaje (pareja en porcentaje), '
                       'bajo_el_precio (80 % entre la mitad del precio y el precio, 20 % pareja) o mitad_abajo (todos en la '
                       'mitad de abajo del rango visto)',
              'azar': False, 'semilla': None,
              'opciones': ['uniforme', 'porcentaje', 'bajo_el_precio', 'mitad_abajo']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def _forma(nombre, e):
    if nombre == 'uniforme':
        return niv.uniforme
    if nombre == 'porcentaje':
        return lambda x: 1.0 / x
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    if nombre == 'bajo_el_precio':
        return niv.mezcla((0.8, niv.tramo(0.5 * e.precio, e.precio)), (0.2, niv.uniforme))
    if nombre == 'mitad_abajo':
        return niv.tramo(e.minimo, e.minimo + 0.5 * (e.maximo - e.minimo))
    raise ValueError(f'reparto desconocido: {nombre}')


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=_forma(p.d, e), oa=e.niveles_oa).niveles)
