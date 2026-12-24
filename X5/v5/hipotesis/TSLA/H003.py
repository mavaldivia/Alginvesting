HIPOTESIS = {
    'id': 'H003',
    'activo': 'TSLA',
    'compara_con': 'H002',
    'cambio': 'A en 12, 15, 18 y 24 USD y factor_B en 0,7, 1 y 1,4, todas las combinaciones (12 corridas); pérdida máxima '
              'en 200 USD y lo demás igual a H002: grilla de 180 niveles regenerada cada 24 horas.',
    'mecanismo': 'En H002 la mejor combinación quedó en el borde: A 12 y factor_B 0,7 son lo más alto que se probó, y el '
                 'puntaje subía parejo con los dos (el mejor por A va de 0,20 con A 3 a 0,62 con A 12; con A 12, de 0,36 con '
                 'factor_B 0,3 a 0,62 con 0,7). Por eso se pasa el borde: A en 15, 18 y 24 (1,25, 1,5 y 2 veces) y factor_B '
                 'en 1 y 1,4 (1,4 y 2 veces). La de 12 con 0,7 queda adentro para comprobar que se repite H002. Con A más '
                 'grande hay menos compras (150 con A 12 contra 392 con A 3) y cada ganancia es más grande, pero el precio '
                 'tiene que llegar más lejos para cerrar en positivo. En los eventos de H002 los cierres por pérdida máxima '
                 'son 12 y suman -2.409 USD, y los 132 trailing stops suman +1.848 USD. De esos 12, 7 son las OA compradas '
                 'el 4 de enero de 2022 entre 389,5 y 390,4 (la grilla partió con apenas un día de velas) y se cortaron en '
                 'noviembre cerca de 190. A y factor_B no tocan eso: el 2022 pierde entre 1.533 y 1.753 USD en las 15 '
                 'combinaciones de H002. Así que esta no debería arreglar el 2022; solo mira si más A y más factor_B siguen '
                 'sumando en el resto de los años. Si el 2022 se mueve con otra forma de repartir los niveles no se sabe: '
                 'queda para la siguiente.',
    'comprobacion': 'La combinación A 12 y factor_B 0,7 tiene que dar lo mismo que la ganadora de H002 (1.896 USD y peor '
                    'caída de 59,0 %). Cuenta como mejora una combinación nueva que supere el puntaje de H002 (0,617): '
                    'más valor final sin más caída. Si el ganador vuelve a quedar en el borde de lo probado (A 24 o '
                    'factor_B 1,4), la siguiente lo pasa otra vez. Cada combinación es una sola corrida y con A grande '
                    'hay menos de 150 compras, así que una diferencia entre vecinas puede ser de una o dos operaciones y '
                    'no se sabe cuánto es suerte de la grilla.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 12, 15, 18 o 24 USD', 'inicial': 12.0, 'rango': (12.0, 24.0),
              'opciones': [12.0, 15.0, 18.0, 24.0]},
        'factor_b': {'regla': 'factor_B de 0,7, 1 o 1,4', 'inicial': 0.7, 'rango': (0.7, 1.4), 'opciones': [0.7, 1.0, 1.4]},
        'perdida_max': {'regla': 'Siempre 200 USD', 'inicial': 200.0, 'rango': (200.0, 200.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Grilla equidistante entre el mínimo y el máximo vistos', 'azar': False, 'semilla': None},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles)
