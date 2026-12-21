HIPOTESIS = {
    'id': 'H013',
    'activo': 'BTCUSD',
    'compara_con': 'H012',
    'cambio': 'Parámetros del trailing stop con el reparto nuevo: A en 3, 4,5, 6 y 9 USD y factor_B en 0,2 y 0,3, todas '
              'las combinaciones (8). Lo demás igual a la ganadora de H011 (40 niveles, 80 % entre la mitad del precio y '
              'el precio, pérdida máxima 400, Δ de 7 días), con los mismos 10 desfases.',
    'mecanismo': 'En H008, con la grilla pareja, A casi no movió el puntaje (-0,066, -0,059 y -0,061 con 3, 4,5 y 6 USD) '
                 'y factor_B sí: 0,2 le ganó a 0,5 y 0,7. Ahora el reparto pone los niveles más cerca del precio y '
                 'cada OA queda más cerca de su stop, así que puede cambiar cuánto espacio le conviene. Como B = factor_B '
                 '· A, subir A con factor_B fijo también sube B: puede que lo que importe sea B y no cada uno por '
                 'separado. Digamos A 9 y factor_B 0,2: B vale 1,8, parecido a A 3 con factor_B 0,6; si los dos '
                 'puntajes se parecen, el efecto es de B. No se sabe. factor_B 0,2 es el borde del rango permitido '
                 '(0,2 a 0,7) y A 3 el mínimo permitido, así que se prueba hacia arriba.',
    'comprobacion': 'La combinación A 4,5 y factor_B 0,2 tiene que dar lo mismo que la ganadora de H011 (promedio de 10 '
                    'desfases: puntaje 0,190, 6.781 USD, peor caída 59,7 %, 1.496 compras). Si no calza, la política '
                    'está mal. Para cada combinación, promedio y desvío contra esa: mejora si la diferencia pasa de 2 '
                    'errores estándar. Además, mirar si el puntaje sigue a B = factor_B · A. 8 combinaciones por 10 '
                    'semillas, 80 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'A de 3, 4,5, 6 o 9 USD', 'inicial': 4.5, 'rango': (3.0, 9.0),
              'opciones': [3.0, 4.5, 6.0, 9.0]},
        'factor_b': {'regla': 'factor_B de 0,2 o 0,3', 'inicial': 0.2, 'rango': (0.2, 0.3), 'opciones': [0.2, 0.3]},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 7 días; la primera vez se espera entre 1 hora y 7 días según el desfase',
                    'inicial': 168.0, 'rango': (1.0, 168.0)},
        'd': {'regla': '80 % de los niveles entre la mitad del precio y el precio y el resto pareja entre el mínimo y '
                       'el máximo vistos. No hay azar en los niveles: la semilla de cada corrida (0 a 9) solo fija el '
                       'desfase de la primera regeneración',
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
    # 80 % de los niveles entre la mitad del precio y el precio, el resto pareja (la ganadora de H009 a H012).
    forma = niv.mezcla((0.8, niv.tramo(0.5 * e.precio, e.precio)), (0.2, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Desfase de k/10 de Δ (Δ de 7 días); la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
