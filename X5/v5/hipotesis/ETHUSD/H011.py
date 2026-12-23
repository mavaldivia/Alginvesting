HIPOTESIS = {
    'id': 'H011',
    'activo': 'ETHUSD',
    'compara_con': 'H009',
    'cambio': 'Los 180 niveles quedan en la mitad de abajo del rango visto solo cuando la volatilidad de 7 días (vol_7d de X3) '
              'está sobre 0, 0,42, 0,5, 0,6, 0,7 u 0,8; si está bajo ese valor (o todavía no hay dato), pasan al 5 % de '
              'más abajo, donde casi no se compra (6 corridas). Lo demás igual a la combinación de 12 horas de H009: '
              'regenerados cada 12 horas, A en 6 USD, factor_B en 0,2 y pérdida máxima en 1.000 USD. Con 0 es esa '
              'combinación otra vez.',
    'mecanismo': 'En H009 las compras que se quedan colgadas son las que cuestan: la de enero de 2022 (790 días abierta) y la '
                 'de enero de 2026, aún abierta; las otras 63 cierran en horas o días con unos 6 USD. Para ver qué estado '
                 'del mercado se parece a una OA colgada, miré cada hora del aprendizaje (hasta junio de 2026) y conté en qué '
                 'porcentaje el precio no sube 2 % en los 30 días siguientes (base: 9,8 %). Con casi todas las variables de X3 '
                 'no hay relación clara (RSI, distancia a las medias, caída desde el máximo), pero con la volatilidad de 7 '
                 'días baja de forma pareja: 17,6 %, 11,7 %, 8,8 %, 5,5 % y 5,4 % de un quinto al siguiente, de la más baja '
                 'a la más alta. Con poca volatilidad el precio no se mueve lo suficiente para que A de 6 USD (unos 60 USD de '
                 'precio con 0,1 ETH, 2 % a 2.900) se alcance. La compra de enero de 2026 tenía volatilidad 0,48 (un 28 % '
                 'de las horas está bajo eso). Entonces, con volatilidad baja se dejan los niveles tan abajo que casi no '
                 'se compra, y con volatilidad alta se opera como en H009. No se sabe si esto es general o solo de ETHUSD '
                 'en estos años, y el estado se mira solo al regenerar (cada 12 horas), así que una OE ya puesta puede '
                 'llenarse con la volatilidad ya bajando.',
    'comprobacion': 'La de 0 tiene que dar lo mismo que la combinación de 12 horas de H009 (3.253 USD, caída de 9,6 %, 65 '
                    'compras); si no calza, la política está mal. Mirar cuántas compras quedan con cada umbral y si la OA '
                    'de enero de 2026 deja de comprarse. Cuenta como mejora un umbral que suba el puntaje contra 0,560 y, para '
                    'superar la mejor de H006 (0,650, que no opera), la cuenta tiene que ganar más plata sin más caída. No hay '
                    'azar: cada valor es una corrida. Si la ganadora cae en 0,8, el borde de este tramo, sigue otra hipótesis. '
                    'El aprendizaje solo tiene 4,5 años y una OA colgada pesa mucho: no se sabe cuánto de la diferencia es '
                    'suerte.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 1.000 USD', 'inicial': 1000.0, 'rango': (1000.0, 1000.0)},
        'delta_h': {'regla': 'Cada 12 horas', 'inicial': 12.0, 'rango': (12.0, 12.0)},
        'd': {'regla': 'Niveles parejos entre el mínimo visto y ese mínimo más la mitad del rango visto si la volatilidad '
                       'de 7 días está sobre el umbral; si no, más el 5 % del rango',
              'azar': False, 'semilla': None,
              'opciones': ['vol_0', 'vol_042', 'vol_050', 'vol_060', 'vol_070', 'vol_080']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = {'vol_0': 0.0, 'vol_042': 0.42, 'vol_050': 0.50, 'vol_060': 0.60, 'vol_070': 0.70, 'vol_080': 0.80}


def _volatilidad(e):
    v = None if e.mercado is None else e.mercado.get('vol_7d')
    return v if v is not None and v == v else None


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    umbral = UMBRAL[p.d]
    v = _volatilidad(e)
    # Con umbral 0 se opera siempre; con más, sin dato de volatilidad (primera semana) se queda en el tramo defensivo.
    opera = umbral <= 0 or (v is not None and v >= umbral)
    hasta = e.minimo + (0.5 if opera else 0.05) * (e.maximo - e.minimo)
    if not opera:
        # Al principio el rango visto mide pocos ticks y el 5 % no alcanza para los n niveles: se alarga lo justo.
        hasta = min(e.maximo, max(hasta, e.minimo + 2 * p.n * niv.TICK))
    forma = niv.tramo(e.minimo, hasta)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
