HIPOTESIS = {
    'id': 'H009',
    'activo': 'ETHUSD',
    'compara_con': 'H008',
    'cambio': 'Niveles regenerados cada 12 horas, 24 horas, 3, 7, 14 y 30 días (6 corridas); lo demás igual a la mejor de '
              'H008: 180 niveles solo en la mitad de abajo del rango visto, A en 6 USD, factor_B en 0,2 y pérdida máxima en '
              '1.000 USD. La de 24 horas es la ganadora de H008 otra vez.',
    'mecanismo': 'En H008 repartir los niveles solo en la mitad de abajo del rango visto dio el primer resultado con ganancia '
                 'entre las que operan (3.244 USD, caída de 9,7 %, 64 compras). Cada 24 horas se rehace el reparto con el '
                 'mínimo y el máximo vistos hasta ese momento, así que la mitad de abajo se mueve cuando aparece un nuevo '
                 'máximo o mínimo, y las OE que esperaban cambian de lugar. Si se regenera menos seguido, las OE esperan '
                 'más tiempo en su nivel y pueden llenarse con una caída que con el reparto nuevo ya no habría llegado, o '
                 'la mitad de abajo queda atrasada respecto del máximo nuevo. En BTCUSD un Δ de 7 días pareció mejor '
                 'que 24 horas, pero no se sabe si en ETHUSD pasa lo mismo, y con 1 OA a la vez cada reparto cambia '
                 'dónde queda tomado el cupo. Con 12 horas es lo contrario: más seguido, más cambios de nivel y más '
                 'compras que se pierden por mover la OE justo antes de que el precio llegue.',
    'comprobacion': 'La de 24 horas tiene que dar lo mismo que la mejor de H008 (3.244 USD, caída de 9,7 %, 64 compras); si '
                    'no calza, la política está mal. Mirar cuántas actualizaciones hay con cada Δ y si las compras suben '
                    'o bajan. Cuenta como mejora un Δ que suba el puntaje contra 0,558 (la mejor que opera) y, para superar '
                    'la mejor de H006 (0,650, que no opera), la cuenta tiene que ganar más plata sin más caída. No hay azar: '
                    'cada valor es una corrida y no se sabe cuánto de la diferencia es suerte de la grilla. Si la ganadora '
                    'cae en 12 horas o 30 días, los bordes, sigue otra hipótesis.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 1.000 USD', 'inicial': 1000.0, 'rango': (1000.0, 1000.0)},
        'delta_h': {'regla': 'Cada 12 horas, 24 horas, 3, 7, 14 o 30 días', 'inicial': 24.0, 'rango': (12.0, 720.0),
                    'opciones': [12.0, 24.0, 72.0, 168.0, 336.0, 720.0]},
        'd': {'regla': 'Niveles parejos entre el mínimo visto y ese mínimo más la mitad del rango visto', 'azar': False,
              'semilla': None},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    hasta = e.minimo + 0.5 * (e.maximo - e.minimo)
    forma = niv.tramo(e.minimo, hasta)
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles)
