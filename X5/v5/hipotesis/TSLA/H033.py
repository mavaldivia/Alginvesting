import pandas as pd

HIPOTESIS = {
    'id': 'H033',
    'activo': 'TSLA',
    'compara_con': 'H032',
    'cambio': 'Se agrega un filtro de tendencia: si el precio está bajo 0,90, 0,95 o 1,00 veces la media de 200 velas (sma_200 de X3) no se ponen niveles nuevos (solo dos niveles en el mínimo visto, que casi no se compran), o sin filtro. '
              'Se prueba en cuatro fechas de partida (2022-01-24, 05-23, 08-01 y 11-08), con 34 semillas por combinación (16 combinaciones, 544 corridas). '
              'Lo demás es la ganadora de H029: tramo de 50 % con techo extendido de 0,80 veces la media de 200 velas, pérdida máxima de 85 USD dentro de la mitad de abajo del rango visto y 150 USD fuera, 250 niveles al azar, A en 25 USD, factor_B en 1, Δ de 24 horas y nivel de riesgo 14.',
    'mecanismo': 'En H032 TSLA dio 12 solo con partidas desde el 2022-11-08 y con las de antes la cuenta se destruyó (en pruebas de una semilla, 71 USD con la del 2022-01-24 y 180 USD con la del 2022-05-23, contra 24.179 USD con la del 2022-11-08): la espera de 100 % es el filtro y se eligió mirando el 2022. '
                 'Una regla que no dependa de haber visto el 2022 es no poner niveles mientras el precio esté bajo su media reciente, o sea en plena caída. '
                 'Antes de esta hipótesis se probó en una sola semilla (no está en las 544 corridas) pausar los niveles según la caída de la cuenta (20, 30 y 40 %): con la partida del 2022-01-24 dio 304 USD las tres veces contra 71 sin pausa, y una lectura posible, no medida, es que la cuenta pasa los tres umbrales entre dos cambios de niveles (que son cada 24 horas) y la pausa reacciona tarde. '
                 'En una sola semilla el filtro de tendencia dio, con umbrales de 0,95 y 1,00, 2.894 y 3.378 USD con la partida del 2022-01-24 y 2.166 y 2.334 con la del 2022-05-23 (contra 71 y 180), y 10.539 y 6.330 con la del 2022-11-08 (contra 24.179): salva las partidas que se hunden y cuesta mucho en la que no. '
                 'No se sabe si con 34 semillas el filtro deja un promedio entre fechas mayor que sin filtro ni dónde queda el umbral; la prueba mide eso, y no se busca una fecha mejor. Es un camino de precios y las fechas son del mismo periodo.',
    'comprobacion': 'La combinación sin filtro con partida del 2022-11-08 es la ganadora de H029 y H031 otra vez (12,183 y 12,313) y tiene que dar parecido con 34 semillas. Cuenta como mejora una combinación con puntaje sobre 12,313 y 12 compras al año o más, aunque aquí no es el objetivo. '
                    'Mirar, para cada umbral, el promedio sobre las cuatro fechas y el mínimo: si con filtro las partidas de 2022-01-24, 05-23 y 08-01 dejan de quemarse y el promedio entre fechas queda sobre el de sin filtro, el filtro de tendencia reemplaza a la espera; si pierde mucho en 2022-11-08 y gana poco en las otras, la espera de 100 % sigue siendo mejor. '
                    'Mirar también las corridas quemadas, el valor final, la peor caída (pesa la mitad en el puntaje), las compras y el 2022 de cada combinación.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio. Con el filtro puesto son solo 2 niveles, en el mínimo visto', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 25 USD', 'inicial': 25.0, 'rango': (25.0, 25.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 150 USD fuera de la mitad de abajo del rango visto; dentro vale 85 USD',
                        'inicial': 150.0, 'rango': (85.0, 150.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Filtro de tendencia y fecha de partida: "k095@2022-05-23" no pone niveles nuevos mientras el precio esté bajo 0,95 veces la media de 200 velas y parte el 2022-05-23; "sin@..." no filtra. '
                       'Los niveles van al azar desde el mínimo visto hasta el mayor entre el 50 % del rango visto y 0,80 veces la media de 200 velas (sma_200); la semilla fija el sorteo',
              'azar': True, 'semilla': 0, 'semillas': 34, 'opciones': ['sin@2022-01-24', 'sin@2022-05-23', 'sin@2022-08-01', 'sin@2022-11-08', 'k090@2022-01-24', 'k090@2022-05-23', 'k090@2022-08-01', 'k090@2022-11-08', 'k095@2022-01-24', 'k095@2022-05-23', 'k095@2022-08-01', 'k095@2022-11-08', 'k100@2022-01-24', 'k100@2022-05-23', 'k100@2022-08-01', 'k100@2022-11-08']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
TRAMO = 0.50
K = 0.80
ZONA = 0.50
PM_ZONA = 85.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def _media_200(e):
    """Media de 200 velas de X3; None si aún no la trae."""
    m = e.mercado.get('sma_200') if e.mercado else None
    if m is None or m != m:
        return None
    return float(m)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    filtro_txt, fecha = p.d.split('@')
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de abajo del rango visto (posición hasta 0,50).
    if pos is not None and pos <= ZONA:
        pm = PM_ZONA
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(perdida_max=pm)
    media = _media_200(e)
    # Filtro: el precio está bajo su media reciente. Quedan dos niveles en el mínimo visto, que no se compran salvo que el
    # precio vuelva a ese mínimo; las OA abiertas siguen. Sin media (primeras 200 velas) no se filtra.
    if filtro_txt != 'sin' and media is not None and e.precio < int(filtro_txt[1:]) / 100 * media:
        return Ajuste(niveles=(e.minimo, e.minimo + 0.01), perdida_max=pm)
    techo = e.minimo + (e.maximo - e.minimo) * TRAMO
    if media is not None:
        techo = min(max(techo, K * media), e.maximo)
    forma = niv.tramo(e.minimo, techo)
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan aparte de N: con tope alto la lista puede pasar de 250. Se entregan solo los 250 más cercanos al precio;
    # las OA que quedan fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
