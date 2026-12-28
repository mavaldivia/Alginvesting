HIPOTESIS = {
    'id': 'H013',
    'activo': 'NVDA',
    'compara_con': 'H012',
    'cambio': 'A en 4, 5, 6, 8 y 10 USD, factor_B en 0,6 y 1, y pérdida máxima en 30, 50 y 80 USD, todas las combinaciones (30 '
              'combinaciones). Los niveles son los de la ganadora de H012: 250 niveles al azar con el 80 % en la banda del 8 % '
              'bajo el precio y el 20 % parejo, regenerados cada 24 horas. Cada combinación corre 18 semillas (540 corridas).',
    'mecanismo': 'En H012 la forma de los niveles pasó de 19.443 a 32.012 USD (banda de 8 %, 250 niveles) y A, factor_B y '
                 'pérdida máxima siguen donde los dejaron H003, H005 y H002, que se eligieron con la grilla pareja de 180 '
                 'niveles (L004, L005). Con la banda de 8 % y 250 niveles los niveles quedan a unos 0,1 USD uno del otro: un '
                 'solo A de 6 USD tiene unos 60 niveles dentro, y la ganadora llega a 254 OA a la vez. Ejemplo: si el precio '
                 'baja 6 USD se llenan unas 60 OA juntas; con pérdida máxima de 50 USD, 60 OA cortadas suman 3.000 USD de '
                 'pérdida, con 30 USD serían 1.800, pero cada OA se corta antes y puede cerrar una que se habría recuperado. '
                 'Un A más chico saca la OA con menos alza y compra más veces; uno más grande la deja correr. No se sabe '
                 'para qué lado se movió el óptimo con la forma nueva, ni si factor_B de 1 (el tope) sigue siendo mejor que '
                 'uno menor. Se cruzan las tres porque cada una cambia cuántas OA hay abiertas a la vez. Con niveles al '
                 'azar y 18 semillas se ve cuánto de cada diferencia es de la grilla: en H012 la ganadora tuvo desvío 0,200 '
                 'y confiabilidad de 89 % con 12 semillas.',
    'comprobacion': 'La combinación de A en 6, factor_B en 1 y pérdida máxima en 50 USD es la ganadora de H012 (promedio de 2,960 '
                    'por semilla con 12 semillas; la guardada llegó a 32.012 USD con peor caída de 42,3 %): tiene que quedar '
                    'cerca, y las 12 primeras semillas son las mismas. Cuenta como mejora una combinación con puntaje sobre '
                    '2,902 y 12 compras al año o más. Mirar máximo de OA, compras, cierres por pérdida máxima y peor caída '
                    '(pesa la mitad en el puntaje). Si la ganadora cae en un borde (A de 4 o de 10, factor_B de 0,6, pérdida '
                    'máxima de 30 o de 80) la siguiente lo pasa; factor_B de 1 es el tope y ahí se queda.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 4, 5, 6, 8 o 10 USD', 'inicial': 6.0, 'rango': (4.0, 10.0), 'opciones': [4.0, 5.0, 6.0, 8.0, 10.0]},
        'factor_b': {'regla': 'factor_B de 0,6 o 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (0.6, 1.0),
                     'opciones': [0.6, 1.0]},
        'perdida_max': {'regla': 'Pérdida máxima de 30, 50 u 80 USD', 'inicial': 50.0, 'rango': (30.0, 80.0),
                        'opciones': [30.0, 50.0, 80.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Niveles al azar: el 80 % en la banda del 8 % bajo el precio y el 20 % parejo en todo el rango. La '
                       'semilla fija el sorteo',
              'azar': True, 'semilla': 0, 'semillas': 18},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.08
PESO = 0.8


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250 (254 en H012). Con todo el reparto ocupado por
    # OA no queda ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen
    # abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles)
