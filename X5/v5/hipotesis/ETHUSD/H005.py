HIPOTESIS = {
    'id': 'H005',
    'activo': 'ETHUSD',
    'compara_con': 'H003',
    'cambio': 'Pérdida máxima en 200, 250, 300, 350, 400 y 500 USD (6 corridas); lo demás igual a la mejor de H003: grilla '
              'de 180 niveles regenerada cada 24 horas, A en 6 USD y factor_B en 0,2. La de 200 es la ganadora de H003 '
              'otra vez.',
    'mecanismo': 'En H002 la pérdida máxima fue de 70 a 200 USD y el valor final subió cada vez, de 115 a 1.014 USD con '
                 'factor_B de 0,5. La mejor quedó en 200, que era el borde de lo probado, y la regla pide pasarlo: no se sabe '
                 'qué hay más arriba. Cada cierre por pérdida máxima fija una pérdida (de H000, 19 cierres por -3.815 USD, '
                 'unos 200 USD cada uno). Con 400 USD la OA aguanta una caída del doble antes de cortarse: hay menos cortes, '
                 'pero cada uno cuesta el doble, y si el precio vuelve a subir antes de llegar al corte la OA se salva y '
                 'cierra con trailing stop. Con 70 USD pasaba lo contrario: se cortaba antes, se volvía a comprar más '
                 '(917 compras) y se perdía en cada vuelta. Lo que no se sabe es si en ETHUSD el precio vuelve con la '
                 'frecuencia suficiente para que aguantar más compense, o si en algún punto la cuenta empieza a quemarse '
                 'por la caída acumulada de las OA abiertas.',
    'comprobacion': 'La de 200 tiene que dar lo mismo que la ganadora de H003 (1.089 USD y peor caída de 66,5 %); si no '
                    'calza, la política está mal. Mirar si la peor caída sube junto con la pérdida máxima y si aparece '
                    'alguna cuenta quemada con 400 o 500. Cuenta como mejora una pérdida máxima que suba el puntaje contra '
                    'H003 (-0,760). Si la ganadora cae en 500, que es el borde de este tramo, la siguiente la sigue '
                    'desafiando. No hay azar: cada valor es una corrida y no se sabe cuánto de la diferencia es suerte de '
                    'la grilla.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Pérdida máxima de 200, 250, 300, 350, 400 o 500 USD', 'inicial': 200.0,
                        'rango': (200.0, 500.0), 'opciones': [200.0, 250.0, 300.0, 350.0, 400.0, 500.0]},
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
