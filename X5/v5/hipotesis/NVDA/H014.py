HIPOTESIS = {
    'id': 'H014',
    'activo': 'NVDA',
    'compara_con': 'H012',
    'cambio': 'A y pérdida máxima como porcentaje del precio en vez de USD fijos: A en 1,5, 2, 2,5, 3 o 4 % del precio y pérdida máxima '
              'en 10, 15, 20 o 30 % del precio (20 combinaciones), más la opción "fijo" (A en 6 USD y pérdida máxima en 50 USD, la '
              'ganadora de H012). Se recalculan con el precio de cierre anterior cada vez que se regeneran los niveles. Los niveles '
              'son los de H012: 250 al azar con el 80 % en la banda del 8 % bajo el precio, factor_B en 1, regenerados cada 24 '
              'horas. Cada opción corre 25 semillas (525 corridas).',
    'mecanismo': 'NVDA pasó de unos 18 USD de precio medio en 2022 a 193 en 2026, y el rango de una vela de hora subió casi igual: 0,28 '
                 'USD en 2022, 0,35 en 2023, 1,23 en 2024, 1,50 en 2025 y 1,78 en 2026. En porcentaje del precio el rango es '
                 'parecido todos los años (1,5 %, 1,0 %, 1,2 %, 1,0 % y 0,95 %). Entonces A en 6 USD son 21 rangos de hora en 2022 y '
                 '3,4 en 2026, y la pérdida máxima de 50 USD es 2,7 veces el precio de 2022: ahí no corta nunca. Los resultados '
                 'por año de H012 lo muestran: 2022 en -885 USD y 2023 en +3.405, contra +11.992 en 2024. Ejemplo: A de 2,5 % es '
                 '6 USD con el precio en 240 (como hoy) pero 0,6 USD con el precio en 24. La hipótesis es que el trailing y el '
                 'corte funcionan a la misma escala en todo el periodo y que los primeros años dejan de ser plata muerta. No se '
                 'sabe si el A que sirve hoy sirve en proporción en 2022, ni si más OA abiertas con precios bajos aumentan la '
                 'caída. Con piso de 0,6 USD en A (el mínimo de la ficha). Con 25 semillas se ve cuánto de cada diferencia es '
                 'de la grilla.',
    'comprobacion': 'La opción "fijo" es la ganadora de H012 con 25 semillas (promedio de 2,960 con 12 semillas, valor final de 32.012 USD '
                    'y peor caída de 42,3 %): tiene que quedar cerca. Cuenta como mejora una opción con puntaje sobre 2,902 y 12 '
                    'compras al año o más. Mirar el resultado por año (si la mejora viene de 2022 y 2023, que es lo que se '
                    'espera), la peor caída (pesa la mitad), el máximo de OA y los cierres por pérdida máxima. Con A de 2,5 % y '
                    'pérdida máxima de 20 % el valor de hoy es casi el de "fijo", así que lo que cambia es solo el pasado. Si '
                    'la ganadora queda en un borde (A de 1,5 o de 4 %, pérdida máxima de 10 o de 30 %) la siguiente lo pasa.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 250 niveles libres, más las OA abiertas. Si las OA pasan de 250, se entregan solo los 250 más '
                       'cercanos al precio', 'inicial': 250, 'rango': (2, 250)},
        'a': {'regla': 'A como porcentaje del precio de cierre anterior (1,5; 2; 2,5; 3 o 4 %), con piso de 0,6 USD, recalculado '
                       'cada vez que se regeneran los niveles; en la opción "fijo", 6 USD', 'inicial': 6.0, 'rango': (0.6, 30.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima como porcentaje del precio de cierre anterior (10, 15, 20 o 30 %), recalculada '
                                 'cada vez que se regeneran los niveles; en la opción "fijo", 50 USD', 'inicial': 50.0,
                        'rango': (1.0, 200.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Niveles al azar: el 80 % en la banda del 8 % bajo el precio y el 20 % parejo en todo el rango (la semilla '
                       'fija el sorteo). La opción dice cómo se fijan A y la pérdida máxima: "fijo" o aXXX_pYY (A en XXX por mil '
                       'del precio y pérdida máxima en YY % del precio)',
              'azar': True, 'semilla': 0, 'semillas': 25,
              'opciones': ['fijo'] + [f'a{a:03d}_p{p}' for a in (15, 20, 25, 30, 40) for p in (10, 15, 20, 30)]},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

TOPE_N = 250
ANCHO = 0.08
PESO = 0.8
A_MIN = 0.6        # el mínimo de la ficha
PM_MIN = 1.0


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None:
        return None
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ANCHO) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, modo='azar', semilla=p.semilla, oa=e.niveles_oa).niveles
    # Las OA cuentan dentro de N, pero con la banda angosta pueden pasar de 250 (254 en H012). Con todo el reparto ocupado por
    # OA no queda ninguna OE que reponer: se entregan solo los 250 más cercanos al precio; las OA que quedan fuera siguen
    # abiertas y solo dejan de reponerse al cerrar.
    if len(niveles) > TOPE_N:
        niveles = tuple(sorted(sorted(niveles, key=lambda x: abs(x - e.precio))[:TOPE_N]))
    if p.d == 'fijo':
        return Ajuste(niveles=niveles)
    a_txt, pm_txt = p.d.split('_')
    a = max(A_MIN, int(a_txt[1:]) / 1000 * e.precio)
    perdida_max = max(PM_MIN, int(pm_txt[1:]) / 100 * e.precio)
    return Ajuste(niveles=niveles, a=a, perdida_max=perdida_max)
