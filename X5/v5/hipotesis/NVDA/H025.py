HIPOTESIS = {
    'id': 'H025',
    'activo': 'NVDA',
    'compara_con': 'H023',
    'cambio': 'A deja de ser un número fijo en dólares y se prueba como porcentaje del precio de ese momento: fijo en 6 o 7 USD (los controles), o el '
              '3, 4, 5, 6 o 8 % del precio (con un piso de 1 USD). Se cruza con Δ de 3 o 4 días y factor_B en 0,7 o 0,85 (28 combinaciones). Lo demás '
              'es la ganadora de H023: espera de 35 % antes de poner niveles, pérdida máxima de 65 USD fuera del 30 % de arriba del rango visto y '
              '45 USD dentro, nivel de riesgo 14 y 250 niveles al azar con el 80 % en la banda del 8 % bajo el precio y el 20 % parejo. Cada '
              'combinación corre 20 semillas (560 corridas).',
    'mecanismo': 'El precio de NVDA en los datos va de 29,9 USD (2022-01-03) a 11,9 (2022-10-19), 47,7 (2024-01-02), 182,5 (2025-08-08) y 134,6 '
                 '(2026-12-22). Con A fijo en 6 USD, en la mejor corrida de H024 A fue entre el 2,5 y el 54,5 % del precio, con 5,5 % en la mediana de todo el '
                 'periodo. En dos de las primeras actualizaciones de esa corrida, 112 de 152 niveles (2022-01-27) y 113 de 151 (2022-02-23) '
                 'quedaron a menos de A del precio y se descartaron; en el resto del periodo casi ninguno (9,6 % en el promedio de las 585 '
                 'actualizaciones). Ejemplo con A en 5 % del precio: 0,6 USD '
                 'con el precio en 12 y 6,7 USD con el precio en 134,6, contra 6 USD fijos, que son el 50 % y el 4,5 % de esos precios. En H014 '
                 'se probó atar A y la pérdida máxima al precio juntas (A en 1,5 a 4 % y pérdida máxima en 10 a 30 %) y no ganó, pero A '
                 'sola como porcentaje no se midió, y en H022 se probó A según la caída de la cuenta, que es otra variable. En ANT y '
                 'AMZN A como porcentaje no superó al fijo (con 32 días y con un precio que se triplica); NVDA pasa de 11,9 a 214 USD '
                 '(unas 18 veces) desde el mínimo de 2022, así que es el caso donde más podría importar. No se sabe si sube o baja.',
    'comprobacion': 'La combinación de A fijo en 7 USD, Δ de 3 días y factor_B en 0,7 es la ganadora de H023 otra vez (3,141; 33.535 USD, peor caída '
                    'de 42,4 %): tiene que dar parecido con 20 semillas. Cuenta como mejora una combinación con puntaje sobre 3,177 (la mejor de '
                    'NVDA, de H024) y 12 compras al año o más. Mirar el promedio por regla de A: si algún porcentaje queda sobre los fijos '
                    'de 6 y 7 USD, A tiene que seguir al precio; si todos bajan, A fijo era mejor. Mirar el resultado por año (2022 en -335 '
                    'USD en H024 y 2026 en +6.202), que es donde A fijo y porcentaje más se diferencian, la peor caída (pesa la mitad en el puntaje) '
                    'y el máximo de OA. Si la ganadora queda en un borde (3 u 8 %, Δ de 3 o de 4 días, factor_B de 0,7 o de 0,85) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A fijo de 6 o 7 USD, o el 3, 4, 5, 6 u 8 % del precio de ese momento (va en la etiqueta d), con un piso de 1 USD',
              'inicial': 7.0, 'rango': (1.0, 20.0)},
        'factor_b': {'regla': 'factor_B de 0,7 o 0,85', 'inicial': 0.7, 'rango': (0.7, 0.85), 'opciones': [0.7, 0.85]},
        'perdida_max': {'regla': 'Pérdida máxima de 65 USD fuera del 30 % de arriba del rango visto; dentro vale 45 USD',
                        'inicial': 65.0, 'rango': (45.0, 65.0)},
        'delta_h': {'regla': 'Cada 3 o 4 días', 'inicial': 72.0, 'rango': (72.0, 96.0), 'opciones': [72.0, 96.0]},
        'd': {'regla': 'Regla de A: "f7" es A fijo en 7 USD y "p5" es A en 5 % del precio de ese momento. Espera de 35 % antes de poner niveles y '
                       'niveles al azar con el 80 % en la banda del 8 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 20, 'opciones': ['f6', 'f7', 'p3', 'p4', 'p5', 'p6', 'p8']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.08
PESO = 0.8
PM_ZONA = 45.0
ZONA = 0.30
ESPERA = 0.35
A_PISO = 1.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    valor = float(p.d[1:])
    a = valor if p.d[0] == 'f' else max(A_PISO, valor / 100 * e.precio)
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 30 % de arriba del rango visto (posición desde 0,70).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = PM_ZONA
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(a=a, perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, a=a, perdida_max=pm)
