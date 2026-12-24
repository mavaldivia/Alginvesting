HIPOTESIS = {
    'id': 'H007',
    'activo': 'MSFT',
    'compara_con': 'H002',
    'cambio': 'Cómo se reparten los 60 niveles entre el mínimo y el máximo vistos: pareja en dólares, el 80 % entre la mitad del '
              'precio y el precio, el 80 % en la banda del 15 % bajo el precio, todos en la mitad de abajo del rango o todos en '
              'el tercio de abajo (5 corridas). Lo demás igual a la ganadora de H002: A en 3 USD, factor_B en 0,5, pérdida '
              'máxima en 270 USD, regenerados cada 24 horas. La pareja en dólares es la ganadora de H002 otra vez.',
    'mecanismo': 'En MSFT el reparto de los niveles nunca se movió: siempre pareja en dólares, y la propia memoria (L004) dice que '
                 'la caída viene de OA compradas cerca del máximo que quedan abiertas. La ganadora de H002 (60 niveles) hace 676 '
                 'compras, llega a 15 OA a la vez, gana +2.305 USD en 663 trailing stops y tiene un 2022 de -837 USD que no '
                 'cambia con ningún N (de 40 a 180 da entre -834 y -841). El precio va de 212 a 561 USD: con 60 niveles '
                 'parejos queda uno cada 5,8 USD, igual de denso a 560 que a 220. Ejemplo: con los niveles en el tercio de '
                 'abajo del rango (212 a 328) no hay ningún nivel sobre 328 y las compras cerca de 560 no existen, pero tampoco '
                 'se compra mientras el precio está arriba; con el 80 % en la banda del 15 % bajo el precio hay 48 niveles en '
                 '84 USD (uno cada 1,8 USD) y casi toda baja chica compra. No se sabe cuál de las dos direcciones le sirve a '
                 'una acción que subió casi todo el periodo. Una sola corrida por forma.',
    'comprobacion': 'La pareja en dólares tiene que dar lo mismo que la ganadora de H002 (4.723 USD, peor caída de 42,6 % y '
                    'puntaje 0,736). Cuenta como mejora una forma que supere ese puntaje y siga operando (12 compras al año o '
                    'más). Mirar compras, máximo de OA, y el 2022 (-837). Sin azar, cada forma es una corrida y no se sabe '
                    'cuánto es suerte de la grilla.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 60 niveles distintos: con una forma que junta niveles en un tramo angosto, dos pueden caer en el '
                       'mismo precio y queda uno', 'inicial': 60, 'rango': (2, 60)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 270 USD', 'inicial': 270.0, 'rango': (270.0, 270.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Reparto de los niveles: uniforme (pareja en dólares), bajo_el_precio (80 % entre la mitad del precio y el '
                       'precio, 20 % pareja), banda_15 (80 % en la banda del 15 % bajo el precio, 20 % pareja), mitad_abajo '
                       '(todos en la mitad de abajo del rango visto) o tercio_abajo (todos en el tercio de abajo)',
              'azar': False, 'semilla': None,
              'opciones': ['uniforme', 'bajo_el_precio', 'banda_15', 'mitad_abajo', 'tercio_abajo']},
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
    if nombre == 'mitad_abajo':
        return niv.tramo(e.minimo, e.minimo + 0.5 * (e.maximo - e.minimo))
    if nombre == 'tercio_abajo':
        return niv.tramo(e.minimo, e.minimo + (e.maximo - e.minimo) / 3.0)
    raise ValueError(f'reparto desconocido: {nombre}')


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=_forma(p.d, e), oa=e.niveles_oa).niveles)
