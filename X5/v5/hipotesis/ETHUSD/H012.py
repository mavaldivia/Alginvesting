HIPOTESIS = {
    'id': 'H012',
    'activo': 'ETHUSD',
    'compara_con': 'H011',
    'cambio': 'Los 180 niveles quedan en la mitad de abajo del rango visto solo cuando el precio está bajo su media de 90 días '
              'por 0, 5, 10, 15 o 20 % o más (o sin filtro); si no, pasan al 5 % de más abajo, donde casi no se compra (6 '
              'corridas). Lo demás igual a la combinación sin filtro de H011: regenerados cada 12 horas, A en 6 USD, '
              'factor_B en 0,2 y pérdida máxima en 1.000 USD. Sin filtro es esa combinación otra vez.',
    'mecanismo': 'H011 probó la volatilidad y no ayudó. Antes de elegir otra variable miré, para cada hora del aprendizaje, en qué '
                 'porcentaje una compra no sube 2 % en los 90 días siguientes (base 6,1 %). Contra el precio sobre su media de '
                 '90 días: bajo -20 % da 0 %, entre -20 y -10 % 4 %, entre -10 y -5 % 5 %, entre -5 y 0 % 7 %, entre 0 y 5 % '
                 '16 %, entre 5 y 10 % 10 %, y de ahí para arriba 4 a 5 %. Con el retorno de 90 días pasa parecido: con caída '
                 'de más de 10 % queda en 0 a 2 % y con retorno entre -10 y +10 % sube a 12 a 20 %. O sea, comprar cuando el '
                 'precio ya cayó bien bajo su media casi siempre se recupera, y lo que se cuelga se compra cerca de la media, '
                 'en un mercado lateral. Eso va en la misma dirección de H008, donde repartir los niveles abajo mejoró. '
                 'Con el filtro solo se opera en caídas de al menos 5 a 20 % bajo la media de 90 días, y los primeros 90 días '
                 'no hay media, así que no se compra (la compra de enero de 2022, que quedó 790 días abierta, no entra). '
                 'No se sabe si funciona fuera de este periodo: el aprendizaje trae sobre todo 2022 como caída larga, y con '
                 '2.160 horas de media un filtro así deja de comprar semanas o meses.',
    'comprobacion': 'Sin filtro tiene que dar lo mismo que la combinación sin filtro de H011 (3.253 USD, caída de 9,6 %, 65 '
                    'compras); si no calza, la política está mal. Mirar cuántas compras quedan con cada filtro, si la OA de '
                    'enero de 2022 deja de comprarse y si se pierde la ganancia de 2024 y 2025. Cuenta como mejora un filtro '
                    'que suba el puntaje contra 0,560 y, para superar la mejor de H006 (0,650, que no opera), la cuenta '
                    'tiene que ganar plata con menos caída. Si la ganadora cae en 20 %, el borde, sigue otra hipótesis. No hay '
                    'azar: cada valor es una corrida y el filtro se apoya en un solo periodo largo de caída.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 1.000 USD', 'inicial': 1000.0, 'rango': (1000.0, 1000.0)},
        'delta_h': {'regla': 'Cada 12 horas', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'd': {'regla': 'Niveles parejos entre el mínimo visto y ese mínimo más la mitad del rango visto si el precio está '
                       'bajo su media de 90 días por el umbral; si no, más el 5 % del rango',
              'azar': False, 'semilla': None,
              'opciones': ['sin_filtro', 'bajo_0', 'bajo_5', 'bajo_10', 'bajo_15', 'bajo_20']},
    },
}

from collections import deque

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = {'sin_filtro': None, 'bajo_0': 0.0, 'bajo_5': 0.05, 'bajo_10': 0.10, 'bajo_15': 0.15, 'bajo_20': 0.20}
HORAS = 24 * 90

# Precios que la política ya vio. Se vacía cuando `e.ts` no avanza: el mismo módulo corre varias combinaciones seguidas
# y sin eso la segunda partiría con los precios de la primera.
_visto = {'ts': None, 'precios': deque(maxlen=HORAS), 'suma': 0.0}


def _ver(e):
    v = _visto
    if v['ts'] is not None and e.ts <= v['ts']:
        v['precios'].clear()
        v['suma'] = 0.0
    v['ts'] = e.ts
    if e.precio is None:
        return
    if len(v['precios']) == HORAS:
        v['suma'] -= v['precios'][0]
    v['precios'].append(e.precio)
    v['suma'] += e.precio


def politica(e, p):
    _ver(e)
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    umbral = UMBRAL[p.d]
    opera = True
    if umbral is not None:
        # Sin 90 días de precios no hay media y no se compra.
        opera = len(_visto['precios']) == HORAS and e.precio < (1 - umbral) * _visto['suma'] / HORAS
    hasta = e.minimo + (0.5 if opera else 0.05) * (e.maximo - e.minimo)
    if not opera:
        # Al principio el rango visto mide pocos ticks y el 5 % no alcanza para los n niveles: se alarga lo justo.
        hasta = min(e.maximo, max(hasta, e.minimo + 2 * p.n * niv.TICK))
    forma = niv.tramo(e.minimo, hasta)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
