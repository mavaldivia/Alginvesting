HIPOTESIS = {
    'id': 'H027',
    'activo': 'BTCUSD',
    'compara_con': 'H026',
    'cambio': 'Cantidad de niveles N de 20, 25, 30 y 35, pasando el borde de lo probado (40). Lo demás igual a la ganadora '
              'de H026 (95 % entre la mitad del precio y el precio con peso t + 0,1 y el resto pareja, A 3, factor_B '
              '0,15, pérdida máxima 350, nivel de riesgo 10, Δ de 5 días), con los mismos 30 desfases.',
    'mecanismo': 'En H006 y H012 menos niveles siempre fue mejor y 40 quedó como el borde: con 180, 120 y 80 niveles el '
                 'puntaje bajaba, y con 60 y 40 con el reparto nuevo, 40 ganaba. Con 40 niveles y 95 % entre 30.000 y '
                 '60.000 (precio 60.000), un nivel cada 800 USD más o menos; con 20 quedaría uno cada 1.600, y cada '
                 'compra pesaría el doble en el cupo. Menos niveles dejan menos OE esperando abajo, así que menos compras '
                 'repetidas y menos exposición, pero también más huecos entre niveles donde el precio pasa sin tocar '
                 'nada. No se sabe de qué lado pesa más: si el máximo ya pasó, 30 o 35 le ganan a 20 y 25 y ninguno '
                 'supera a 40; si no, 20 gana. El piso de N es 2, así que el borde de abajo no existe todavía.',
    'comprobacion': 'Misma semilla, diferencia pareada de cada opción contra la de 40 niveles de H026 (la de factor_B 0,15: '
                    '0,832 de puntaje por semilla, 8.378 USD, 3.101 compras, 18,5 OA a la vez, 65,6 % de peor caída): '
                    'mejora si pasa de 2 errores estándar. Además, compras, OA a la vez y peor caída promedio. 4 '
                    'opciones por 30 semillas, 120 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'N de 20, 25, 30 o 35 niveles', 'inicial': 30, 'rango': (20, 35), 'opciones': [20, 25, 30, 35]},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,15', 'inicial': 0.15, 'rango': (0.15, 0.15)},
        'perdida_max': {'regla': 'Siempre 350 USD', 'inicial': 350.0, 'rango': (350.0, 350.0)},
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
    # el Δ completo. Desfase de k/30 de Δ, como en H015 a H026; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
