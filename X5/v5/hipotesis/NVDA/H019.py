HIPOTESIS = {
    'id': 'H019',
    'activo': 'NVDA',
    'compara_con': 'H018',
    'cambio': 'Se pasan los bordes de la ganadora de H018 (más tope de OA con el precio arriba en el rango visto): la zona de arriba pasa a 10, '
              '20 o 30 % del rango, la pérdida máxima de dentro de la zona a 40, 45 o 50 USD y la de fuera de la zona a 80, 100 o 120 '
              'USD. Todas las combinaciones (27 combinaciones). Nivel de riesgo en 14. Los niveles son los de H018: 250 al azar con el '
              '80 % en la banda del 8 % bajo el precio y el 20 % parejo, regenerados cada 24 horas. Cada combinación corre 20 '
              'semillas (540 corridas). A en 8 USD y factor_B en 0,7.',
    'mecanismo': 'En H018 la mejor (2,949; 32.290 USD, peor caída de 46,3 %) quedó en tres bordes a la vez: la zona más angosta (30 % de '
                 'arriba), la pérdida máxima de fuera más alta (80 USD) y, de dentro, la fija de 45 USD. Con zonas de arriba de 30, 50 y 70 % '
                 'el promedio fue 2,94, 2,77 y 2,77, y con pérdida máxima de fuera de 55, 65 y 80 USD, 2,86, 2,74 y 2,55 (promedio de '
                 'todas las zonas, mezclando arriba y abajo). Falta ver si una zona más angosta todavía mejora, o si el óptimo está en '
                 '30 %, y cuánto menos tope conviene fuera. Ejemplo con la cuenta en 10.000 USD y nivel 14: con 45 USD el tope de OA es '
                 'floor(0,99 x 10.000 / 45) = 220, con 40 USD 247 y con 50 USD 198; fuera de la zona, con 80 USD 123, con 100 USD 99 y con '
                 '120 USD 82. Ejemplo de la zona con el mínimo visto en 18 USD y el máximo en 150 USD: un precio de 135 está en '
                 '(135 - 18) / (150 - 18) = 89 % del rango, dentro de la zona de arriba de 30, 20 y 10 %. Con la zona de 10 % el tope '
                 'grande se usa pocas horas (cuando el precio está a menos de un décimo del rango del máximo visto) y puede que casi '
                 'no cambie nada, y con 120 USD fuera quedan solo 82 OA a la vez con la cuenta grande. La pérdida máxima fija de 40 USD '
                 'dio 2,59 en H016 (nivel 25), así que 40 adentro es un riesgo; aquí solo se aplica en la zona.',
    'comprobacion': 'La combinación de zona de 30 %, 45 USD dentro y 80 USD fuera es la ganadora de H018 (promedio de 2,984 por semilla con 30 '
                    'semillas, 32.290 USD, peor caída de 46,3 %, puntaje 2,949) y tiene que dar parecido con las 20 primeras. Cuenta '
                    'como mejora una combinación con puntaje sobre 2,949 y 12 compras al año o más; si supera 3,136 es mejor que la '
                    'de H016, que usó nivel 25. Mirar el promedio por zona (10, 20, 30) y por pérdida máxima de fuera (80, 100, 120): '
                    'si bajan hacia la zona de 10 % el óptimo está más allá. Mirar el resultado por año (2022 en -289 USD y 2024 en '
                    '+11.178 en H018), peor caída, máximo de OA y desvío entre semillas. Si la ganadora queda en un borde (zona de 10 o '
                    'de 30 %, 40 o 50 USD dentro, 80 o 120 USD fuera) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 8 USD', 'inicial': 8.0, 'rango': (8.0, 8.0)},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de fuera de la zona de 80, 100 o 120 USD; dentro de la zona vale 40, 45 o 50 USD (va en la '
                                 'etiqueta d)', 'inicial': 100.0, 'rango': (40.0, 120.0), 'opciones': [80.0, 100.0, 120.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Tamaño de la zona de arriba y pérdida máxima de dentro: "arriba20_45" es el precio en el 20 % de arriba del rango '
                       'visto con 45 USD dentro de la zona. Los niveles son al azar con el 80 % en la banda del 8 % bajo el precio y '
                       'el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 20,
              'opciones': [f'arriba{u}_{z}' for u in (10, 20, 30) for z in (40, 45, 50)]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.08
PESO = 0.8


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    zona, pm_zona = p.d.split('_')
    tamano = int(zona[len('arriba'):]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    # 'arriba20': el precio está en el 20 % de arriba del rango visto (posición desde 0,80).
    if pos is not None and pos >= 1.0 - tamano:
        pm = float(pm_zona)
    if not e.actualiza:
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
