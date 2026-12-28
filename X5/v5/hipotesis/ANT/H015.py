HIPOTESIS = {
    'id': 'H015',
    'activo': 'ANT',
    'compara_con': 'H014',
    'cambio': 'La pérdida máxima, que en ANT solo actúa como tope de OA, deja de ser fija y depende de dónde está el precio dentro del rango '
              'visto: con el precio arriba (o abajo) de un umbral, la pérdida máxima baja a la mitad o a un cuarto y el tope de OA sube. '
              'Se cruzan: el sentido (más tope con el precio arriba o con el precio abajo), el umbral (30, 50, 70 o 90 % del rango), '
              'cuánto baja la pérdida máxima (a la mitad o a un cuarto), la pérdida máxima base en 1.200, 1.800 y 2.400 USD, A en 1,5, '
              '3 y 4,5 USD, regenerados cada 7 o 10 días y 90 o 250 niveles, todas las combinaciones (576 combinaciones). Nivel '
              'de riesgo en 14. factor_B en 1 y grilla pareja.',
    'mecanismo': 'En ANT las seis familias de parámetros fijos dan la misma mejor (0,909, 3.224 USD, caída de 0,8 %) y subir el tope de OA '
                 'de forma pareja baja el puntaje: con nivel 0 y pérdida máxima de 250 a 900 USD el promedio sube de 0,756 a 0,862 '
                 'a medida que el tope baja de 6 a 1 OA (L013). Lo que no se probó es subir el tope solo en una parte del recorrido. '
                 'El precio de ANT va de 98 a 83 USD (17 al 25 de noviembre) y después sube hasta 146 USD (18 de diciembre): '
                 'en las bajas la corrida solo tiene 1 OA abierta y pierde 17 USD flotantes, y en la subida cierra OA con trailing '
                 'stop. Hay dos ideas contrarias y no se sabe cuál gana. Con el precio arriba en el rango, comprar más en cada '
                 'baja chica es seguir la tendencia; con el precio abajo en el rango, comprar más es apostar a que rebota. Ejemplo '
                 'con el mínimo visto en 83 USD y el máximo en 117 USD: un precio de 111 está en (111 - 83) / (117 - 83) = 82 % del '
                 'rango. Con pérdida máxima base de 1.800 USD y un cuarto, el tope con la cuenta en 3.224 USD pasa de floor(0,99 x '
                 '3.224 / 1.800) = 1 OA a floor(0,99 x 3.224 / 450) = 7 OA solo cuando se cumple la condición. Son 32 días con un '
                 'solo camino de precios y una subida del 75 %: cualquier regla de este tipo puede ser ajuste a esa subida y no se '
                 'sabe cuánto.',
    'comprobacion': 'Cuenta como mejora una combinación con puntaje sobre 0,909 (la meseta: 3.224 USD, peor caída de 0,8 %) y 12 compras al '
                    'año o más. Mirar el promedio por sentido (arriba o abajo) y por umbral: si los dos sentidos dan lo mismo, la '
                    'regla no sirve. Mirar valor final, peor caída y máximo de OA. Con el tope subiendo solo una parte del tiempo se '
                    'espera un puntaje entre el de la meseta (0,909) y el del tope alto parejo (0,756); si la mejor queda en un borde '
                    '(umbral de 30 o de 90, un cuarto, pérdida máxima base de 1.200 o de 2.400, A de 1,5 o de 4,5, 90 niveles) la '
                    'siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': '90 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [90, 250]},
        'a': {'regla': 'A de 1,5, 3 o 4,5 USD (1,5 es el piso)', 'inicial': 3.0, 'rango': (1.5, 4.5), 'opciones': [1.5, 3.0, 4.5]},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 1.200, 1.800 o 2.400 USD; con la condición de posición cumplida baja a la mitad o a '
                                 'un cuarto (de 300 a 2.400 USD)', 'inicial': 1800.0, 'rango': (300.0, 2400.0),
                        'opciones': [1200.0, 1800.0, 2400.0]},
        'delta_h': {'regla': 'Cada 7 o 10 días', 'inicial': 168.0, 'rango': (168.0, 240.0), 'opciones': [168.0, 240.0]},
        'd': {'regla': 'Sentido, umbral y cuánto baja la pérdida máxima: "arriba70_4" es un cuarto de la pérdida máxima cuando el precio '
                       'está en el 70 % de arriba del rango visto; "abajo30_2" es la mitad cuando está en el 30 % de abajo',
              'azar': False, 'semilla': None,
              'opciones': [f'{s}{u}_{r}' for s in ('arriba', 'abajo') for u in (30, 50, 70, 90) for r in (2, 4)]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    cabeza, ratio = p.d.split('_')
    sentido = 'arriba' if cabeza.startswith('arriba') else 'abajo'
    umbral = int(cabeza[len(sentido):]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    if pos is not None:
        # 'arriba70': el precio está en el 70 % de arriba del rango, o sea posición desde 0,30; 'abajo30': en el 30 % de abajo
        # del rango, o sea posición hasta 0,30. El umbral es el tamaño de la zona, igual en los dos sentidos.
        en_zona = pos >= 1.0 - umbral if sentido == 'arriba' else pos <= umbral
        if en_zona:
            pm = p.perdida_max / int(ratio)
    if e.actualiza:
        return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles, perdida_max=pm)
    return Ajuste(perdida_max=pm)
