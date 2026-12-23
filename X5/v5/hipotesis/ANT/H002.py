HIPOTESIS = {
    'id': 'H002',
    'activo': 'ANT',
    'compara_con': 'H001',
    'cambio': 'Pérdida máxima en 30, 60, 100, 150, 200, 300 y 400 USD (7 corridas); lo demás igual a H001: A en 1,5, '
              'factor_B en 0,5, grilla de 180 niveles regenerada cada 24 horas. La de 200 es H001 otra vez.',
    'mecanismo': 'La pérdida máxima nunca se movió en ANT. En H001 los 415 cierres fueron por trailing stop: con 200 USD '
                 'haría falta que el precio cayera 200 USD bajo la compra, y ANT compró entre 96,70 y 141,06 con un mínimo '
                 'de 77. Sola, como stop, solo podría actuar con valores bajo unos 60 USD (por eso entran 30 y 60). '
                 'Pero también fija el cupo de OA: cupo = 0,85 · valor de la cuenta / pérdida máxima por lote. Con '
                 '3.000 USD son unas 12 OA con 200, 25 con 100, 51 con 50 y 6 con 400. En H001 el cupo estuvo cerca de '
                 'tocarse: 13 a 17 OA abiertas en 172 de 403 horas, y la peor caída (11,7 %, el 2026-11-25) tenía 13 OA '
                 'abiertas con -378 USD flotantes. Un cupo más grande deja comprar más en la baja y gana más cuando '
                 'rebota, pero la cuenta carga más flotante. Un cupo más chico protege y deja de comprar justo cuando '
                 'el precio está barato. No se sabe cuál pesa más aquí. Tampoco se sabe cuánto de lo que salga es suerte: '
                 'son 32 días y un solo camino de precios, con una suba de 58 %, y con niveles regulares no hay cómo '
                 'medirlo.',
    'comprobacion': 'La de 200 USD tiene que dar lo mismo que H001 (3.696 USD y peor caída de 11,7 %). Para cada valor: '
                    'valor final, peor caída, máximo de OA a la vez, cuántos cierres fueron por pérdida máxima y cuánto '
                    'flotante tenía el 2026-11-25. Cuenta como mejora un valor con más puntaje que H001 (0,626). Si la '
                    'ganadora le saca menos de 50 USD de valor final y menos de un punto de caída a H001, no se separa '
                    'de la suerte: la siguiente hipótesis repite la mejor con niveles al azar y 10 semillas o más. Si '
                    'la ganadora es 30 o 400 (el borde de lo probado), la siguiente lo desafía. Sin azar, cada valor es '
                    'una sola corrida.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 1,5 USD', 'inicial': 1.5, 'rango': (1.5, 1.5)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 30, 60, 100, 150, 200, 300 o 400 USD', 'inicial': 200.0,
                        'rango': (30.0, 400.0), 'opciones': [30.0, 60.0, 100.0, 150.0, 200.0, 300.0, 400.0]},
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
