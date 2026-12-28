HIPOTESIS = {
    'id': 'H015',
    'activo': 'GOOGL',
    'compara_con': 'H014',
    'cambio': 'La pérdida máxima, que en GOOGL fija el tope de OA, deja de ser fija y depende de dónde está el precio dentro del rango visto: '
              'dentro de una zona (arriba o abajo del rango, de 30, 50 o 70 % de su tamaño) vale 75 USD, y fuera de ella 90, 110 o 130 '
              'USD, o sea menos tope. Se cruzan el sentido de la zona (arriba o abajo), su tamaño, la pérdida máxima de fuera de la '
              'zona y la banda bajo el precio donde va el 80 % de los niveles (10 o 12 % del precio), todas las combinaciones (36 '
              'combinaciones). Nivel de riesgo en 14. Los niveles se sortean al azar y cada combinación corre 15 semillas (540 '
              'corridas). Lo demás igual a la ganadora de H013: 250 niveles, A en 3 USD, factor_B en 1, 20 % de los niveles parejo '
              'en todo el rango, regenerados cada 7 días.',
    'mecanismo': 'En H014 el nivel 14 (más tope de OA) subió el valor final de 16.780 a 17.254 USD y la peor caída de 60,3 a 70,5 %, con '
                 'el resultado por año distinto: 2022 empeoró de -1.159 a -1.549 USD, 2023 mejoró de +3.319 a +3.702 y 2026 de +2.493 a '
                 '+3.055, y 2024 y 2025 quedaron casi iguales. En 2022 el precio de GOOGL cae de 144 a 88 USD (-39 %) y en 2023 sube '
                 'de 90 a 140. Más tope sirvió cuando el mercado subía y perjudicó cuando bajaba. La pérdida máxima no se puede '
                 'bajar de unos 65 USD porque se rompe (L011), así que el tope se mueve con la pérdida máxima entre 75 y 130 USD. '
                 'Ejemplo con la cuenta en 10.000 USD y nivel 14: con 75 USD el tope es floor(0,99 x 10.000 / 75) = 132 OA y con '
                 '110 USD es 90. Ejemplo de la zona: con el mínimo visto en 84 USD y el máximo en 150 USD, un precio de 135 está en '
                 '(135 - 84) / (150 - 84) = 77 % del rango, o sea dentro de la zona de arriba de 30, de 50 y de 70 %. Se prueban los dos sentidos '
                 'porque no se sabe cuál gana: con el precio arriba en el rango es seguir la tendencia, con el precio abajo es '
                 'apostar al rebote. El rango visto crece con el tiempo y al principio es chico, así que la posición de los primeros '
                 'días no dice mucho. No se sabe cuánto de la diferencia de H014 es del mercado de cada año.',
    'comprobacion': 'Contra la ganadora de H013 (nivel 10, pérdida máxima fija en 75 USD, banda del 10 %: promedio de 2,941 por semilla y '
                    'puntaje 2,908, 16.780 USD y peor caída de 60,3 %) y contra H014 (nivel 14 con 75 USD fijos: 2,888, 17.254 USD y '
                    '70,5 %). Cuenta como mejora una combinación con puntaje sobre 2,908 y 12 compras al año o más. Mirar el promedio '
                    'por sentido (arriba o abajo) y por tamaño de zona: si los dos sentidos dan lo mismo, la regla no sirve. Mirar el '
                    'resultado por año (si 2022 mejora respecto de H014 y 2023 y 2026 no empeoran), máximo de OA y peor caída. Si la '
                    'ganadora queda en un borde (zona de 30 o de 70 %, pérdida máxima de fuera de 90 o de 130 USD, banda de 10 o de '
                    '12 %) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima de 75 USD dentro de la zona de posición, y de 90, 110 o 130 USD fuera de ella',
                        'inicial': 110.0, 'rango': (75.0, 130.0), 'opciones': [90.0, 110.0, 130.0]},
        'delta_h': {'regla': 'Cada 7 días', 'inicial': 168.0, 'rango': (168.0, 168.0)},
        'd': {'regla': 'Sentido y tamaño de la zona, y banda de los niveles: "arriba50_a10" es el precio en la mitad de arriba del '
                       'rango visto con el 80 % de los niveles en la banda del 10 % bajo el precio; "abajo30_a12" es el 30 % de '
                       'abajo con la banda del 12 %. Los niveles son al azar (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 15,
              'opciones': [f'{s}{u}_{b}' for s in ('arriba', 'abajo') for u in (30, 50, 70) for b in ('a10', 'a12')]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
PESO = 0.8
PM_ZONA = 75.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    zona, banda = p.d.split('_')
    sentido = 'arriba' if zona.startswith('arriba') else 'abajo'
    tamano = int(zona[len(sentido):]) / 100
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
    ancho = int(banda[1:]) / 100
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
