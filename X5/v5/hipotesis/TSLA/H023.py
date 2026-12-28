HIPOTESIS = {
    'id': 'H023',
    'activo': 'TSLA',
    'compara_con': 'H022',
    'cambio': 'Se sigue moviendo el nivel de riesgo con la espera de 100 %: pasa de 5 a 8, o sea un tope de OA de 0,78 en vez de 0,675 veces la cuenta. Todo lo '
              'demás es igual a H022 para comparar celda por celda: pérdida máxima de dentro de la mitad de abajo del rango visto de 85 o 95 USD, A en 20 o '
              '25 USD y factor_B en 0,7, 0,85 o 1 (12 combinaciones), espera de 100 % antes de poner niveles, pérdida máxima de 250 USD fuera de '
              'la zona, Δ de 24 horas y 180 niveles al azar en el tercio de abajo del rango visto. Cada combinación corre 45 semillas (540 '
              'corridas).',
    'mecanismo': 'En H022 el nivel 5 subió el puntaje de la mejor de 5,149 (nivel 0) a 6,007 (11.708 USD, peor caída de 37,9 %). Su peor caída es del 2024-02-27 al '
                 '2024-04-22: la cuenta pasa de 6.904 a 4.288 USD con 45 OA y el precio de 204,5 a 140,3, y en el fondo el tope de OA es '
                 '34 con 43 OA abiertas, o sea que el tope ya no deja comprar más durante la caída. En toda la corrida el tope máximo fue 93 y las '
                 'OA máximas 45: el tope solo aprieta cuando la cuenta cae, porque depende del valor de la cuenta. Ejemplo con la cuenta en 4.288 '
                 'USD y pérdida máxima de 85 USD: el tope es floor(0,675 x 4.288 / 85) = 34 con nivel 5 y floor(0,78 x 4.288 / 85) = 39 con nivel 8. '
                 'Más tope deja más OA en una caída, y no se sabe si el valor que se gana en 2023 compensa esa caída; con nivel 0 a 5 '
                 'la mejora fue de +0,86. En H019, sin espera, nivel 7 no ayudó (3,274 contra 3,315, con 22,5 % de corridas quemadas), así '
                 'que el nivel puede tener un óptimo entre 5 y 8 o cambiar con la espera.',
    'comprobacion': 'Cada celda se compara contra la misma celda de H022 con nivel 5 (por ejemplo, 85 USD, A en 20 USD y factor_B en 0,85: 6,007 en la mejor, '
                    'promedio de 6,080 por semilla con 45 semillas, 11.708 USD, peor caída de 37,9 %). Si el puntaje sube con nivel 8, más tope sigue '
                    'ayudando; si baja y las corridas quemadas suben sobre 0 %, el óptimo está entre 5 y 8. Cuenta como mejora una combinación con puntaje '
                    'sobre 6,007 y 12 compras al año o más. Mirar el promedio por pérdida máxima de dentro, por A y por factor_B, el resultado por año '
                    '(2022 en -682 USD en H022), la peor caída (pesa la mitad en el puntaje) y el máximo de OA. Si la ganadora queda en un borde (factor_B '
                    'de 0,7 o de 1, A de 20 o de 25, 85 o 95 USD) la siguiente lo pasa; factor_B de 1 es el tope.',
    'nivel_riesgo': 8,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles libres, más las OA abiertas (que suman a la lista)', 'inicial': 180, 'rango': (2, 250)},
        'a': {'regla': 'A de 20 o 25 USD', 'inicial': 20.0, 'rango': (20.0, 25.0), 'opciones': [20.0, 25.0]},
        'factor_b': {'regla': 'factor_B de 0,7, 0,85 o 1 (el tope de factor_B)', 'inicial': 0.85, 'rango': (0.7, 1.0), 'opciones': [0.7, 0.85, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima de 250 USD fuera de la mitad de abajo del rango visto; dentro vale 85 o 95 USD (va en la etiqueta d)',
                        'inicial': 250.0, 'rango': (85.0, 250.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Pérdida máxima de dentro de la zona: "z85" es 85 USD con el precio en la mitad de abajo del rango visto. Espera de 100 % '
                       'antes de poner niveles y niveles al azar en el tercio de abajo del rango visto (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 45, 'opciones': ['z85', 'z95']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ZONA = 0.50
ESPERA = 1.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en la mitad de abajo del rango visto (posición hasta 0,50).
    if pos is not None and pos <= ZONA:
        pm = float(p.d[1:])
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    forma = niv.tramo(e.minimo, e.minimo + (e.maximo - e.minimo) / 3.0)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles, perdida_max=pm)
