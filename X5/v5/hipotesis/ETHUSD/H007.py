HIPOTESIS = {
    'id': 'H007',
    'activo': 'ETHUSD',
    'compara_con': 'H006',
    'cambio': 'A en 1,5, 3, 6, 9, 12 y 18 USD (6 corridas); pérdida máxima en 1.000 USD, que deja 1 OA a la vez, y lo '
              'demás igual: grilla de 180 niveles regenerada cada 24 horas y factor_B en 0,2. La de A en 6 USD es la '
              'combinación de pérdida máxima 1.000 de H006 otra vez.',
    'mecanismo': 'En H006 la mejor (pérdida máxima de 2.000 USD) no compra nada: con la cuenta de 3.000 USD el tope deja 0 '
                 'OA, así que no sirve de base. Parto de 1.000 USD, la más baja de las que dejan 1 OA a la vez y operan '
                 '(22 compras, 2.811 USD, caída de 10,7 %, puntaje 0,448; con 1.500 USD da lo mismo, el corte nunca se '
                 'alcanza). Con una sola OA, mientras está abierta no entra otra: si queda en pérdida, el cupo queda '
                 'tomado por meses. A es lo que debe subir la OA para que arranque el trailing stop, así que decide '
                 'cuánto tarda en cerrarse con ganancia y soltar el cupo. Con A de 1,5 USD (B de 0,3) cierra con un '
                 'rebote de menos de 2 USD, y con 18 USD pide 18 USD de rebote antes de proteger algo. En H001 A casi no '
                 'movió el puntaje, pero con 7 OA a la vez y cortes cada 200 USD; con 1 OA y sin cortes puede pesar más. No '
                 'se sabe si A chica gana poco muchas veces o si el stop tan pegado (0,3 USD, por debajo del spread de '
                 '0,7 USD) saca la OA en el ruido.',
    'comprobacion': 'La de A en 6 USD tiene que dar lo mismo que la combinación de 1.000 USD de H006 (2.811 USD, peor caída '
                    'de 10,7 %, 22 compras); si no calza, la política está mal. Mirar cuántas compras hay con cada A. '
                    'Cuenta como mejora un A que suba el puntaje contra 0,448; para superar la mejor de H006 (0,650, que '
                    'no opera) la cuenta tiene que ganar plata. Si la ganadora cae en 1,5 o 18, los bordes de este '
                    'tramo, sigue otra hipótesis. No hay azar: cada valor es una corrida.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'A de 1,5, 3, 6, 9, 12 o 18 USD', 'inicial': 6.0, 'rango': (1.5, 18.0),
              'opciones': [1.5, 3.0, 6.0, 9.0, 12.0, 18.0]},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 1.000 USD', 'inicial': 1000.0, 'rango': (1000.0, 1000.0)},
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
