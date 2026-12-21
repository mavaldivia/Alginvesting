HIPOTESIS = {
    'id': 'H010',
    'activo': 'BTCUSD',
    'compara_con': 'H009',
    'cambio': 'Cuánto se junta bajo el precio, con 40 niveles: la ganadora de H009 (80 % de los niveles entre la mitad del '
              'precio y el precio) contra el mismo 80 % entre el 70 % y el precio, entre el 30 % y el precio, y contra '
              '60 % y 90 % de los niveles entre la mitad del precio y el precio. El resto va pareja. Lo demás igual a '
              'H009 (A 4,5, factor_B 0,2, pérdida máxima 400, Δ de 14 días), con los mismos 10 desfases.',
    'mecanismo': 'En H009 la forma bajo_el_precio le ganó a la grilla pareja con 40 niveles (0,129 contra 0,051) y '
                 'perdió con 180 niveles en H005. Una lectura posible: las OE son buy limits y solo trabajan los '
                 'niveles bajo el precio; con una grilla pareja de 40 niveles, si el precio está a mitad del rango, la '
                 'mitad espera sobre él en O0. Digamos precio 60.000, mínimo 20.000 y máximo 100.000: la grilla deja un '
                 'nivel cada 2.000 USD y 20 bajo el precio; la forma de H009 pone 32 niveles entre 30.000 y 60.000 '
                 '(uno cada 940 USD) más los de la parte pareja. No se sabe si lo que ayuda es juntar más niveles bajo '
                 'el precio, juntarlos cerca de él o el ancho del tramo, así que se cambian esos tres por separado.',
    'comprobacion': 'La opción tramo_80_mitad tiene que dar lo mismo que H009 con bajo_el_precio (promedio de 10 '
                    'desfases: puntaje 0,129, 6.015 USD, peor caída 56,1 %, 1.573 compras). Si no calza, la política '
                    'está mal. Para cada otra opción, promedio y desvío contra tramo_80_mitad: mejora si la diferencia '
                    'pasa de 2 errores estándar. Además, cuántas compras y cuántas OA a la vez. 5 opciones por 10 '
                    'semillas, 50 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Siempre 4,5 USD', 'inicial': 4.5, 'rango': (4.5, 4.5)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 14 días; la primera vez se espera entre 1 hora y 14 días según el desfase',
                    'inicial': 336.0, 'rango': (1.0, 336.0)},
        'd': {'regla': 'Reparto de los niveles: una parte (60, 80 o 90 %) entre una fracción del precio (30, 50 o 70 %) '
                       'y el precio, y el resto pareja entre el mínimo y el máximo vistos. tramo_80_mitad es la '
                       'ganadora de H009. No hay azar en los niveles: la semilla de cada corrida (0 a 9) solo fija el '
                       'desfase de la primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 10,
              'opciones': ['tramo_80_mitad', 'tramo_80_cerca', 'tramo_80_ancho', 'tramo_60_mitad', 'tramo_90_mitad']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']

# (peso del tramo, hasta qué fracción del precio baja el tramo); el resto de los niveles va pareja entre el mínimo y el
# máximo, para que la forma nunca se quede sin peso si el precio cierra justo en el mínimo visto.
TRAMOS = {
    'tramo_80_mitad': (0.8, 0.5),
    'tramo_80_cerca': (0.8, 0.7),
    'tramo_80_ancho': (0.8, 0.3),
    'tramo_60_mitad': (0.6, 0.5),
    'tramo_90_mitad': (0.9, 0.5),
}


def _forma(nombre, precio):
    peso, piso = TRAMOS[nombre]
    return niv.mezcla((peso, niv.tramo(piso * precio, precio)), (1.0 - peso, niv.uniforme))


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=_forma(p.d, e.precio), oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Los mismos desfases de H009 (Δ de 14 días); la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
