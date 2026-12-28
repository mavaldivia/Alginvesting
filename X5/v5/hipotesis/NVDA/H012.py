HIPOTESIS = {
    'id': 'H012',
    'activo': 'NVDA',
    'compara_con': 'H007',
    'cambio': 'Qué tan ancha es la banda bajo el precio (5, 8, 10, 12 o 15 % del precio), qué parte de los niveles va en esa banda '
              '(60, 80 o 95 %, el resto parejo en todo el rango) y cuántos niveles hay (100, 180 o 250), todas las combinaciones '
              '(45 combinaciones). Los niveles se sortean al azar dentro de esa forma y cada combinación corre 12 semillas '
              '(540 corridas). Lo demás igual a la ganadora de H007: A en 6 USD, factor_B en 1, pérdida máxima en 50 USD, '
              'regenerados cada 24 horas.',
    'mecanismo': 'En H007 juntar los niveles cerca del precio subió el valor final de 7.940 a 19.443 USD (2.614 compras contra '
                 '900). En H008 se vio que con 180 niveles la banda del 10 % daba 23.858 USD, más que la del 15 %, y que con '
                 '720 la banda angosta empeoraba porque las OA llenaban todos los niveles (L006, L007). Aquellas corridas eran '
                 'una por combinación y con niveles regulares: no se sabe cuánto de cada pico es de la grilla. Ejemplo con el '
                 'precio en 240 y 180 niveles, 80 % en la banda: con 15 % la banda mide 36 USD y caen 24 niveles dentro de un A '
                 'de 6 USD; con 5 % mide 12 USD y caen 72. Más niveles pegados compran más veces en una misma baja, pero las OA '
                 'ocupan niveles y el tope de OA frena antes. Por eso se cruzan las tres cosas: no se sabe cuál manda. Con el '
                 'azar, cada semilla sortea de nuevo dónde cae cada nivel, así que el promedio por combinación y su error '
                 'estándar dicen cuánto sostiene la forma y cuánto era suerte de la grilla. Ojo: H007 era regular (error '
                 'estándar 0), así que su puntaje no es del todo comparable con el de una combinación con 12 semillas.',
    'comprobacion': 'El control es la combinación de 180 niveles con banda de 15 % y 80 % en la banda (a15_p80): en H007, regular, '
                    'dio 19.443 USD, peor caída de 31,2 % y puntaje 1,748. Con azar debería quedar cerca; si el promedio cae '
                    'a menos de la mitad, el valor de H007 era de esa grilla. Cuenta como mejora una combinación con puntaje '
                    'sobre 1,748 y 12 compras al año o más. Mirar compras, máximo de OA (el simulador deja hasta 250 OE), peor '
                    'caída y el desvío entre semillas. Si la ganadora queda en banda de 5 % se prueba una más angosta; si '
                    'queda en 15 %, una más ancha; si queda en 250 niveles ahí se queda, es el tope.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Hasta 100, 180 o 250 niveles libres, más las OA abiertas (con una banda angosta dos niveles pueden caer '
                       'en el mismo precio y queda uno). Si las OA pasan de 250, se entregan solo los 250 más cercanos al precio', 'inicial': 180, 'rango': (2, 250), 'opciones': [100, 180, 250]},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Siempre 50 USD', 'inicial': 50.0, 'rango': (50.0, 50.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Niveles al azar: la banda bajo el precio mide 5, 8, 10, 12 o 15 % del precio (aXX) y en ella va el 60, '
                       '80 o 95 % de los niveles (pYY); el resto va parejo en todo el rango. La semilla fija el sorteo',
              'azar': True, 'semilla': 0, 'semillas': 12,
              'opciones': [f'a{a:02d}_p{p}' for a in (5, 8, 10, 12, 15) for p in (60, 80, 95)]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250


def _forma(nombre, e):
    # 'a10_p80': banda de 10 % del precio y 80 % de los niveles dentro de ella.
    ancho, peso = (int(x[1:]) / 100 for x in nombre.split('_'))
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    return niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=_forma(p.d, e), modo='azar', semilla=p.semilla,
                          oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden juntarse más de 250 (251 con N de 250 el 2026-12-08). Con
    # todo el reparto ocupado por OA no queda ninguna OE que reponer, así que se entregan solo los 250 más cercanos al precio;
    # las OA que quedan fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles)
