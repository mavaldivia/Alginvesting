HIPOTESIS = {
    'id': 'H005',
    'activo': 'BTCUSD',
    'compara_con': 'H004',
    'cambio': 'Cómo se reparten los 180 niveles entre el mínimo y el máximo vistos: pareja en dólares (la grilla de H004), '
              'pareja en porcentaje, la mitad cerca del precio de hoy y el 80 % entre la mitad del precio y el precio. '
              'Lo demás igual a la ganadora de H004 (A 3, factor_B 0,5, pérdida máxima 400, Δ de 7 días), con los mismos '
              '10 desfases.',
    'mecanismo': 'Una grilla pareja en dólares deja los niveles a distinta distancia en porcentaje según el precio. '
                 'Digamos que el mínimo visto es 20.000 y el máximo 100.000: con 180 niveles hay uno cada 444 USD, que son '
                 '0,7 % de distancia si el precio está en 60.000 y 1,8 % si está en 25.000. Además, las OE son buy limits '
                 'y solo trabajan los niveles bajo el precio; los que quedan sobre él esperan en O0. Repartir distinto '
                 'cambia cuántos niveles están donde el precio puede llegar pronto. No se sabe si más niveles cerca del '
                 'precio compran más veces o solo compran más caro.',
    'comprobacion': 'La opción "uniforme" tiene que dar lo mismo que la ganadora de H004 (promedio de 10 desfases: '
                    'puntaje -0,252, 4.754 USD y peor caída 70,6 %). Si no calza, la política está mal. Para cada otra '
                    'forma, promedio y desvío de los 10 desfases contra "uniforme": mejora si la diferencia pasa de 2 '
                    'errores estándar. Además, cuántas compras y cuántas OA a la vez, para ver si la forma cambia la '
                    'exposición. 4 formas por 10 semillas, 40 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 7 días; la primera vez se espera entre 1 hora y 7 días según el desfase',
                    'inicial': 168.0, 'rango': (1.0, 168.0)},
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
    # el Δ completo. Los mismos desfases de H004; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
