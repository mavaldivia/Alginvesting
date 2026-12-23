HIPOTESIS = {
    'id': 'H024',
    'activo': 'ETHUSD',
    'compara_con': 'H021',
    'cambio': 'Hasta 1, 2, 3, 4 o 6 OA a la vez con el corte por tiempo de H021: a las 12 horas de tener exposición la pérdida máxima '
              'baja a 15, 30 o 45 USD (15 corridas). Lo demás igual a H021: 180 niveles en la mitad de abajo del rango visto, A '
              'en 6 USD, factor_B en 0,2 y regeneración cada hora. Con 1 OA y 30 USD es la ganadora de H021 otra vez.',
    'mecanismo': 'En H023 el corte por tiempo con 30 USD mostró ser real: con 20 arranques distintos el promedio fue 0,672 y ganó '
                 '+101 USD contra no cortar (error estándar 5). Hasta ahora siempre fue 1 OA a la vez, porque con una pérdida '
                 'máxima de 1.000 USD el cupo es 1, y esa OA se pasa semanas colgada. Con el corte de 30 USD, cada OA pierde '
                 'como máximo unos 31 USD y gana unos 6, así que dejar más OA a la vez ya no pone la cuenta en riesgo del mismo '
                 'modo que en H014 (con 4 OA y sin corte por tiempo, 28 % de caída): con 3 OA cortadas en la misma caída se '
                 'pierden unos 93 USD, un 3 %. Si el 87 % de las compras cierra en ganancia, más compras a la vez son más '
                 'ganancias por año: con 1 OA a la vez no se sabe cuántas compras buenas de 2024 y 2025 se perdieron '
                 'por no haber cupo. El riesgo es que una caída larga corte varias '
                 'OA seguidas, de a 30 USD cada una, y el costo se multiplique por K: en 2022 hubo 19 cortes con 1 OA y '
                 'con más OA a la vez pueden ser varias veces eso. No se sabe cuál pesa más. Cómo se arma: con pérdida máxima de 650, 450, 350 o 230 USD el cupo sale de 2, '
                 '3, 4 o 6 OA (con 0,5 de fracción y 3.000 USD de cuenta), y esa pérdida máxima rige las primeras 12 horas de '
                 'exposición; pasado ese plazo baja al corte y el límite de OA lo da la política con los niveles (al tope del '
                 'rango cuando ya hay K OA, ahí casi nunca llega el precio). Con 1 OA a la vez es exactamente H021. El plazo se '
                 'cuenta desde la primera compra de cada racha con exposición; las OA más nuevas heredan el corte del grupo.',
    'comprobacion': 'Con 1 OA y 30 USD tiene que dar lo mismo que H021 (3.372 USD, caída de 4,1 %, 283 compras, puntaje 0,670); si '
                    'no calza, la política está mal. Mirar el máximo de OA a la vez de cada opción (tiene que ser K o apenas '
                    'más si dos niveles se llenan en la misma hora), cuántos cortes por pérdida máxima hay por año y la tasa de '
                    'aciertos. Cuenta como mejora una combinación que suba el puntaje contra 0,670. Si la ganadora cae en 6 OA '
                    'o en corte de 15 o 45 USD, bordes, sigue otra hipótesis. No hay azar: cada combinación es una corrida; si '
                    'gana una con más de 1 OA, falta medirla con arranques distintos como en H023 antes de creerle.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'En las primeras 12 horas con exposición, la que da el cupo de 1, 2, 3, 4 o 6 OA (1.000, 650, '
                                 '450, 350 o 230 USD); después, el corte de 15, 30 o 45 USD',
                        'inicial': 1000.0, 'rango': (15.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con menos de K OA, niveles en la mitad de abajo del rango visto; con K OA, al tope del rango',
              'azar': False, 'semilla': None,
              'opciones': ['k1_c15', 'k1_c30', 'k1_c45',
                           'k2_c15', 'k2_c30', 'k2_c45',
                           'k3_c15', 'k3_c30', 'k3_c45',
                           'k4_c15', 'k4_c30', 'k4_c45',
                           'k6_c15', 'k6_c30', 'k6_c45']},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

PLAZO = pd.Timedelta(hours=12)
# Pérdida máxima que deja el cupo de K OA con fracción 0,5 y 3.000 USD de cuenta (piso de 0,5 x cuenta / pérdida máxima).
PM_CUPO = {1: 1000.0, 2: 650.0, 3: 450.0, 4: 350.0, 6: 230.0}

# Lo último que vio la política. Se vacía cuando `e.ts` no avanza: el mismo módulo corre varias combinaciones seguidas
# y sin eso la segunda partiría con el estado de la primera.
_visto = {'ts': None, 'expuesta_desde': None}


def _ver(e):
    v = _visto
    if v['ts'] is not None and e.ts <= v['ts']:
        v.update(expuesta_desde=None)
    v['ts'] = e.ts
    if e.n_oa == 0:
        v['expuesta_desde'] = None
    elif v['expuesta_desde'] is None:
        v['expuesta_desde'] = e.ts


def _tramo_normal(e, p):
    hasta = e.minimo + 0.5 * (e.maximo - e.minimo)
    return niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(e.minimo, hasta), oa=e.niveles_oa).niveles


def politica(e, p):
    _ver(e)
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    k, c = p.d.split('_')
    k, corte = int(k[1:]), float(c[1:])
    if e.n_oa < k:
        niveles = _tramo_normal(e, p)
    else:
        # Con K OA los niveles van al tope del rango (360 ticks bajo el máximo): ahí casi nunca llega el precio.
        desde = max(e.minimo, e.maximo - 2 * p.n * niv.TICK)
        niveles = niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(desde, e.maximo), oa=e.niveles_oa).niveles
    viejo = _visto['expuesta_desde'] is not None and e.ts - _visto['expuesta_desde'] >= PLAZO
    return Ajuste(niveles=niveles, perdida_max=corte if viejo else PM_CUPO[k])
