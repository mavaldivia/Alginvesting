HIPOTESIS = {
    'id': 'H010',
    'activo': 'ANT',
    'compara_con': 'H007',
    'cambio': 'Nivel de riesgo en 25 en vez de 10, o sea un tope de OA de 1,375 en vez de 0,85 veces la cuenta (1 corrida). Lo demás '
              'igual a la ganadora de H007: grilla pareja de 180 niveles, A en 1,5 USD, factor_B en 0,75, pérdida máxima en 550 '
              'USD, regenerados cada 7 días.',
    'mecanismo': 'En ANT la forma de los niveles (H008) y la cantidad (H009) no movieron nada, y en las dos la ganadora llegó a 4 OA '
                 'a la vez, el tope con pérdida máxima de 550 USD (L008, L009). La pérdida máxima ya se probó de 30 a 1.200 USD '
                 '(H002, H003) y el nivel de riesgo nunca se movió. Ejemplo: con nivel 10 el tope es floor(0,85 x 3.000 / 550) '
                 '= 4 OA; con nivel 25 es floor(1,375 x 3.000 / 550) = 7 OA, casi el doble de posiciones abiertas a la vez con '
                 'el mismo corte por posición. Si el tope es lo que limita, el valor final tiene que subir y la caída también; '
                 'si no cambia nada, el tope no era la restricción y la lección de H008 y H009 estaba mal. En BTCUSD la quema '
                 'empezó sobre tope 1,0 (L003), pero ANT tiene 32 días y la peor caída fue 2,9 %, lejos de eso. El techo de 14 '
                 'es para la plata real, no para la búsqueda. No se sabe cuánto es suerte: una sola corrida y un solo camino de '
                 'precios.',
    'comprobacion': 'Con nivel 10 esta política tiene que dar lo mismo que la ganadora de H007 (3.227 USD, peor caída de 2,9 % y '
                    'puntaje 0,818); se compara el resultado de nivel 25 contra eso. Cuenta como mejora un puntaje mayor que '
                    '0,818 que siga operando. Mirar máximo de OA (si llega a 7, el tope era la restricción), compras, valor '
                    'final y peor caída. Si el máximo de OA queda en 4, el tope no se tocó y la lección estaba mal.',
    'nivel_riesgo': 25,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 1,5 USD', 'inicial': 1.5, 'rango': (1.5, 1.5)},
        'factor_b': {'regla': 'Siempre 0,75', 'inicial': 0.75, 'rango': (0.75, 0.75)},
        'perdida_max': {'regla': 'Siempre 550 USD', 'inicial': 550.0, 'rango': (550.0, 550.0)},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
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
