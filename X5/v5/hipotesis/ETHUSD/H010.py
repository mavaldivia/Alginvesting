HIPOTESIS = {
    'id': 'H010',
    'activo': 'ETHUSD',
    'compara_con': 'H009',
    'cambio': 'A en 1,5, 3, 6, 12, 24 y 48 USD (6 corridas); lo demás igual a la mejor de H009: 180 niveles solo en la '
              'mitad de abajo del rango visto, regenerados cada 3 días, factor_B en 0,2 y pérdida máxima en 1.000 USD. La de '
              'A en 6 USD es la ganadora de H009 otra vez.',
    'mecanismo': 'En H009 las 64 compras cerradas dieron entre 4,8 y 9,4 USD cada una (unos 378 USD en total), porque con A de '
                 '6 USD y B de 1,2 USD el trailing stop cierra casi apenas la OA sube 6. Cada compra repite los mismos '
                 'pocos niveles (2.484,83, 2.494,24 y 2.919,60 USD) y se cierra en horas o en pocos días. Lo que resta es '
                 'una OA abierta que no cierra: la de enero de 2022 (790 días) y la última, comprada en enero de 2026 y '
                 'aún abierta. En H007, con la grilla completa y casi sin compras, A no movió nada; aquí hay 64 cierres '
                 'por trailing stop, así que A sí puede pesar. Con A de 24 USD cada cierre dejaría unos 20 USD, pero la OA '
                 'tiene que subir 24 antes de proteger algo y se queda abierta más tiempo, y con 1 OA a la vez eso deja '
                 'el cupo tomado por más días. Con A de 1,5 USD (B de 0,3) se gana poco por compra y puede ser que el '
                 'spread de 0,7 USD se coma casi todo. No se sabe cuál de los dos lados pesa más.',
    'comprobacion': 'La de A en 6 USD tiene que dar lo mismo que la ganadora de H009 (3.253 USD, caída de 9,5 %, 65 '
                    'compras); si no calza, la política está mal. Mirar cuántas compras y cuánto da cada cierre con cada A, '
                    'y si el cupo de 1 OA queda tomado más días con A grande. Cuenta como mejora un A que suba el puntaje '
                    'contra 0,563 y, para superar la mejor de H006 (0,650, que no opera), la cuenta tiene que ganar más '
                    'plata sin más caída. No hay azar: cada valor es una corrida. Si la ganadora cae en 1,5 o 48, los '
                    'bordes, sigue otra hipótesis.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 1,5, 3, 6, 12, 24 o 48 USD', 'inicial': 6.0, 'rango': (1.5, 48.0),
              'opciones': [1.5, 3.0, 6.0, 12.0, 24.0, 48.0]},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 1.000 USD', 'inicial': 1000.0, 'rango': (1000.0, 1000.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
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
