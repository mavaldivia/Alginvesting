HIPOTESIS = {
    'id': 'H028',
    'activo': 'BTCUSD',
    'compara_con': 'H027',
    'cambio': 'Δ de 3, 4, 6, 7 y 10 días, con la ganadora de H027 (35 niveles, 95 % entre la mitad del precio y el precio '
              'con peso t + 0,1 y el resto pareja, A 3, factor_B 0,15, pérdida máxima 350, nivel de riesgo 10). El 5 días '
              'de esa ganadora es la referencia. Cada Δ corre los mismos 30 desfases de la primera regeneración, repartidos '
              'en k/30 de su Δ.',
    'mecanismo': 'El Δ se eligió con 80 % en el tramo, A 4,5 o 3, factor_B 0,2 y 40 niveles (H011, H014, H015): entre 5 y '
                 '10 días no se distinguía, y 3 y 14 días perdían. Desde entonces cambiaron cuatro cosas (95 % en el '
                 'tramo, factor_B 0,15, pérdida máxima 350 y 35 niveles), y el mejor Δ puede haberse movido. Digamos '
                 'precio 60.000: con Δ de 3 días los niveles se corren al precio nuevo seguido, y una OE puesta bajo el '
                 'precio puede moverse antes de que el precio llegue a ella; con 10 días queda en su sitio una semana '
                 'más, pero si el precio sube quedan menos niveles cerca de él. No se sabe de qué lado pesa más con '
                 'esta base. Δ de 4 y de 6 días llenan el hueco entre los valores ya medidos; 7 y 10 miran si el '
                 'máximo se movió hacia abajo.',
    'comprobacion': 'Misma semilla, diferencia pareada de cada Δ contra el 5 días de H027 (N 35: 0,773 de puntaje por '
                    'semilla, 7.788 USD en la guardada, 2.790 compras, 16,8 OA a la vez, 64,3 % de peor caída): mejora '
                    'si pasa de 2 errores estándar. Además, compras, OA a la vez y peor caída promedio. 5 opciones por 30 '
                    'semillas, 150 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 35 niveles', 'inicial': 35, 'rango': (35, 35)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,15', 'inicial': 0.15, 'rango': (0.15, 0.15)},
        'perdida_max': {'regla': 'Siempre 350 USD', 'inicial': 350.0, 'rango': (350.0, 350.0)},
        'delta_h': {'regla': 'Cada 3, 4, 6, 7 o 10 días; la primera vez se espera entre 1 hora y un Δ según el desfase',
                    'inicial': 144.0, 'rango': (1.0, 240.0), 'opciones': [72.0, 96.0, 144.0, 168.0, 240.0]},
        'd': {'regla': '95 % de los niveles entre la mitad del precio y el precio, con más peso cerca del precio '
                       '(t + 0,1); el resto pareja entre el mínimo y el máximo vistos. No hay azar en los niveles: la '
                       'semilla de cada corrida (0 a 29) solo fija el desfase de la primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 30},
    },
}

import numpy as np

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']

PARTE = 0.95   # parte de los niveles que va en el tramo
PISO = 0.5     # el tramo empieza en la mitad del precio


def _tramo(precio):
    # t va de 0 (la mitad del precio) a 1 (el precio); el 0,1 deja algo de peso en el extremo menos denso.
    desde = PISO * precio

    def forma(p):
        t = np.clip((p - desde) / (precio - desde), 0.0, 1.0)
        return np.where((p >= desde) & (p <= precio), t + 0.1, 0.0)
    return forma


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    forma = niv.mezcla((PARTE, _tramo(e.precio)), (1.0 - PARTE, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Desfase de k/30 de cada Δ, como en H015 a H027; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
