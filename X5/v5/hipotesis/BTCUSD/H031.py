HIPOTESIS = {
    'id': 'H031',
    'activo': 'BTCUSD',
    'compara_con': 'H027',
    'cambio': 'La pérdida máxima deja de ser fija en 350 USD y pasa a ser un porcentaje del precio: 15, 25, 35 o 50 % del '
              'precio de la hora anterior (por 0,01 BTC de cada posición), que se vuelve a calcular cada hora. Lo demás '
              'igual a la ganadora de H027 (35 niveles, 95 % entre la mitad del precio y el precio con peso t + 0,1 y el '
              'resto pareja, A 3, factor_B 0,15, nivel de riesgo 10, Δ de 5 días), con los mismos 30 desfases.',
    'mecanismo': 'Cada posición es de 0,01 BTC, así que 350 USD de pérdida máxima corta cuando el precio cae 35.000 USD '
                 'bajo la compra. Con el precio entre 16.000 y 48.000, como en 2022, ese corte no se alcanza nunca: en la '
                 'corrida guardada de H030 hubo 8 cortes por pérdida máxima en cinco años, todos desde 2025, y en 2022 y '
                 '2023 solo 104 y 14 cierres (contra unas 930 por año en 2024 y 2025). Las 7 OA que caben en el cupo '
                 'quedaron compradas arriba, el precio siguió bajando y no hubo dónde comprar más: de ahí salen la peor '
                 'caída (60 %) y los dos años sin actividad. Con un corte relativo, digamos 25 %: una compra a 40.000 se '
                 'corta cuando el precio llega a unos 32.000 (la pérdida máxima cae con el precio, así que pasa de 100 '
                 'USD a 80), se pierden 80 USD en vez de seguir con 7 posiciones congeladas, y el cupo queda libre para '
                 'volver a ciclar con ganancias de 3 a 4 USD por cierre. Pero el cupo sale de dividir el tope por la '
                 'pérdida máxima: con el precio en 40.000 y 25 %, la pérdida es 100 USD y caben 25 OA en vez de 7; a '
                 '100.000 caben 10. Hay más OA a la vez cuando el precio está bajo, así que el tope por posición mueve '
                 'también el riesgo. No se sabe de qué lado pesa más. Un corte muy apretado (15 %) puede cortar '
                 'posiciones que se recuperaban, y uno muy suelto (50 %) se parece a no cortar.',
    'comprobacion': 'Contra la combinación de 35 niveles de H027 (pérdida máxima fija en 350: 0,773 de puntaje por '
                    'semilla, 8.011 USD, 2.790 compras, 16,8 OA a la vez, 64,3 % de peor caída, 2022 -1.752 y 2023 +1.834), '
                    'diferencia pareada por semilla de cada porcentaje: mejora si pasa de 2 errores estándar. Además, '
                    'cierres por año (2022 y 2023 tendrían que tener muchos más que 104 y 14), cuántos cortes por pérdida '
                    'máxima hubo, OA a la vez, peor caída y cuentas quemadas (con cupo mayor puede quemarse una). 4 opciones '
                    'por 30 semillas, 120 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 35 niveles', 'inicial': 35, 'rango': (35, 35)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,15', 'inicial': 0.15, 'rango': (0.15, 0.15)},
        'perdida_max': {'regla': 'Un porcentaje del precio (15, 25, 35 o 50 %) por 0,01 BTC, redondeado a 5 USD y recalculado '
                                 'cada hora', 'inicial': 350.0, 'rango': (5.0, 3000.0)},
        'delta_h': {'regla': 'Cada 5 días; la primera vez se espera entre 1 hora y 5 días según el desfase',
                    'inicial': 120.0, 'rango': (1.0, 120.0)},
        'd': {'regla': '95 % de los niveles entre la mitad del precio y el precio, con más peso cerca del precio '
                       '(t + 0,1); el resto pareja entre el mínimo y el máximo vistos. La opción es el porcentaje del '
                       'precio que vale la pérdida máxima (15, 25, 35 o 50 %). No hay azar en los niveles: la semilla de '
                       'cada corrida (0 a 29) solo fija el desfase de la primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 30,
              'opciones': ['rel15', 'rel25', 'rel35', 'rel50']},
    },
}

import numpy as np

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']

PARTE = 0.95   # parte de los niveles que va en el tramo
PISO = 0.5     # el tramo empieza en la mitad del precio


def _tramo(precio):
    # t va de 0 (la mitad del precio) a 1 (el precio); el 0,1 deja algo de peso en el extremo menos denso.
    desde = PISO * precio

    def forma(p):
        t = np.clip((p - desde) / (precio - desde), 0.0, 1.0)
        return np.where((p >= desde) & (p <= precio), t + 0.1, 0.0)
    return forma


# Porcentaje del precio que vale la pérdida máxima; una posición es de 0,01 BTC, así que una pérdida de X USD corta cuando
# el precio cae X / 0,01 USD bajo la compra.
PORCENTAJES = {'rel15': 0.15, 'rel25': 0.25, 'rel35': 0.35, 'rel50': 0.50}
LOTE = 0.01
PASO = 5.0   # USD: se redondea para no cambiar la pérdida máxima (y volver a decidir) en cada hora


def politica(e, p):
    # La primera hora no tiene historia (precio, mínimo y máximo en None): se queda con la pérdida máxima inicial.
    if e.precio is None:
        return None
    perdida = max(PASO, round(PORCENTAJES[p.d] * e.precio * LOTE / PASO) * PASO)
    if not e.actualiza or e.minimo is None:
        return Ajuste(perdida_max=perdida)
    forma = niv.mezcla((PARTE, _tramo(e.precio)), (1.0 - PARTE, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Desfase de k/30 de Δ, como en H015 a H030; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, perdida_max=perdida, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles, perdida_max=perdida)
    return Ajuste(niveles=niveles, perdida_max=perdida, delta_h=p.delta_h)
