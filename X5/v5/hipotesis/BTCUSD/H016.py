HIPOTESIS = {
    'id': 'H016',
    'activo': 'BTCUSD',
    'compara_con': 'H015',
    'cambio': 'Niveles regulares contra niveles al azar con el mismo reparto: los 40 niveles de la ganadora de H015 '
              '(80 % entre la mitad del precio y el precio, el resto pareja) puestos en cuantiles parejos del reparto '
              '(regular) o sorteados de él (azar), con 30 semillas cada uno. Lo demás igual (A 3, factor_B 0,2, pérdida '
              'máxima 400, Δ de 5 días).',
    'mecanismo': 'En H002, con 180 niveles, la grilla le ganó al azar (4.135 contra 2.473), pero en H003 se vio que la '
                 'grilla también tiene suerte según cuándo cae cada regeneración. Con el reparto de H009 y 40 niveles '
                 'no se sabe qué aporta cada cosa: qué parte del resultado viene de cuántos niveles quedan bajo el '
                 'precio (el reparto) y qué parte de que estén a igual distancia entre sí (lo regular). Digamos 32 '
                 'niveles entre 30.000 y 60.000: regular deja uno cada 940 USD; al azar puede dejar dos a 100 USD y un '
                 'hueco de 3.000. Si el azar da lo mismo, el reparto es lo que importa; si da menos, que estén parejos '
                 'también importa, y la regularidad es parte de la regla. En azar la semilla sortea los niveles de cada '
                 'regeneración y no hay desfase; en regular la semilla fija el desfase de la primera regeneración, como '
                 'en H015.',
    'comprobacion': 'La opción regular tiene que dar lo mismo que la combinación de Δ de 5 días de H015, semilla por '
                    'semilla (promedio de 30: puntaje 0,270, 6.858 USD, 2.170 compras). Si no calza, la política está '
                    'mal. Después, promedio y error estándar de las 30 semillas de azar contra las de regular: son '
                    'distintos si la diferencia pasa de 2 errores estándar. 2 opciones por 30 semillas, 60 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 5 días; en regular la primera vez se espera entre 1 hora y 5 días según el desfase',
                    'inicial': 120.0, 'rango': (1.0, 120.0)},
        'd': {'regla': 'Reparto de 80 % entre la mitad del precio y el precio y el resto pareja, con los niveles '
                       'regulares (cuantiles parejos del reparto) o sorteados del reparto (azar, otra semilla en cada '
                       'corrida)',
              'azar': True, 'semilla': 0, 'semillas': 30, 'opciones': ['regular', 'azar']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # 80 % de los niveles entre la mitad del precio y el precio, el resto pareja (la ganadora de H009 a H015).
    forma = niv.mezcla((0.8, niv.tramo(0.5 * e.precio, e.precio)), (0.2, niv.uniforme))
    if p.d == 'regular':
        niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles
        # Desfase de k/30 de Δ en la primera regeneración, como en H015; la semilla 0 no desfasa nada.
        if len(e.niveles) == 0:
            fase = (p.semilla * p.delta_h) // SEMILLAS
            return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
        return Ajuste(niveles=niveles, delta_h=p.delta_h)
    # Azar: la semilla de la corrida más la hora, así cada regeneración sortea un reparto distinto y la corrida se repite
    # igual. Con un rango angosto (las primeras horas) dos niveles pueden caer en el mismo tick: se vuelve a sortear hasta
    # tener los N distintos.
    hora = int(e.ts.timestamp() // 3600)
    for intento in range(50):
        g = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=[p.semilla, hora, intento],
                        oa=e.niveles_oa)
        if g.repetidos == 0:
            break
    return Ajuste(niveles=g.niveles, delta_h=p.delta_h)
