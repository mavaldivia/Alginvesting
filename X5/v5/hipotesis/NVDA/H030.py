HIPOTESIS = {
    'id': 'H030',
    'activo': 'NVDA',
    'compara_con': 'H029',
    'cambio': 'La zona de arriba, que baja la pérdida máxima a 45 o 55 USD, deja de definirse solo por el rango visto y se prueba con el máximo de las últimas 50 velas (drawdown_50 de X3): precio a menos de 2, 5 o 10 % de ese máximo, el 30 % de arriba del rango visto de siempre, '
              'o las dos condiciones a la vez (5 zonas por 2 pérdidas máximas por Δ de 2 o 3 días: 20 combinaciones). Lo demás es la ganadora de H029: banda de 6 % con el 80 % de los niveles al azar y el resto parejo, A en 6 USD, factor_B en 0,7, '
              'pérdida máxima de 65 USD fuera de la zona, espera de 35 %, 250 niveles y nivel de riesgo 14. Cada combinación corre 28 semillas (560 corridas).',
    'mecanismo': 'En H028 la pérdida máxima de 45 USD dentro del 30 % de arriba del rango visto dio 3,26 contra 2,12 sin zona (65 USD en todo): la regla de zona vale más de un punto. Desde la espera de 35 % (2022-01-24), el precio está en ese 30 % de arriba el 71,9 % de las horas. '
                 'El rango visto cuenta desde el inicio de los datos, así que en 2024 a 2026 casi siempre está arriba (99, 91 y 84 % de las horas) y la zona deja de distinguir momentos. El precio a menos de 2, 5 y 10 % del máximo de las últimas 50 velas ocurre el 41,1, 69,0 y 90,0 % de las horas, '
                 'y la posición en el rango visto y esa distancia se correlacionan 0,40: son dos señales distintas. Se eligen estos tres umbrales porque dan zonas de 41, 69 y 90 % de las horas, alrededor del 72 % de la zona actual. '
                 'No se sabe si la regla vale por estar cerca de un máximo de largo plazo (el rango visto) o de corto plazo (50 velas), ni si la combinación de las dos filtra mejor. Es un camino de precios.',
    'comprobacion': 'La combinación de zona por rango visto de 30 %, 45 USD dentro y Δ de 2 días es la ganadora de H029 otra vez (3,261; 35.399 USD, peor caída de 47,9 %; el promedio de sus 24 semillas fue 3,286) y tiene que dar parecido con 28 semillas. Cuenta como mejora una combinación '
                    'con puntaje sobre 3,261 y 12 compras al año o más. Mirar el promedio por zona (r30, d2, d5, d10 y r30d5), por pérdida máxima de dentro (45 y 55 USD) y por Δ, la peor caída (pesa la mitad en el puntaje), el máximo de OA, las corridas quemadas y el resultado por año. '
                    'Si la ganadora queda en un borde (d2 o d10, 55 USD, Δ de 3 días) la siguiente lo pasa; si ninguna de las zonas por 50 velas supera a r30, el rango visto sigue siendo la mejor definición.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD fuera de la zona de arriba; dentro vale 45 o 55 USD (va en la etiqueta d)',
                        'inicial': 65.0, 'rango': (45.0, 65.0)},
        'delta_h': {'regla': 'Cada 2 o 3 días', 'inicial': 48.0, 'rango': (48.0, 72.0), 'opciones': [48.0, 72.0]},
        'd': {'regla': 'Zona de arriba y pérdida máxima de dentro: "r30_p45" es el 30 % de arriba del rango visto con 45 USD dentro; "d5_p45" es el precio a menos de 5 % del máximo de las últimas 50 velas '
                       '(drawdown_50); "r30d5_p45" pide las dos. Espera de 35 % antes de poner niveles; niveles al azar con el 80 % en la banda del 6 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 28, 'opciones': ['r30_p45', 'r30_p55', 'd2_p45', 'd2_p55', 'd5_p45', 'd5_p55', 'd10_p45', 'd10_p55', 'r30d5_p45', 'r30d5_p55']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.8
ANCHO = 0.06
ZONA = 0.30
ESPERA = 0.35


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def _distancia_maximo_50(e):
    """Qué tan abajo está el precio del máximo de las últimas 50 velas (fracción, 0 = en el máximo); None si X3 aún no la trae."""
    dd = e.mercado.get('drawdown_50') if e.mercado else None
    if dd is None or dd != dd:
        return None
    return -float(dd)


def _arriba(e, tipo):
    pos = _posicion(e)
    por_rango = pos is not None and pos >= 1.0 - ZONA
    if tipo == 'r30':
        return por_rango
    dd = _distancia_maximo_50(e)
    umbral = int(tipo.split('d')[-1]) / 100
    por_maximo = dd is not None and dd <= umbral
    return (por_rango and por_maximo) if tipo.startswith('r30') else por_maximo


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    zona_txt, pm_txt = p.d.split('_')
    pm_zona = float(pm_txt[1:])
    pm = pm_zona if _arriba(e, zona_txt) else p.perdida_max
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
