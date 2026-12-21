HIPOTESIS = {
    'id': 'H015',
    'activo': 'BTCUSD',
    'compara_con': 'H014',
    'cambio': 'Más desfases para decidir entre Δ de 5, 7 y 10 días: 30 desfases de la primera regeneración en vez de 10, '
              'con la ganadora de H014 (40 niveles, 80 % entre la mitad del precio y el precio, A 3, factor_B 0,2, '
              'pérdida máxima 400).',
    'mecanismo': 'En H014 Δ de 5, 7 y 10 días dieron 0,256, 0,252 y 0,269, con error estándar de 0,026 cada uno: la '
                 'diferencia entre el primero y el último es menos de un error estándar y la mejor de la serie '
                 'cambió por ruido. Con 10 desfases la suerte de dónde cae cada regeneración domina. Digamos que la '
                 'diferencia real entre 7 y 10 días fuera de 0,02: para verla con 2 errores estándar haría falta un '
                 'error estándar de 0,01, que son unos 7 veces más desfases que los 10 (el error baja con la raíz de '
                 'las semillas), y con 30 solo llega a 0,015. Esta hipótesis no busca una idea nueva: mide mejor tres '
                 'Δ para saber si hay uno mejor o es una meseta. Si se ve que es una meseta, el Δ se elige por otra '
                 'razón (menos regeneraciones, menos compras).',
    'comprobacion': 'Las semillas 0, 3, 6, ... 27 tienen los mismos desfases de H014 y tienen que dar lo mismo que ahí '
                    'para cada Δ (5 días: 0,256; 7 días: 0,252; 10 días: 0,269). Si no calza, la política está mal. '
                    'Después, promedio y error estándar de las 30 semillas por Δ y la diferencia entre cada par, '
                    'contra 2 errores estándar. 3 Δ por 30 semillas, 90 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 5, 7 o 10 días; la primera vez se espera entre 1 hora y Δ según el desfase',
                    'inicial': 240.0, 'rango': (1.0, 240.0), 'opciones': [120.0, 168.0, 240.0]},
        'd': {'regla': '80 % de los niveles entre la mitad del precio y el precio y el resto pareja entre el mínimo y '
                       'el máximo vistos. No hay azar en los niveles: la semilla de cada corrida (0 a 29) solo fija el '
                       'desfase de la primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 30},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # 80 % de los niveles entre la mitad del precio y el precio, el resto pareja (la ganadora de H009 a H014).
    forma = niv.mezcla((0.8, niv.tramo(0.5 * e.precio, e.precio)), (0.2, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Con 30 semillas el desfase es k/30 de Δ; las semillas 0, 3, 6... dan los mismos desfases (k/10 de Δ) de H014; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
