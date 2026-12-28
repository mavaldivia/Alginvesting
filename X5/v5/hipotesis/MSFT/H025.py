HIPOTESIS = {
    'id': 'H025',
    'activo': 'MSFT',
    'compara_con': 'H024',
    'cambio': 'A deja de ser un número fijo en dólares y sigue al precio: A = el mayor entre 34 USD y el 8, 9, 10, 11, 12 o 14 % del precio de ese momento; los controles son A fijo en 35, 36 '
              'y 37 USD. Se cruza con Δ de 12 o 15 días y pérdida máxima de 140 o 180 USD (36 combinaciones). Lo demás es la ganadora de H024: espera de 40 % antes de poner niveles, 90 niveles, '
              'factor_B en 0,5, nivel de riesgo 14 y niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo. Cada combinación corre 24 semillas (864 corridas).',
    'mecanismo': 'Desde que parten los niveles (2022-09-19), el precio de MSFT tiene una mediana de 240,2 USD en 2022 y de 324,3, 418,4, 479,2 y 435,9 USD en 2023, 2024, 2025 y 2026. Con A fijo en 36 USD, '
                 'A es el 15,0 % del precio en 2022, el 11,1 % en 2023 y entre el 7,5 y el 8,6 % en 2024 a 2026. El ATR de 14 horas casi no sube con el precio (mediana de 2,10, 1,90, 2,14, 2,39 y 3,11 USD), '
                 'así que se prueba seguir al precio y no al ATR. En H020 A de 28, 32 y 36 USD dio 1,56, 1,53 y 2,67, en H021 A de 36, 40, 44 y 48 USD dio 3,10, 2,76, 2,38 y 1,70 y en H022 A de 34, 36 y 38 USD dio 3,06, 3,36 y 3,15, '
                 'y en H024 35, 36 y 37 USD dio 3,14, 3,20 y 3,21: siempre con A fijo para todo el periodo, y con el precio entre 240 y 480 USD un A de 40 a 48 USD es el 17 a 20 % del precio de 2022 '
                 'y el 8 a 10 % del de 2025. Con el piso de 34 USD (por A de 28 y 32 USD, que daba poco), el 10 % del precio da A de 34, 34, 41,8, 47,9 y 43,6 USD en 2022 a 2026, el 12 % da 34, 38,9, 50,2, 57,5 y 52,3 '
                 'y el 8 % da 34, 34, 34, 38,3 y 34,9: casi el fijo. No se sabe si el máximo angosto de A en 36 USD es en dólares o es un cierto % del precio, y por eso se prueba. Son 4 años '
                 'de operación (desde fines de 2022) y un solo camino de precios.',
    'comprobacion': 'Los controles son A fijo en 35, 36 y 37 USD con cada Δ y pérdida máxima: tienen que dar parecido a H024 (con espera de 40 %, A de 35, 36 y 37 USD dio 3,98, 4,12 y 3,98 en promedio, y la '
                    'ganadora de H024 con A en 35 USD, Δ de 15 días y pérdida máxima de 140 USD dio 4,398; el control de A en 36 USD, 4,331). Cuenta como mejora una combinación con puntaje sobre 4,398 y 12 compras '
                    'al año o más. Mirar el promedio por regla de A: si algún porcentaje queda sobre los fijos, A tiene que seguir al precio y el óptimo es un % y no una cifra en dólares; si todos bajan, la '
                    'distancia fija era mejor (el 8 % es casi el fijo, así que si el 8 % da lo mismo que los fijos y el 10 a 14 % baja, lo que pierde es el A alto en 2024 a 2026). Mirar el resultado por año (en 2025 A '
                    'vale entre 35 y 67 USD según la regla), la peor caída (pesa la mitad en el puntaje), el máximo de OA y las corridas quemadas. Si la ganadora queda en un borde (8 o 14 %, Δ de 12 o de 15 días, 140 o 180 USD) '
                    'la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 90 niveles libres, más las OA abiertas', 'inicial': 90, 'rango': (2, 250)},
        'a': {'regla': 'A fijo de 35, 36 o 37 USD, o el mayor entre 34 USD y el 8, 9, 10, 11, 12 o 14 % del precio de ese momento (va en la etiqueta d)', 'inicial': 36.0, 'rango': (34.0, 90.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 140 o 180 USD', 'inicial': 140.0, 'rango': (140.0, 180.0), 'opciones': [140.0, 180.0]},
        'delta_h': {'regla': 'Cada 12 o 15 días', 'inicial': 360.0, 'rango': (288.0, 360.0), 'opciones': [288.0, 360.0]},
        'd': {'regla': 'Regla de A: "f36" es A fijo en 36 USD y "p10" es el mayor entre 34 USD y el 10 % del precio de ese momento. Espera de 40 % antes de poner niveles y niveles al azar con el '
                       '80 % en la banda del 10 % bajo el precio y el 20 % parejo (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 24, 'opciones': ['f35', 'f36', 'f37', 'p8', 'p9', 'p10', 'p11', 'p12', 'p14']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = 0.10
PESO = 0.8
ESPERA = 0.40
A_PISO = 34.0


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    valor = float(p.d[1:])
    a = valor if p.d[0] == 'f' else max(A_PISO, valor / 100 * e.precio)
    if not e.actualiza:
        return Ajuste(a=a)
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.niveles and (e.maximo - e.minimo) / e.precio < ESPERA:
        return Ajuste(a=a)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles, a=a)
