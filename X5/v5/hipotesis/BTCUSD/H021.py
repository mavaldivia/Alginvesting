HIPOTESIS = {
    'id': 'H021',
    'activo': 'BTCUSD',
    'compara_con': 'H019',
    'cambio': 'Cuánta pendiente tiene el tramo entre la mitad del precio y el precio cuando va el 95 % de los niveles: '
              'suave (peso t + 0,5) y fuerte (t² + 0,05), donde t va de 0 en la mitad del precio a 1 en el precio. El '
              '5 % restante va pareja entre el mínimo y el máximo vistos. Lo demás igual a la mejor combinación de '
              'H019 (95 % en el tramo con peso t + 0,1, 40 niveles, A 3, factor_B 0,2, pérdida máxima 400, Δ de 5 días), '
              'con 10 desfases: los de las semillas 0, 3, 6... de H019.',
    'mecanismo': 'En H018, con 80 % de los niveles en el tramo, la pendiente t + 0,1 dio el mejor puntaje: suave (t + '
                 '0,5) dio 0,294, la de H017 0,322 y fuerte (t² + 0,05) 0,258. Con 95 % entran 38 niveles al tramo y no '
                 '32, así que el mismo peso deja más niveles cerca del precio y el mejor punto puede haberse movido. '
                 'Digamos precio 60.000: con t + 0,1 la mitad de los niveles del tramo cae en los últimos 9.600 USD '
                 '(19 niveles, unos 500 USD entre uno y otro); con t + 0,5 caen en los últimos 11.500 y con t² + 0,05 '
                 'en los últimos 6.800. En H018 más pendiente subió las compras y la exposición y a partir de fuerte '
                 'el valor final empezó a bajar, y con más niveles en el tramo ese quiebre puede llegar antes. Una '
                 'explicación posible, sin comprobar: con 95 % ya hay mucha densidad cerca del precio y una pendiente '
                 'más suave la reparte mejor. Si ninguna opción le gana, t + 0,1 queda como máximo con los dos '
                 'repartos (80 % y 95 %).',
    'comprobacion': 'Con la misma semilla, promedio y error estándar de la diferencia contra la opción de 95 % de '
                    'H019 (semillas 0, 3, 6... de H019, que dan los mismos desfases): mejora si pasa de 2 errores '
                    'estándar. Esa comparación se hace con los números guardados de H019 y H020, porque esta '
                    'hipótesis no trae la opción de t + 0,1 (el tope es de 20 corridas). Además, compras, OA a la vez '
                    'y peor caída promedio. 2 opciones por 10 semillas, 20 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 5 días; la primera vez se espera entre 1 hora y 5 días según el desfase',
                    'inicial': 120.0, 'rango': (1.0, 120.0)},
        'd': {'regla': 'El 95 % de los niveles entre la mitad del precio y el precio, con más peso cerca del precio '
                       '(suave t + 0,5 o fuerte t² + 0,05); el 5 % restante pareja entre el mínimo y el máximo vistos. '
                       'No hay azar en los niveles: la semilla de cada corrida (0 a 9) solo fija el desfase de la '
                       'primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 10,
              'opciones': ['suave', 'fuerte']},
    },
}

import numpy as np

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']

PARTE = 0.95   # parte de los niveles que va en el tramo
PISO = 0.5     # el tramo empieza en esta fracción del precio

# peso del tramo según t (0 donde empieza el tramo, 1 en el precio)
PESOS = {
    'suave': lambda t: t + 0.5,
    'fuerte': lambda t: t ** 2 + 0.05,
}


def _tramo(peso, precio):
    desde = PISO * precio

    def forma(p):
        t = np.clip((p - desde) / (precio - desde), 0.0, 1.0)
        return np.where((p >= desde) & (p <= precio), peso(t), 0.0)
    return forma


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    forma = niv.mezcla((PARTE, _tramo(PESOS[p.d], e.precio)), (1.0 - PARTE, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Desfase de k/10 de Δ; la semilla k es la 3k de H019 (k/30 de Δ); la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
