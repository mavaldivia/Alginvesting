HIPOTESIS = {
    'id': 'H013',
    'activo': 'GOOGL',
    'compara_con': 'H012',
    'cambio': 'Qué tan ancha es la banda bajo el precio donde va el 80 % de los niveles (8, 10, 12 o 15 % del precio), cada cuánto se '
              'regeneran los niveles (3, 5, 7 o 10 días) y A (2,5, 3 o 4 USD), todas las combinaciones (48 combinaciones). Los '
              'niveles se sortean al azar y cada combinación corre 12 semillas (576 corridas). Lo demás igual a la ganadora de '
              'H012: 250 niveles, factor_B en 1, pérdida máxima en 75 USD, 20 % de los niveles parejo en todo el rango.',
    'mecanismo': 'En H012 N, factor_B y la pérdida máxima ya se movieron con niveles al azar: N subió el puntaje hasta el tope (180, 220 '
                 'y 250: 1,94, 2,23 y 2,42), factor_B también (0,5, 0,75 y 1: 2,06, 2,22 y 2,30) y la pérdida máxima tiene el '
                 'óptimo adentro (65, 75, 85 y 95 USD: 1,92, 2,51, 2,37 y 1,99). El ancho de la banda (10 %), Δ (7 días) y A '
                 '(3 USD) se eligieron con otra forma, otra cantidad de niveles y una sola grilla: la banda de 10 % fue la mejor de '
                 '3, 5, 7 y 10 % (L006) y de 10, 25, 50 y 70 % (L005), pero nunca se probó entre 10 y 25; Δ se movió con la '
                 'grilla pareja de 180 niveles (H004); A con la banda de 10 % y 180 niveles (H009), donde 3 y 4,5 quedaron a '
                 '0,04. Ejemplo con el precio en 200 USD: la banda del 10 % va de 180 a 200 y con 250 niveles, 200 dentro, '
                 'quedan a 0,10 USD uno del otro; con 15 % la banda mide 30 USD y quedan a 0,15. Con 250 niveles las tres cosas '
                 'pueden haberse movido. Se cruzan porque las tres cambian cuántas OA hay abiertas y a qué distancia del precio. '
                 'No se sabe cuánto es suerte: se mide con 12 semillas.',
    'comprobacion': 'La combinación de banda del 10 %, Δ de 7 días y A en 3 USD es la ganadora de H012 (promedio de 2,919 por semilla con '
                    '15 semillas, valor final de 16.666 USD y peor caída de 60,9 %): tiene que quedar cerca, con las mismas 12 '
                    'primeras semillas. Cuenta como mejora una combinación con puntaje sobre 2,888 y 12 compras al año o más. '
                    'Mirar máximo de OA, compras, peor caída (pesa la mitad en el puntaje) y el 2022 (-1.156 USD en H012). Si la '
                    'ganadora queda en un borde (banda de 8 o de 15 %, Δ de 3 o de 10 días, A de 2,5 o de 4) la siguiente lo pasa.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A de 2,5, 3 o 4 USD', 'inicial': 3.0, 'rango': (2.5, 4.0), 'opciones': [2.5, 3.0, 4.0]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Siempre 75 USD', 'inicial': 75.0, 'rango': (75.0, 75.0)},
        'delta_h': {'regla': 'Cada 3, 5, 7 o 10 días', 'inicial': 168.0, 'rango': (72.0, 240.0),
                    'opciones': [72.0, 120.0, 168.0, 240.0]},
        'd': {'regla': 'Niveles al azar: el 80 % en la banda del 8, 10, 12 o 15 % bajo el precio y el 20 % parejo en todo el '
                       'rango (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 12, 'opciones': ['a08', 'a10', 'a12', 'a15']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.8


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    ancho = int(p.d[1:]) / 100
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250 (254 en NVDA H012). Con todo el reparto
    # ocupado por OA no queda ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan
    # fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles)
