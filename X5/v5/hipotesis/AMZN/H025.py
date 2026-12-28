HIPOTESIS = {
    'id': 'H025',
    'activo': 'AMZN',
    'compara_con': 'H024',
    'cambio': 'Se baja la pérdida máxima de dentro de la mitad de arriba del rango visto bajo el borde de H024 (78 USD) y se mira la forma de los niveles: pérdida máxima de dentro de 70, 74 o 78 '
              'USD, banda de 6, 8, 10, 12 o 15 % bajo el precio y 60, 80 o 95 % de los niveles en ella (45 combinaciones). Lo demás es la ganadora de H024: pérdida máxima de 85 USD '
              'fuera de la zona, A en 15 USD, factor_B en 0,1, espera de 100 % antes de poner niveles, Δ de 3 días, nivel de riesgo 14 y 250 niveles al azar. Cada combinación corre '
              '12 semillas (540 corridas).',
    'mecanismo': 'En H024 la pérdida máxima de dentro de 85, 82, 80 y 78 USD dio 7,20, 7,24, 7,27 y 7,31 sin ninguna corrida quemada en las 576: con la espera de 100 % el precipicio de H014 (83 USD daba un '
                 'tercio y 70 USD se rompía, sin espera) no aparece hasta 78 USD, y más abajo no se probó. El tope es floor(0,99 x cuenta / pérdida máxima): con la cuenta en 9.231 USD (la mediana de la mejor '
                 'corrida de H022) da 107 con 85, 117 con 78, 123 con 74 y 130 con 70. En la mejor corrida de H024 las OA están en el tope de OA el 12,6 % de las horas (el 18,8 % sobre el 90 % del tope) y el '
                 'precio mediano pasa de 122,7 USD en 2022 a 126,6, 183,5, 222,0 y 250,7 USD en 2023 a 2026, con A fijo en 15 USD (el 12 % del precio en 2023 y el 6 % en 2026). '
                 'La forma de los niveles de AMZN se probó sin la espera y con otros A: en H007 la banda de 15 % dio 8.737 USD contra 7.506 USD de la grilla pareja, y desde H011 se usa 10 % con el 80 %; con nivel 14, A en 15 USD y la espera '
                 'de 100 % no se ha movido, y no se sabe si A de 15 USD, que descarta niveles cerca del precio, cambia cuál es el mejor ancho. Se cruza la forma con la pérdida máxima porque con más tope entran más '
                 'OA y una banda angosta las junta más cerca del precio.',
    'comprobacion': 'La combinación de pérdida máxima de dentro de 78 USD, banda de 10 % y 80 % de los niveles en ella es la de H024 con factor_B en 0,1 (en H024 la pérdida máxima de 78 USD dentro y 85 USD fuera dio 7,35 de '
                    'promedio sobre sus cuatro combinaciones de A y factor_B, y la ganadora, con factor_B en 0,05, 7,385): tiene que dar parecido con 12 semillas. '
                    'Cuenta como mejora una combinación con puntaje sobre 7,292 y 12 compras al año o más. Mirar el promedio por pérdida máxima de dentro con las corridas quemadas: si 74 y 70 suben sin quemar, el '
                    'precipicio se movió más abajo; si empiezan a quemar o a bajar, el borde es 78 USD. Mirar el promedio por ancho de banda y por parte en ella, la peor caída (pesa la mitad en el puntaje), el máximo de OA y el '
                    'resultado por año (2022 en 0). Si la ganadora queda en un borde (70 USD dentro, banda de 6 o de 15 %, 60 o 95 % en ella) la siguiente lo pasa.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 15 USD', 'inicial': 15.0, 'rango': (15.0, 15.0)},
        'factor_b': {'regla': 'Siempre 0,1', 'inicial': 0.1, 'rango': (0.1, 0.1)},
        'perdida_max': {'regla': 'Pérdida máxima de 85 USD fuera de la mitad de arriba del rango visto; dentro vale 70, 74 o 78 USD (va en la etiqueta d)',
                        'inicial': 85.0, 'rango': (70.0, 85.0)},
        'delta_h': {'regla': 'Cada 3 días', 'inicial': 72.0, 'rango': (72.0, 72.0)},
        'd': {'regla': 'Pérdida máxima de dentro de la zona y forma de los niveles: "z74_b10_w80" es 74 USD con el precio en la mitad de arriba del rango visto y el 80 % de los niveles en la banda del 10 % '
                       'bajo el precio, el otro 20 % parejo. Espera de 100 % antes de poner niveles (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 12, 'opciones': ['z70_b6_w60', 'z70_b6_w80', 'z70_b6_w95', 'z70_b8_w60', 'z70_b8_w80', 'z70_b8_w95', 'z70_b10_w60', 'z70_b10_w80', 'z70_b10_w95', 'z70_b12_w60', 'z70_b12_w80', 'z70_b12_w95', 'z70_b15_w60', 'z70_b15_w80', 'z70_b15_w95', 'z74_b6_w60', 'z74_b6_w80', 'z74_b6_w95', 'z74_b8_w60', 'z74_b8_w80', 'z74_b8_w95', 'z74_b10_w60', 'z74_b10_w80', 'z74_b10_w95', 'z74_b12_w60', 'z74_b12_w80', 'z74_b12_w95', 'z74_b15_w60', 'z74_b15_w80', 'z74_b15_w95', 'z78_b6_w60', 'z78_b6_w80', 'z78_b6_w95', 'z78_b8_w60', 'z78_b8_w80', 'z78_b8_w95', 'z78_b10_w60', 'z78_b10_w80', 'z78_b10_w95', 'z78_b12_w60', 'z78_b12_w80', 'z78_b12_w95', 'z78_b15_w60', 'z78_b15_w80', 'z78_b15_w95']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ZONA = 0.50
ESPERA = 1.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pos = _posicion(e)
    pm = p.perdida_max
    zona_txt, ancho_txt, peso_txt = p.d.split('_')
    pm_zona = float(zona_txt[1:])
    ancho = int(ancho_txt[1:]) / 100
    peso = int(peso_txt[1:]) / 100
    # El precio está en la mitad de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - ZONA:
        pm = pm_zona
    ancho_rango = (e.maximo - e.minimo) / e.precio
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.actualiza or (not e.niveles and ancho_rango < ESPERA):
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((peso, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - peso, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250. Con todo el reparto ocupado por OA no queda
    # ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen abiertas y solo
    # dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    return Ajuste(niveles=niveles, perdida_max=pm)
