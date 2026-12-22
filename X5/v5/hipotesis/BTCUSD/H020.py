HIPOTESIS = {
    'id': 'H020',
    'activo': 'BTCUSD',
    'compara_con': 'H019',
    'cambio': 'Cuántos de los 40 niveles van en el tramo entre la mitad del precio y el precio, subiendo más que en '
              'H019: 98 % y 100 % (todos bajo el precio). El resto, si queda, va pareja entre el mínimo y el máximo '
              'vistos. Lo demás igual a la mejor combinación de H019 (95 % en el tramo, peso t + 0,1, A 3, factor_B 0,2, '
              'pérdida máxima 400, Δ de 5 días), con 10 desfases: los de las semillas 0, 3, 6... de H019.',
    'mecanismo': 'En H019, subir la parte del tramo mejoró cada vez: 60 % dio 0,200, 80 % dio 0,322 y 95 % dio 0,369. '
                 'Los pasos se achican (de 60 a 80 sumó 0,122 y de 80 a 95 sumó 0,047), así que puede que la mejora ya '
                 'esté por frenar. Digamos precio 60.000 y 40 niveles: con 95 % van 38 entre 30.000 y 60.000 y 2 se '
                 'reparten pareja hasta el máximo visto; con 98 % queda menos de 1 en ese resto y con 100 % ninguno. '
                 'Los de arriba del precio solo trabajan si el precio sube hasta ellos y después baja; son pocos, pero '
                 'son los únicos que cubren una subida entre dos regeneraciones. Si 100 % le gana a 98 %, esos niveles '
                 'no aportan; si pierde, sí aportan. En H019 la mejora vino del valor final, no de más compras, y la '
                 'peor caída bajó. No se sabe si con 100 % esa caída sigue bajando o los niveles juntos en una zona '
                 'empiezan a pesar cuando el precio cierra cerca del mínimo visto.',
    'comprobacion': 'Con la misma semilla, promedio y error estándar de la diferencia contra la opción de 95 % de '
                    'H019 (semillas 0, 3, 6... de H019, que dan los mismos desfases): mejora si pasa de 2 errores '
                    'estándar. Esa comparación se hace con los números guardados de H019, porque esta hipótesis no '
                    'trae la opción de 95 % (el tope es de 20 corridas). Además, compras, OA a la vez y peor caída '
                    'promedio. 2 opciones por 10 semillas, 20 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 5 días; la primera vez se espera entre 1 hora y 5 días según el desfase',
                    'inicial': 120.0, 'rango': (1.0, 120.0)},
        'd': {'regla': 'Una parte (98 o 100 %) de los niveles entre la mitad del precio y el precio, con más peso '
                       'cerca del precio (t + 0,1); el resto, si queda, pareja entre el mínimo y el máximo vistos. No '
                       'hay azar en los niveles: la semilla de cada corrida (0 a 9) solo fija el desfase de la primera '
                       'regeneración',
              'azar': True, 'semilla': 0, 'semillas': 10,
              'opciones': ['piso50_98', 'piso50_100']},
    },
}

import numpy as np

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']

# (parte de los niveles que va en el tramo, fracción del precio donde empieza el tramo)
TRAMOS = {
    'piso50_98': (0.98, 0.5),
    'piso50_100': (1.0, 0.5),
}


def _tramo(piso, precio):
    # t va de 0 (donde empieza el tramo) a 1 (el precio); el 0,1 deja algo de peso en el extremo menos denso.
    desde = piso * precio

    def forma(p):
        t = np.clip((p - desde) / (precio - desde), 0.0, 1.0)
        return np.where((p >= desde) & (p <= precio), t + 0.1, 0.0)
    return forma


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    parte, piso = TRAMOS[p.d]
    forma = niv.mezcla((parte, _tramo(piso, e.precio)), (1.0 - parte, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Desfase de k/10 de Δ; la semilla k es la 3k de H019 (k/30 de Δ); la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
