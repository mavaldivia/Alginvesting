HIPOTESIS = {
    'id': 'H008',
    'activo': 'BTCUSD',
    'compara_con': 'H007',
    'cambio': 'Parámetros rápidos con la base nueva: A en 3, 4,5 y 6 USD y factor_B en 0,2, 0,5 y 0,7, todas las '
              'combinaciones (9). Lo demás igual a la ganadora de H007 (40 niveles en grilla pareja en dólares, pérdida '
              'máxima 400, Δ de 14 días), con los mismos 10 desfases.',
    'mecanismo': 'En H004 A y factor_B se probaron con 180 niveles y pérdida máxima 250 a 400. Ahí ganó A 3, y '
                 'factor_B movía casi nada (0,05 de puntaje a A 3). Ahora hay 40 niveles y la cuenta tiene menos '
                 'posiciones a la vez (13 OA contra 26), así que cada stop pesa distinto. A y factor_B son los '
                 'parámetros del trailing stop (B = factor_B · A): moverlos cambia cuánto espacio tiene el stop antes '
                 'de cortar. No se sabe si con menos posiciones conviene un stop más suelto. En H007 los años malos '
                 'fueron 2022 (-1.371) y 2026 (-2.297): un stop más suelto podría aguantar más caídas o perder más '
                 'antes de cortar. A 3 es el mínimo permitido (`a_minimo`), así que solo se puede ir hacia arriba.',
    'comprobacion': 'La combinación A 3, factor_B 0,5 tiene que dar lo mismo que la ganadora de H007 (promedio de 10 '
                    'desfases con Δ de 14 días: puntaje -0,039, 4.926 USD, peor caída 52,7 %, 2.204 compras). Si no '
                    'calza, la política está mal. Después, para cada decisión, el efecto sobre el puntaje y la peor '
                    'caída. Mejora una combinación cuyo promedio supera al de A 3 y factor_B 0,5 por más de 2 errores '
                    'estándar. 9 combinaciones por 10 semillas, 90 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'A de 3, 4,5 o 6 USD', 'inicial': 3.0, 'rango': (3.0, 6.0), 'opciones': [3.0, 4.5, 6.0]},
        'factor_b': {'regla': 'factor_B de 0,2, 0,5 o 0,7', 'inicial': 0.5, 'rango': (0.2, 0.7),
                     'opciones': [0.2, 0.5, 0.7]},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 14 días; la primera vez se espera entre 1 hora y 14 días según el desfase',
                    'inicial': 336.0, 'rango': (1.0, 336.0)},
        'd': {'regla': 'Grilla equidistante entre el mínimo y el máximo vistos. No hay azar en los niveles: la semilla '
                       'de cada corrida (0 a 9) solo fija el desfase de la primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 10},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    niveles = niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Los mismos desfases de H007 con Δ de 14 días; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
