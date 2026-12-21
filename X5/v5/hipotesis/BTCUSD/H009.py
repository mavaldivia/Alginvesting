HIPOTESIS = {
    'id': 'H009',
    'activo': 'BTCUSD',
    'compara_con': 'H008',
    'cambio': 'Cómo se reparten los 40 niveles entre el mínimo y el máximo vistos: pareja en dólares (la grilla de H008), '
              'pareja en porcentaje, la mitad cerca del precio de hoy y el 80 % entre la mitad del precio y el precio. '
              'Lo demás igual a la ganadora de H008 (A 4,5, factor_B 0,2, pérdida máxima 400, Δ de 14 días), con los '
              'mismos 10 desfases.',
    'mecanismo': 'En H005, con 180 niveles, la grilla pareja en dólares le ganó a las otras tres y juntar niveles cerca '
                 'del precio fue lo peor (más OA a la vez y más caída). Ahora hay 40 niveles y quedan unos 2.000 USD '
                 'entre uno y otro si el mínimo visto es 20.000 y el máximo 100.000; con tan pocos niveles, cuántos '
                 'caen bajo el precio de hoy cambia más que con 180. En H008 bajar factor_B a 0,2 hizo que compre '
                 'menos (1.545 compras contra 2.204) y gane más, y no se sabe si lo mismo pasa con un reparto que '
                 'ponga los niveles más cerca del precio. Puede que con 40 niveles la forma que antes fue peor ahora '
                 'sirva, o que se repita lo de H005. Es una pregunta que se contesta con números.',
    'comprobacion': 'La opción "uniforme" tiene que dar lo mismo que la ganadora de H008 (promedio de 10 desfases: '
                    'puntaje 0,051, 5.543 USD, peor caída 56,0 %, 1.545 compras). Si no calza, la política está mal. '
                    'Para cada otra forma, promedio y desvío de los 10 desfases contra "uniforme": mejora si la '
                    'diferencia pasa de 2 errores estándar. Además, cuántas compras y cuántas OA a la vez. 4 formas por '
                    '10 semillas, 40 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Siempre 4,5 USD', 'inicial': 4.5, 'rango': (4.5, 4.5)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 14 días; la primera vez se espera entre 1 hora y 14 días según el desfase',
                    'inicial': 336.0, 'rango': (1.0, 336.0)},
        'd': {'regla': 'Reparto de los niveles: uniforme (pareja en dólares), porcentaje (pareja en porcentaje), '
                       'cerca_del_precio (la mitad alrededor del precio de hoy, con ancho de 10 %, y la mitad pareja) o '
                       'bajo_el_precio (80 % entre la mitad del precio y el precio, 20 % pareja). No hay azar en los '
                       'niveles: la semilla de cada corrida (0 a 9) solo fija el desfase de la primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 10,
              'opciones': ['uniforme', 'porcentaje', 'cerca_del_precio', 'bajo_el_precio']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']


def _forma(nombre, precio):
    if nombre == 'uniforme':
        return niv.uniforme
    if nombre == 'porcentaje':
        return lambda p: 1.0 / p
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    if nombre == 'cerca_del_precio':
        return niv.mezcla((0.5, niv.normal(precio, 0.1 * precio)), (0.5, niv.uniforme))
    if nombre == 'bajo_el_precio':
        return niv.mezcla((0.8, niv.tramo(0.5 * precio, precio)), (0.2, niv.uniforme))
    raise ValueError(f'reparto desconocido: {nombre}')


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=_forma(p.d, e.precio), oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Los mismos desfases de H008 (Δ de 14 días); la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
