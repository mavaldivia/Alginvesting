HIPOTESIS = {
    'id': 'H015',
    'activo': 'ETHUSD',
    'compara_con': 'H011',
    'cambio': 'Con 1 OA a la vez y su propio corte: sin OA abierta la pérdida máxima es 1.000 USD (cupo de 1 OA) y con una OA '
              'abierta baja a 100, 150, 200, 300 o 500 USD (o sigue en 1.000) y los niveles se mueven al tope del rango para '
              'que no entre otra compra (6 corridas). Lo demás igual a la combinación sin filtro de H011 (mitad de abajo del '
              'rango visto, 180 niveles, A en 6 USD y factor_B en 0,2), pero regenerados cada hora para poder cambiar de '
              'estado.',
    'mecanismo': 'En H014 la pérdida máxima y el tope de OA van juntos: 1.000 USD deja 1 OA y no corta nunca, y 250 a 500 USD '
                 'cortan pero dejan 3 a 6 OA a la vez, y la caída de 2022 pasa de 9,6 % a 28 a 50 %. Lo que se quiere es lo '
                 'de las dos: 1 sola OA y que se corte a los 100 a 300 USD (con 0,1 ETH, entre 1.000 y 3.000 USD de precio). '
                 'En H009 la OA de enero de 2022 queda 790 días abierta y bloquea el único cupo; sin eso entrarían las '
                 'compras de 2023, que con 3 OA (H008, 500 USD) dieron +325 USD. Como el cupo se calcula con la pérdida '
                 'máxima de cada momento, se deja en 1.000 USD cuando no hay OA (cupo 1) y se baja cuando ya hay una, y a la '
                 'vez los niveles pasan a un tramo de 360 ticks bajo el máximo, donde el precio casi nunca está, para que '
                 'con el cupo mayor no entre una segunda OA. Cada corte cuesta lo que se haya fijado, y cortar más seguido '
                 'puede perder más que esperar (lo que pasó con 19 cortes en H000). Si un corte de 100 USD ocurre varias '
                 'veces en la caída de 2022 se pierde más de los 250 USD que se pierden esperando; no se sabe cuál pesa más.',
    'comprobacion': 'La de 1.000 USD no cambia ninguna regla: tiene que dar parecido a la combinación sin filtro de H011 '
                    '(0,560; no igual, porque se regenera cada hora y no cada 12). Mirar cuántos cierres hay por pérdida '
                    'máxima en cada una, que el máximo de OA a la vez siga en 1 (si sale 2 o más, la política está mal) y '
                    'cuántas compras entran en 2023. Cuenta como mejora un corte que suba el puntaje contra 0,560 y, para '
                    'superar la mejor de H006 (0,650, que no opera), la cuenta tiene que ganar plata con menos caída. Si la '
                    'ganadora cae en 100, el borde, sigue otra hipótesis. No hay azar: cada valor es una corrida.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': '1.000 USD sin OA abierta; con una abierta, 100, 150, 200, 300, 500 o 1.000 USD',
                        'inicial': 1000.0, 'rango': (100.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Con OA abierta, pérdida máxima de 100, 150, 200, 300, 500 o 1.000 USD y niveles al tope del rango; '
                       'sin OA, la mitad de abajo del rango visto',
              'azar': False, 'semilla': None,
              'opciones': ['corte_1000', 'corte_500', 'corte_300', 'corte_200', 'corte_150', 'corte_100']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

CORTE = {'corte_1000': 1000.0, 'corte_500': 500.0, 'corte_300': 300.0, 'corte_200': 200.0, 'corte_150': 150.0,
         'corte_100': 100.0}


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    if e.n_oa == 0:
        hasta = e.minimo + 0.5 * (e.maximo - e.minimo)
        forma = niv.tramo(e.minimo, hasta)
        return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles,
                      perdida_max=1000.0)
    if CORTE[p.d] >= 1000.0:
        # Sin corte propio: sigue igual que sin OA, para que esta combinación sea la referencia.
        hasta = e.minimo + 0.5 * (e.maximo - e.minimo)
        forma = niv.tramo(e.minimo, hasta)
        return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles,
                      perdida_max=1000.0)
    # Con una OA abierta los niveles van al tope del rango (360 ticks bajo el máximo): ahí casi nunca llega el precio.
    desde = max(e.minimo, e.maximo - 2 * p.n * niv.TICK)
    forma = niv.tramo(desde, e.maximo)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles,
                  perdida_max=CORTE[p.d])
