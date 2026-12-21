HIPOTESIS = {
    'id': 'H014',
    'activo': 'BTCUSD',
    'compara_con': 'H013',
    'cambio': 'Δ de 3, 5, 7, 10 y 14 días con la ganadora de H013 (40 niveles, 80 % entre la mitad del precio y el precio, '
              'A 3, factor_B 0,2, pérdida máxima 400), con los mismos 10 desfases.',
    'mecanismo': 'En H011 Δ de 7 días le ganó a 3 y 14 días (0,190 contra 0,131 y 0,129), pero con A 4,5. En H013 A 3 '
                 'compra 46 % más veces que A 4,5 (2.183 contra 1.495): hay más OA abiertas y cerradas, y las que '
                 'cierran liberan cupo más rápido. Puede que con más rotación convenga regenerar los niveles distinto. '
                 'Digamos un precio que baja de 60.000 a 52.000 en cinco días: con Δ de 3 días los niveles lo siguen '
                 'antes y las OE nuevas quedan más cerca; con 14 días siguen en la zona vieja. No se sabe si pasa algo '
                 'así. En H011 faltaban Δ entre 3 y 14 días, y la mejor puede estar en medio. Δ de 24 horas y de 30 '
                 'días ya perdieron con este reparto y no se repiten.',
    'comprobacion': 'Δ de 7 días tiene que dar lo mismo que la ganadora de H013 (promedio de 10 desfases: puntaje 0,252, '
                    '6.685 USD, peor caída 56,3 %, 2.195 compras). Si no calza, la política está mal. Para cada otro Δ, '
                    'promedio y desvío contra 7 días: mejora si la diferencia pasa de 2 errores estándar. 5 Δ por 10 '
                    'semillas, 50 corridas.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 3, 5, 7, 10 o 14 días; la primera vez se espera entre 1 hora y Δ según el desfase',
                    'inicial': 168.0, 'rango': (1.0, 336.0), 'opciones': [72.0, 120.0, 168.0, 240.0, 336.0]},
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
    # 80 % de los niveles entre la mitad del precio y el precio, el resto pareja (la ganadora de H009 a H013).
    forma = niv.mezcla((0.8, niv.tramo(0.5 * e.precio, e.precio)), (0.2, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles
    # Sin niveles puestos todavía es la primera regeneración: la siguiente cae `fase` horas después y desde ahí vuelve
    # el Δ completo. Con cada Δ el desfase es k/10 de Δ, como en H011; la semilla 0 no desfasa nada.
    if len(e.niveles) == 0:
        fase = (p.semilla * p.delta_h) // SEMILLAS
        return Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
    return Ajuste(niveles=niveles, delta_h=p.delta_h)
