HIPOTESIS = {
    'id': 'H003',
    'activo': 'GOOGL',
    'compara_con': 'H002',
    'cambio': 'Cuántos niveles: 180, 100, 60 o 30 fijos, o los que dejen cada nivel a 0,5, 1, 1,5 o 2 veces A del siguiente '
              '(N = rango visto / (k × A); 8 corridas). Lo demás igual a la ganadora de H002: A en 3 USD, factor_B en 0,5, '
              'pérdida máxima en 130 USD, regenerada cada 24 horas. Los 180 fijos son la ganadora de H002 otra vez.',
    'mecanismo': 'Con 180 niveles entre el mínimo y el máximo vistos, los niveles quedan a 0,14 USD uno del otro en enero '
                 'de 2022, a 0,37 al cerrar ese año y a 1,8 en 2026, siempre bajo A (3 USD). Un nivel y el siguiente son '
                 'casi la misma compra: cuando el precio baja, caen todos juntos y la cuenta llega a 23 OA a la vez en '
                 '2022 y a 58 en 2026, con 887 trailing stops chicos de 4,6 USD y 7 cierres por pérdida máxima que suman '
                 '-911 USD en 2026. Si el espaciado fuera 3 USD, con el rango de 66 USD de 2022 habría unos 22 niveles y '
                 'con el de 322 USD de 2026 unos 107: N depende del rango que ya se vio. Esa es la regla dinámica (esp_k: '
                 'N = rango / (k × A), entre 2 y 180); las fijas (180, 100, 60, 30) son el punto de comparación. Con '
                 'menos niveles se compra menos y a mayor distancia, pero no se sabe si eso evita las OA que caen juntas '
                 'o si se pierden las entradas que daban la ganancia de 2024 y 2025.',
    'comprobacion': 'Los 180 fijos tienen que dar lo mismo que la ganadora de H002 (5.078 USD, peor caída de 43,9 %, '
                    'puntaje 0,246, 1.142 compras); si no calza, la política está mal. Para cada otra opción: compras, '
                    'máximo de OA a la vez y cierres por pérdida máxima. Cuenta como mejora superar el puntaje de H002. '
                    'No hay azar: cada opción es una corrida y no se sabe cuánto es suerte de la grilla.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Fijos en 180, 100, 60 o 30; o dependiendo del rango visto (rango / (k × A), entre 2 y 180)',
              'inicial': 180, 'rango': (2, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 130 USD', 'inicial': 130.0, 'rango': (130.0, 130.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Cantidad de niveles: fija (fijo_180, fijo_100, fijo_60, fijo_30) o según el rango visto con el '
                       'espaciado en k veces A (esp_0,5, esp_1, esp_1,5, esp_2); grilla equidistante entre el mínimo y '
                       'el máximo vistos',
              'azar': False, 'semilla': None,
              'opciones': ['fijo_180', 'fijo_100', 'fijo_60', 'fijo_30', 'esp_0.5', 'esp_1', 'esp_1.5', 'esp_2']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def _cantidad(e, p):
    if p.d.startswith('fijo_'):
        return int(p.d[5:])
    k = float(p.d[4:])
    n = round((e.maximo - e.minimo) / (k * p.a)) + 1
    # Las OA cuentan dentro de N: se deja lugar para ellas y para al menos dos niveles libres.
    return int(min(180, max(2, n, len(e.niveles_oa) + 2)))


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(_cantidad(e, p), e.minimo, e.maximo, oa=e.niveles_oa).niveles)
