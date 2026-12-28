HIPOTESIS = {
    'id': 'H018',
    'activo': 'NVDA',
    'compara_con': 'H017',
    'cambio': 'La pérdida máxima, que en NVDA fija el tope de OA, deja de ser fija y depende de dónde está el precio dentro del rango visto: '
              'dentro de una zona (arriba o abajo del rango, de 30, 50 o 70 % de su tamaño) vale 45 USD y fuera de ella 55, 65 u 80 USD, '
              'o sea menos tope. Se cruzan el sentido de la zona, su tamaño y la pérdida máxima de fuera, todas las combinaciones (18 '
              'combinaciones). Nivel de riesgo en 14. Los niveles son los de H017: 250 al azar con el 80 % en la banda del 8 % bajo '
              'el precio y el 20 % parejo, regenerados cada 24 horas. Cada combinación corre 30 semillas (540 corridas). A en 8 USD y '
              'factor_B en 0,7, la ganadora de H017.',
    'mecanismo': 'Entre H016 (nivel 25) y H017 (nivel 14), con la misma combinación y las mismas 15 semillas, el resultado por año cambió así: 2022 de -342 a -446 '
                 'USD, 2023 de +1.716 a +2.376 y 2024 de +10.521 a +11.963, y 2025 y 2026 igual. Más tope sirvió cuando el precio subía '
                 'y perjudicó un poco cuando bajaba (2022). Con el nivel en 14 (el techo de la plata real) el tope no se puede subir, '
                 'pero sí se puede mover la pérdida máxima, que lo fija: ejemplo con la cuenta en 3.000 USD y nivel 14, con 45 USD el '
                 'tope es floor(0,99 x 3.000 / 45) = 66 OA y con 65 USD es 45; con la cuenta en 10.000 USD, 220 y 152. La pérdida '
                 'máxima de 45 USD fue la mejor con A en 8 y factor_B en 0,7 (45, 50 y 58 dieron 2,86, 2,84 y 2,66) y la de 80 fue '
                 'la peor de H016 (2,11 de promedio con nivel 25). Ejemplo de la zona con el mínimo visto en 18 USD y el máximo '
                 'en 150 USD: un precio de 135 está en (135 - 18) / (150 - 18) = 89 % del rango, dentro de la zona de arriba de 30, '
                 '50 y 70 %. Se prueban los dos sentidos porque no se sabe cuál gana: con el precio arriba es seguir la tendencia, '
                 'con el precio abajo es apostar al rebote. El rango visto crece con el tiempo y los primeros días no dice mucho. '
                 'No se sabe cuánto de la diferencia entre niveles es del mercado de cada año.',
    'comprobacion': 'Contra la ganadora de H017 (pérdida máxima fija en 45 USD con nivel 14: promedio de 2,862 por semilla con 15 semillas y '
                    'puntaje 2,797, 30.436 USD y peor caída de 39,7 %) y contra H012 (nivel 10, 2,902). Cuenta como mejora una '
                    'combinación con puntaje sobre 2,797 y 12 compras al año o más; si supera 2,902 es la mejor de NVDA con nivel 14 '
                    'o menos. Mirar el promedio por sentido (arriba o abajo) y por tamaño de zona: si los dos sentidos dan lo mismo, la '
                    'regla no sirve. Mirar el resultado por año (si 2022 no empeora y 2023 y 2024 no bajan), máximo de OA y peor caída. '
                    'Si la ganadora queda en un borde (zona de 30 o de 70 %, pérdida máxima de fuera de 55 o de 80 USD) la siguiente lo '
                    'pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 8 USD', 'inicial': 8.0, 'rango': (8.0, 8.0)},
        'factor_b': {'regla': 'Siempre 0,7', 'inicial': 0.7, 'rango': (0.7, 0.7)},
        'perdida_max': {'regla': 'Pérdida máxima de 45 USD dentro de la zona de posición, y de 55, 65 u 80 USD fuera de ella',
                        'inicial': 65.0, 'rango': (45.0, 80.0), 'opciones': [55.0, 65.0, 80.0]},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Sentido y tamaño de la zona: "arriba50" es el precio en la mitad de arriba del rango visto; "abajo30" es el 30 % '
                       'de abajo. Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 30,
              'opciones': [f'{s}{u}' for s in ('arriba', 'abajo') for u in (30, 50, 70)]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.08
PESO = 0.8
PM_ZONA = 45.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    sentido = 'arriba' if p.d.startswith('arriba') else 'abajo'
    tamano = int(p.d[len(sentido):]) / 100
    pos = _posicion(e)
    pm = p.perdida_max
    if pos is not None:
        # 'arriba50': el precio está en la mitad de arriba del rango visto (posición desde 0,50); 'abajo30': en el 30 % de
        # abajo (posición hasta 0,30). El tamaño es el de la zona, igual en los dos sentidos.
        en_zona = pos >= 1.0 - tamano if sentido == 'arriba' else pos <= tamano
        if en_zona:
            pm = PM_ZONA
    if not e.actualiza:
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250 (254 en H012, 279 en H016). Con todo el
    # reparto ocupado por OA no queda ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que
    # quedan fuera siguen abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
