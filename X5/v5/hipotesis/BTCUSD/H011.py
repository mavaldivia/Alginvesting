HIPOTESIS = {
    'id': 'H011',
    'activo': 'BTCUSD',
    'compara_con': 'H010',
    'cambio': 'Δ de 24 horas, 3, 7, 14 y 30 días con la ganadora de H009 y H010 (40 niveles, 80 % entre la mitad del '
              'precio y el precio y el resto pareja, A 4,5, factor_B 0,2, pérdida máxima 400), con los mismos 10 '
              'desfases.',
    'mecanismo': 'En H003 y H007 la grilla pareja ganó con Δ de 7 y 14 días, y 24 horas y 3 días perdieron. Pero el '
                 'reparto de H009 depende del precio de hoy: cada regeneración mueve los niveles hacia donde está el '
                 'precio. Digamos que el precio baja de 60.000 a 45.000 en una semana: con Δ de 24 horas los 32 niveles '
                 'bajo el precio lo siguen a diario; con 14 días siguen en la zona de hace dos semanas, y las OE que '
                 'estaban arriba del nuevo precio se convierten en OA al tocarlas. No se sabe si seguir al precio más '
                 'seguido ayuda o solo recompra más caro; puede que con este reparto la mejor Δ sea otra que con la '
                 'grilla.',
    'comprobacion': 'Δ de 14 días tiene que dar lo mismo que H009 y H010 (promedio de 10 desfases: puntaje 0,129, '
                    '6.015 USD, peor caída 56,1 %, 1.573 compras). Si no calza, la política está mal. Para cada Δ, '
                    'promedio y desvío contra 14 días: mejora si la diferencia pasa de 2 errores estándar. 5 Δ por 10 '
                    'semillas, 50 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Siempre 4,5 USD', 'inicial': 4.5, 'rango': (4.5, 4.5)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 24 horas, 3, 7, 14 o 30 días; la primera vez se espera entre 1 hora y Δ según el '
                             'desfase',
                    'inicial': 336.0, 'rango': (1.0, 720.0), 'opciones': [24.0, 72.0, 168.0, 336.0, 720.0]},
        'd': {'regla': '80 % de los niveles entre la mitad del precio y el precio y el resto pareja entre el mínimo y '
                       'el máximo vistos. No hay azar en los niveles: la semilla de cada corrida (0 a 9) solo fija el '
                       'desfase de la primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 10},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # 80 % de los niveles entre la mitad del precio y el precio, el resto pareja (la ganadora de H009 y H010).
    forma = niv.mezcla((0.8, niv.tramo(0.5 * e.precio, e.precio)), (0.2, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Con cada Δ el desfase es k/10 de Δ, como en H007; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
