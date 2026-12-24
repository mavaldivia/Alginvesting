HIPOTESIS = {
    'id': 'H007',
    'activo': 'NVDA',
    'compara_con': 'H006',
    'cambio': 'Cómo se reparten los 180 niveles entre el mínimo y el máximo vistos: pareja en dólares, pareja en porcentaje, el '
              '80 % entre la mitad del precio y el precio, o el 80 % en la banda del 15 % bajo el precio (4 corridas). Lo demás '
              'igual a la ganadora de H006: A en 6 USD, factor_B en 1, pérdida máxima en 50 USD, regenerados cada 24 horas. La '
              'pareja en dólares es la ganadora de H006 otra vez.',
    'mecanismo': 'En NVDA el reparto de los niveles nunca se movió: siempre pareja en dólares. El precio pasó de unos 30 a 242 '
                 'USD, así que 180 niveles parejos quedan a 1,2 USD uno del otro en cualquier altura: eso es 4 % del precio '
                 'cuando vale 30 y 0,5 % cuando vale 240. En la ganadora de H006 hay hasta 49 OA a la vez y 900 compras, y en '
                 'H006 se vio que comprar más veces paga, pero no se sabe dónde. Ejemplo: con el precio en 240, parejo en '
                 'dólares deja 5 niveles dentro de un A (6 USD) y todos se llenan en una misma baja de 6 USD; parejo en '
                 'porcentaje los deja a unos 2,8 USD, así que entran menos OA en la misma baja y quedan más abajo. Con el 80 % '
                 'de los niveles pegado al precio pasa lo contrario: casi toda la caída chica compra. No se sabe cuál de las dos '
                 'direcciones le sirve a una acción que subió casi todo el periodo. Una sola corrida por forma.',
    'comprobacion': 'La pareja en dólares tiene que dar lo mismo que la ganadora de H006 (7.940 USD, peor caída de 22,1 % y '
                    'puntaje 1,301). Cuenta como mejora una forma que supere ese puntaje y siga operando (compras al año sobre '
                    '12). Mirar compras, máximo de OA y cómo sale 2022 y 2026. Sin azar, cada forma es una corrida y no se sabe '
                    'cuánto es suerte de la grilla.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 180 niveles distintos: con una forma que junta niveles en un tramo angosto, dos pueden caer en el '
                       'mismo precio y queda uno', 'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Siempre 50 USD', 'inicial': 50.0, 'rango': (50.0, 50.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Reparto de los niveles: uniforme (pareja en dólares), porcentaje (pareja en porcentaje), bajo_el_precio '
                       '(80 % entre la mitad del precio y el precio, 20 % pareja) o cerca_del_precio (80 % en la banda del 15 % '
                       'bajo el precio, 20 % pareja)',
              'azar': False, 'semilla': None,
              'opciones': ['uniforme', 'porcentaje', 'bajo_el_precio', 'cerca_del_precio']},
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
    if nombre == 'cerca_del_precio':
        return niv.mezcla((0.8, niv.tramo(0.85 * e.precio, e.precio)), (0.2, niv.uniforme))
    raise ValueError(f'reparto desconocido: {nombre}')


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=_forma(p.d, e), oa=e.niveles_oa).niveles)
