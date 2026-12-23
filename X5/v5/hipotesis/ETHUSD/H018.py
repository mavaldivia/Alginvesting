HIPOTESIS = {
    'id': 'H018',
    'activo': 'ETHUSD',
    'compara_con': 'H015',
    'cambio': 'Los 180 niveles quedan en una banda pegada al precio de hoy, entre el 1, 2, 4, 8, 16 o 32 % bajo el precio y el '
              'precio, en vez de la mitad de abajo del rango visto (6 corridas). Lo demás igual a la ganadora de H015: 1 OA a '
              'la vez, pérdida máxima de 1.000 USD sin OA abierta y de 150 USD con una abierta (con los niveles al tope del '
              'rango), A en 6 USD, factor_B en 0,2 y regeneración cada hora.',
    'mecanismo': 'En H008 repartir los niveles abajo del rango visto mejoró, pero eso solo compra cuando el precio ya cayó mucho '
                 'desde el máximo: 65 compras en 4,5 años, y la ganancia queda en unos +380 USD. En H015 el corte propio de 150 USD '
                 'libera el cupo de 1 OA cuando la compra sale mal. Con una banda pegada al precio la OE queda a pocos '
                 'USD del precio de hoy y se llena con cualquier retroceso chico; con A de 6 USD (unos 60 USD de precio con 0,1 ETH) '
                 'cada compra cierra con +5 a +9 USD apenas el precio rebota. Con 1 % bajo el precio se compra casi todos '
                 'los días, con 32 % es parecido a la grilla entera. Ya pasó que más compras no bastan: en H000 había 783 compras y '
                 'cada corte de 200 USD se llevaba 40 cierres. Aquí la diferencia es que hay 1 OA a la vez y cortes de 150 USD, y '
                 'no se sabe si la ganancia de cada día alcanza para pagar los cortes de una caída como la de 2022.',
    'comprobacion': 'Para ver si la política calza, con la banda de 32 % las compras tienen que ser de varios cientos y el máximo de '
                    'OA a la vez 1 (si sale 2 o más, la política está mal). Mirar cuántas compras y cuántos cortes por pérdida '
                    'máxima hay con cada banda. Cuenta como mejora una banda que suba el puntaje contra 0,588 (H015) y, para '
                    'superar la mejor de H006 (0,650, que no opera), la cuenta tiene que ganar plata con menos caída. Si la '
                    'ganadora cae en 1 o 32 %, los bordes, sigue otra hipótesis. No hay azar: cada banda es una corrida.',
    'nivel_riesgo': 0,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 6 USD', 'inicial': 6.0, 'rango': (6.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': '1.000 USD sin OA abierta y 150 USD con una abierta', 'inicial': 1000.0,
                        'rango': (150.0, 1000.0)},
        'delta_h': {'regla': 'Cada hora, para poder cambiar de estado', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'd': {'regla': 'Sin OA abierta, niveles parejos entre el 1, 2, 4, 8, 16 o 32 % bajo el precio y el precio; con una '
                       'abierta, niveles al tope del rango',
              'azar': False, 'semilla': None,
              'opciones': ['banda_1', 'banda_2', 'banda_4', 'banda_8', 'banda_16', 'banda_32']},
    },
}

import X5V5_niveles as niv
from X5V5_motor import Ajuste

BANDA = {'banda_1': 0.01, 'banda_2': 0.02, 'banda_4': 0.04, 'banda_8': 0.08, 'banda_16': 0.16, 'banda_32': 0.32}


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if not e.actualiza or e.minimo is None or e.precio is None:
        return None
    if e.n_oa == 0:
        hasta = min(e.maximo, e.precio)
        # Al principio el rango visto mide pocos ticks y la banda no alcanza para los n niveles: se alarga lo justo.
        desde = max(e.minimo, min(hasta * (1 - BANDA[p.d]), hasta - 2 * p.n * niv.TICK))
        # Si el precio está pegado al mínimo visto (primera hora), entre `desde` y `hasta` caben menos de n ticks y salen
        # menos de n niveles: la banda se alarga hacia arriba, sin pasar del máximo visto.
        if hasta - desde < 2 * p.n * niv.TICK:
            hasta = min(e.maximo, desde + 2 * p.n * niv.TICK)
        niveles = niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(desde, hasta), oa=e.niveles_oa).niveles
        return Ajuste(niveles=niveles, perdida_max=1000.0)
    # Con una OA abierta los niveles van al tope del rango (360 ticks bajo el máximo): ahí casi nunca llega el precio.
    desde = max(e.minimo, e.maximo - 2 * p.n * niv.TICK)
    niveles = niv.generar(p.n, e.minimo, e.maximo, forma=niv.tramo(desde, e.maximo), oa=e.niveles_oa).niveles
    return Ajuste(niveles=niveles, perdida_max=150.0)
