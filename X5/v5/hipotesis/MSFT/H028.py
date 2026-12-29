HIPOTESIS = {
    'id': 'H028',
    'activo': 'MSFT',
    'compara_con': 'H027',
    'cambio': 'La pérdida máxima deja de ser fija en 100 USD y sube a 140 o 200 USD en una parte del rango visto: cuando el precio está en el 40 % o el 20 % de arriba del rango visto (top60 y top80), o cuando está bajo esa zona (bot60 y bot80); ctrl deja 100 USD siempre (10 combinaciones). '
              'Lo demás es la ganadora de H027: A en 35 USD, factor_B en 0,5, 90 niveles al azar con el 80 % en la banda del 10 % bajo el precio, Δ de 15 días, espera de 40 % antes de poner niveles y nivel de riesgo 14. Cada combinación corre 54 semillas (540 corridas).',
    'mecanismo': 'En H027 la pérdida máxima de 100 y 110 USD dio lo mismo (4,55 y 4,58) y 120 USD bajó a 4,12, o sea que 100 USD es el piso de la ficha y el óptimo de una pérdida máxima fija. Una pérdida máxima más alta baja el tope de OA (0,99 x cuenta / pérdida máxima: con la cuenta en 20.000 USD, 198 OA con 100 USD, 141 con 140 y 99 con 200). '
                 'Desde la partida del 2022-09-20 el precio está en el 40 % de arriba del rango visto (posición de 0,60 o más; mínimo 211,8 y máximo 561,0 USD) el 49, 91, 100, 98 y 58 % de las horas de 2022 a 2026, y en el 20 % de arriba (0,80 o más) el 26, 60, 84, 63 y 27 %. '
                 'En la mejor corrida de H027 el 2026 queda en -1.688 USD (el precio baja de 483, el cierre de 2025, a 371, el de marzo) y el 2025 en +11.914; el 2026 da +85, +693 y -221 en promedio con 100, 110 y 120 USD. En H002 la caída de MSFT venía de OA compradas cerca del máximo que quedaban abiertas (con 180 niveles), '
                 'lo que apunta a menos tope arriba (top); la otra dirección (bot) es menos tope cuando el precio ya cayó, que es el caso del 2026. En H016, 150 USD en el 30 % de abajo contra 200 fuera casi no movió el puntaje, con otra base de tope y otro A. '
                 'No se sabe si alguna de las dos direcciones sube el puntaje con la base en 100 USD; es un camino de precios y la espera de 40 % parte el 2022-09-20.',
    'comprobacion': 'La combinación ctrl con pérdida máxima de 100 USD es la ganadora de H027 otra vez (5,394; 21.737 USD, peor caída de 34,5 %; el promedio de sus 30 semillas fue 5,471) y tiene que dar parecido con 54 semillas (las dos copias, con 140 y 200, deben dar lo mismo entre sí porque ctrl ignora esa pérdida máxima). '
                    'Cuenta como mejora una combinación con puntaje sobre 5,394 y 12 compras al año o más. Mirar el promedio por regla (ctrl, top60, top80, bot60 y bot80) y por pérdida máxima de la zona alta o baja (140 y 200 USD), el resultado por año (2022 y 2026, donde el precio está bajo la zona), la peor caída (pesa la mitad en el puntaje), el máximo de OA y las corridas quemadas. '
                    'Si la ganadora queda en un borde (200 USD, zona de 0,80) la siguiente lo pasa; si gana ctrl, una pérdida máxima fija de 100 USD queda como la mejor en MSFT.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'Siempre 90 niveles libres, más las OA abiertas', 'inicial': 90, 'rango': (2, 250)},
        'a': {'regla': 'Siempre 35 USD', 'inicial': 35.0, 'rango': (35.0, 35.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Pérdida máxima de 100 USD, salvo en la zona que dice la etiqueta d, donde vale 140 o 200 USD',
                        'inicial': 140.0, 'rango': (100.0, 200.0), 'opciones': [140.0, 200.0]},
        'delta_h': {'regla': 'Cada 15 días', 'inicial': 360.0, 'rango': (360.0, 360.0)},
        'd': {'regla': 'Zona de la pérdida máxima alta: "top60" es con el precio en el 40 % de arriba del rango visto (posición de 0,60 o más) y "bot80" es con el precio bajo el 20 % de arriba (posición bajo 0,80); "ctrl" es 100 USD siempre. '
                       'Niveles al azar con el 80 % en la banda del 10 % bajo el precio y el 20 % parejo, y espera de 40 % antes de poner niveles (la semilla fija el sorteo)',
              'azar': True, 'semilla': 0, 'semillas': 54, 'opciones': ['ctrl', 'top60', 'top80', 'bot60', 'bot80']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

ANCHO = 0.10
PESO = 0.8
ESPERA = 0.40
PM_BASE = 100.0


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    pm = PM_BASE
    if p.d != 'ctrl':
        umbral = int(p.d[3:]) / 100
        pos = _posicion(e)
        arriba = pos is not None and pos >= umbral
        if (p.d.startswith('top') and arriba) or (p.d.startswith('bot') and not arriba):
            pm = p.perdida_max
    if not e.actualiza:
        return Ajuste(perdida_max=pm)
    # Con niveles ya puestos se siguen regenerando aunque el rango visto baje del umbral porque el precio subió.
    if not e.niveles and (e.maximo - e.minimo) / e.precio < ESPERA:
        return Ajuste(perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla,
                                      oa=e.niveles_oa).niveles, perdida_max=pm)
