HIPOTESIS = {
    'id': 'H013',
    'activo': 'MSFT',
    'compara_con': 'H011',
    'cambio': 'Dónde van los pocos niveles: repartidos parejos entre el mínimo y el máximo vistos, o con el 80 % en la banda del 5, 10, 15 '
              'o 25 % bajo el precio (5 formas), con 6, 8, 12 o 20 niveles y A en 6, 9 o 12 USD, todas las combinaciones (60 '
              'combinaciones). Los niveles se sortean al azar y cada combinación corre 10 semillas (600 corridas). Lo demás '
              'igual a H012: factor_B en 0,2, pérdida máxima en 270 USD, regenerados cada 30 días.',
    'mecanismo': 'En H012, con los niveles al azar y 20 semillas, MSFT dio 0,809 de promedio contra 0,879 de la grilla pareja de H011: unas '
                 '0,07 de ese puntaje eran de cómo cayó esa grilla de 6 niveles (el desvío entre semillas fue 0,07). N, A y Δ '
                 'movieron menos de 0,03. La forma de los niveles se probó con 60 niveles y la grilla pareja ganó (L006: 0,736 '
                 'contra 0,638 el 80 % entre la mitad del precio y el precio y 0,533 la banda del 15 %), pero nunca con 6 a 20 '
                 'niveles, que es donde MSFT opera hoy. Ejemplo con el precio en 400 USD y el rango visto entre 80 y 420: la grilla '
                 'pareja de 6 niveles deja uno cada 68 USD; con la banda del 5 % los 5 de ellos quedan entre 380 y 400, a unos 4 '
                 'USD uno del otro, y compran con una baja chica; con la del 25 %, entre 300 y 400. Con A de 9 y 12 USD cada compra necesita más '
                 'alza antes de proteger. En L004 la caída de MSFT venía de OA compradas cerca del máximo que quedaban abiertas, '
                 'y la banda las pone justo ahí. No se sabe cuál de los dos efectos gana. Con 10 semillas se ve cuánto es suerte, y '
                 'con menos de 12 compras al año la combinación no cuenta.',
    'comprobacion': 'La forma pareja con 6 niveles y A en 6 USD repite lo de H012 (promedio de 0,774 con 6 niveles y de 0,774 con A en 6, '
                    'peor que los 0,879 de la grilla de H011). Cuenta como mejora una combinación con puntaje sobre 0,879 y 12 '
                    'compras al año o más; si solo supera los 0,809 de H012 mejora el promedio de las semillas pero no a la mejor. '
                    'Mirar compras al año, valor final, peor caída y el desvío entre semillas. Si la ganadora queda en un borde '
                    '(banda de 5 o de 25 %, 6 o 20 niveles, A de 6 o de 12) la siguiente lo pasa.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': '6, 8, 12 o 20 niveles libres, más las OA abiertas (que suman a la lista); al azar dos pueden caer en el mismo '
                       'precio y queda uno', 'inicial': 6, 'rango': (2, 20), 'opciones': [6, 8, 12, 20]},
        'a': {'regla': 'A de 6, 9 o 12 USD', 'inicial': 6.0, 'rango': (6.0, 12.0), 'opciones': [6.0, 9.0, 12.0]},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 270 USD', 'inicial': 270.0, 'rango': (270.0, 270.0)},
        'delta_h': {'regla': 'Cada 30 días', 'inicial': 720.0, 'rango': (720.0, 720.0)},
        'd': {'regla': 'Niveles al azar: parejos entre el mínimo y el máximo vistos, o el 80 % en la banda del 5, 10, 15 o 25 % bajo '
                       'el precio y el 20 % parejo en todo el rango (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 10, 'opciones': ['pareja', 'a05', 'a10', 'a15', 'a25']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

PESO = 0.8


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    if p.d == 'pareja':
        forma = niv.uniforme
    else:
        # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
        # sola fallaría.
        ancho = int(p.d[1:]) / 100
        forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles)
