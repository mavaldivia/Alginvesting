HIPOTESIS = {
    'id': 'H024',
    'activo': 'BTCUSD',
    'compara_con': 'H022',
    'cambio': 'Pérdida máxima de 600 USD con nivel de riesgo 22 (tope de OA de 1,27), en vez de 400 con nivel 10 (0,85). '
              'El cupo de OA queda casi igual (tope dividido por pérdida máxima: 0,00212 contra 0,00213). Lo demás igual '
              'a la mejor combinación de H019 (40 niveles, 95 % entre la mitad del precio y el precio con peso t + 0,1 '
              'y el resto pareja, A 3, factor_B 0,2, Δ de 5 días), con los mismos 30 desfases.',
    'mecanismo': 'En H022 subir la pérdida máxima a 600, 800 y 1.200 USD empeoró el resultado, pero también bajó el '
                 'máximo de OA a la vez de 16 a 10, 6 y 3, porque el cupo es tope por cuenta dividido por pérdida '
                 'máxima. No se sabe cuánto es de cada cosa. Digamos la cuenta en 6.000 USD: con 400 y tope 0,85 caben '
                 '12 OA; con 600 y tope 1,27 caben también 12. Si en ese caso 600 le gana a 400, dejar respirar a cada '
                 'OA ayuda; si pierde, lo que ayudaba era tenerla más cerca de cortarse (y con H004, donde 400 le ganó '
                 'a 250 y 150, no habría un borde, sino un máximo cerca de 400). Se sube el tope junto con la pérdida '
                 'máxima solo para aislar eso: no es una propuesta de riesgo. En H023 se vio que de nivel 10 a 20 el '
                 'puntaje por semilla casi no se mueve (0,825 contra 0,815), así que este cambio de nivel por sí solo '
                 'no debería pesar.',
    'comprobacion': 'Misma semilla, diferencia pareada contra la opción de 400 USD de H022 (promedio de 30: 0,815 de '
                    'puntaje por semilla, 7.600 USD, 2.788 compras, 15,9 OA a la vez, 55,5 % de peor caída): mejora si '
                    'pasa de 2 errores estándar. Para que el cupo sea de verdad el mismo, el máximo de OA a la vez tiene '
                    'que quedar cerca de 16; si queda muy distinto, la comparación no aísla nada. 1 opción por 30 '
                    'semillas, 30 corridas.',
    'nivel_riesgo': 22,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 600 USD', 'inicial': 600.0, 'rango': (600.0, 600.0)},
        'delta_h': {'regla': 'Cada 5 días; la primera vez se espera entre 1 hora y 5 días según el desfase',
                    'inicial': 120.0, 'rango': (1.0, 120.0)},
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
    # el Δ completo. Desfase de k/30 de Δ, como en H015 a H023; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
