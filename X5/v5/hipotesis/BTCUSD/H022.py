HIPOTESIS = {
    'id': 'H022',
    'activo': 'BTCUSD',
    'compara_con': 'H015',
    'cambio': 'Pérdida máxima de 400, 600, 800 y 1.200 USD, pasando el borde de lo probado (150, 250 y 400 en H004). '
              'Lo demás igual a la mejor combinación de H019 (40 niveles, 95 % entre la mitad del precio y el precio con '
              'peso t + 0,1 y el resto pareja, A 3, factor_B 0,2, Δ de 5 días), con los mismos 30 desfases.',
    'mecanismo': 'En H004 la pérdida máxima fue lo que más movió el resultado: con 150 USD el valor final fue 806, con '
                 '250 fue 2.157 y con 400 fue 4.201, y 400 era el borde de lo probado. Después nadie la volvió a mover, '
                 'y la regla nueva dice que un ganador en el borde se desafía. Digamos una OA que cae: con 400 USD de '
                 'pérdida máxima se corta al perder 400; con 800 aguanta el doble antes de cortar, y las que se '
                 'recuperaban dejan de cortarse. Pero cada OA abierta puede perder más, y el cupo de OA sale de '
                 'dividir el tope de la cuenta por la pérdida máxima: con nivel de riesgo 10 (tope 0,85) y 3.000 USD '
                 'el cupo es 6 OA con 400, 4 con 600, 3 con 800 y 2 con 1.200. Así que subirla también deja menos OA a la vez; el resultado mezcla las '
                 'dos cosas, y separarlas es trabajo de una hipótesis con otro nivel de riesgo. No se sabe de qué lado '
                 'pesa más. La mejor base es la de H019 con 95 % en el tramo; la mejor vigente de la memoria (H015) usa '
                 '80 % y 30 desfases, y H019 le ganaba por 0,05 con el criterio anterior.',
    'comprobacion': 'La opción de 400 USD tiene que dar lo mismo que piso50_95 de H019, semilla por semilla (promedio de '
                    '30: 7.600 USD, 2.788 compras, 55,5 % de peor caída). Si no calza, la política está mal. Para cada '
                    'otra opción, promedio y error estándar de la diferencia pareada por semilla contra 400: mejora si '
                    'pasa de 2 errores estándar. Además, compras, OA a la vez, peor caída promedio y cuántas cuentas se '
                    'queman. 4 opciones por 30 semillas, 120 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Pérdida máxima de 400, 600, 800 o 1.200 USD', 'inicial': 400.0,
                        'rango': (400.0, 1200.0), 'opciones': [400.0, 600.0, 800.0, 1200.0]},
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
    # el Δ completo. Desfase de k/30 de Δ, como en H015 a H019; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
