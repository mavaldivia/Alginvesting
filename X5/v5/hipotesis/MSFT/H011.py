HIPOTESIS = {
    'id': 'H011',
    'activo': 'MSFT',
    'compara_con': 'H010',
    'cambio': 'Cada cuánto se regeneran los niveles: 24 horas, 3, 7, 14 o 30 días (5 corridas). Lo demás igual a la ganadora de H010: '
              '6 niveles en grilla pareja, A en 6 USD, factor_B en 0,2, pérdida máxima en 270 USD. Las 24 horas son la '
              'ganadora de H010 otra vez.',
    'mecanismo': 'En MSFT Δ nunca se movió: siempre 24 horas. Con 6 niveles y el rango visto de unos 340 USD, los niveles quedan '
                 'a 57 USD uno del otro y casi no se corren de un día a otro: solo cuando el máximo o el mínimo visto cambian. '
                 'Ejemplo: si el precio hace un máximo nuevo de 5 USD sobre el anterior, cada nivel sube unos 0,8 USD '
                 '(5 / 6) y las órdenes en espera (OE) se cambian de lugar ese día. Con Δ de 7 días el cambio se junta en una '
                 'sola vez por semana. La ganadora de H010 hace 15 compras al año y gana 35, 213, 51, 47 y 112 USD por año, '
                 'así que una compra más o menos pesa. No se sabe si dejar las OE quietas ayuda (menos cambios de precio de '
                 'compra) o perjudica (un nivel viejo queda lejos de donde el precio se mueve). Con 15 compras al año un Δ '
                 'largo puede dejar la hipótesis bajo las 12 compras mínimas. Una sola corrida por Δ y un solo camino de '
                 'precios.',
    'comprobacion': 'Las 24 horas tienen que dar lo mismo que la ganadora de H010 (3.458 USD, peor caída de 6,4 % y puntaje 0,857); '
                    'si no calza, la política está mal. Cuenta como mejora un Δ que supere ese puntaje y opere 12 compras al '
                    'año o más. Mirar compras al año, valor final y peor caída. Si el ganador queda en 30 días, la siguiente lo '
                    'pasa otra vez; si queda en 24 horas, no hay más abajo porque la regeneración es una vez al día de sesión.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 6 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 6, 'rango': (6, 15)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 270 USD', 'inicial': 270.0, 'rango': (270.0, 270.0)},
        'delta_h': {'regla': 'Cada 24 horas, 3, 7, 14 o 30 días', 'inicial': 24.0, 'rango': (24.0, 720.0),
                    'opciones': [24.0, 72.0, 168.0, 336.0, 720.0]},
        'd': {'regla': 'Grilla equidistante entre el mínimo y el máximo vistos', 'azar': False, 'semilla': None},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles)
