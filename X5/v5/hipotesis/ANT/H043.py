FECHAS = ['2026-11-17', '2026-11-18', '2026-11-19', '2026-11-20', '2026-11-23', '2026-11-24', '2026-11-25']
OPCIONES_D = [f'D{dias}_W{ancho}_A{pct}@{fecha}'
              for dias in (2, 3, 4, 5, 6) for ancho in (2, 3, 4, 5) for pct in (12, 14, 16, 18) for fecha in FECHAS]

HIPOTESIS = {
    'id': 'H043',
    'activo': 'ANT',
    'compara_con': 'H042',
    'cambio': 'Se repite la grilla ganadora de H042 con tres sesiones más de datos (12-23, 12-24 y 12-28; antes llegaban al 12-22) y se abren las cuatro cosas que se fijaron sobre un solo tramo de 25 días: Δ fijo de 2, 3, 4, 5 o 6 días, ancho de la banda bajo el precio de 2, 3, 4 o 5 %, A como 1,2, 1,4, 1,6 o 1,8 % del precio (con piso de 1,5 USD) y siete fechas de partida (11-17, 11-18, 11-19, 11-20, 11-23, 11-24 y 11-25). Se cruza con N de 235 o 250 y pérdida máxima base de 1.800 o 2.400 USD: 2.240 corridas. La ganadora de H042 (Δ de 4 días, banda de 3 %, A de 1,4 %, partida del 11-24, N de 250 y 2.400 USD) está dentro de la grilla como control. Lo demás es H042: 95 % de los niveles en la banda y el resto parejo, factor_B en 1, pérdida máxima a la mitad con el precio en el 50 % de arriba del rango visto y nivel de riesgo 14.',
    'mecanismo': 'En ANT todo lo afinado hasta H042 salió de un solo camino de 25 días de mercado (del 11-17 al 12-22, con el precio de 98 a 159 USD), y L041 dejó dicho que sin más días no había nada que agregar. Llegaron tres sesiones: 12-23 (de 139 a 154 USD), 12-24 (de 153 a 159) y 12-28 (de 157 a 155). Es poco, pero es lo primero que no se usó para elegir nada. Lo que se mide es cuáles de las decisiones de la grilla de H042 siguen donde estaban: con Δ de 4 días y partida del 11-24 el valor de 4.806 USD dependía de la fase del reloj (L038, L041), y se ve si con los días nuevos el reloj bueno cambia de fase. Cada decisión se abre en vez de dejarla fija en el valor que ganó: el ancho de la banda (L025 vio 3 % en el azar, no con grilla), A como porcentaje del precio (L039 y L040 pusieron un piso de 1,69 USD, y con el precio sobre 121 eso es 1,4 %) y Δ de 5 y 6 días, que solo se miró hasta 5 con otros supuestos. Los puntajes de esta hipótesis y los de H042 no se comparan directo, porque tienen distinto largo de datos; la comparación limpia es la combinación de control contra el resto dentro de esta misma tanda. No se sabe cuánto de lo que salga es del camino y cuánto de la regla: son 28 días de mercado y siguen siendo un solo camino.',
    'comprobacion': 'El control es la combinación de H042 (Δ de 4 días, banda de 3 %, A de 1,4 %, partida del 11-24, N de 250 y 2.400 USD) corrida sobre los datos nuevos. Cuenta como mejora una combinación con puntaje sobre el del control en esta misma tanda y 12 compras al año o más. Mirar los promedios por Δ, por ancho, por A y por fecha de partida, y cuántas de las siete fechas pasan de 4.000 USD, no solo la mejor combinación. Si la mejor de esta tanda es el mismo punto de H042, esa grilla aguanta tres sesiones sin haberlas visto; si cambia de punto, las 25 días estaban afinados al camino.',
    'nivel_riesgo': 14,
    'reglas': {
        'n': {'regla': 'De 235 o 250 niveles libres, más las OA abiertas', 'inicial': 250, 'rango': (2, 250), 'opciones': [235, 250]},
        'a': {'regla': 'A es el mayor entre 1,5 USD y un porcentaje del precio (1,2, 1,4, 1,6 o 1,8 %), recalculado en cada regeneración', 'inicial': 1.5, 'rango': (1.5, 6.0)},
        'factor_b': {'regla': 'Siempre 1 (el tope de factor_B)', 'inicial': 1.0, 'rango': (1.0, 1.0)},
        'perdida_max': {'regla': 'Pérdida máxima base de 1.800 o 2.400 USD; con el precio en el 50 % de arriba del rango visto baja a la mitad (900 a 1.200 USD)',
                        'inicial': 2400.0, 'rango': (900.0, 2400.0), 'opciones': [1800.0, 2400.0]},
        'delta_h': {'regla': 'Δ fijo de 2 a 6 días, según d (la primera usa 2 días)', 'inicial': 48.0, 'rango': (48.0, 144.0)},
        'd': {'regla': '"D4_W3_A14@2026-11-24" es Δ fijo de 4 días, banda de 3 % bajo el precio con el 95 % de los niveles (el resto parejo), A de 1,4 % del precio (el mayor entre eso y 1,5 USD) recalculado en cada regeneración, y sin niveles hasta el 2026-11-24. Grilla pareja, sin azar',
              'azar': False, 'semilla': None, 'opciones': OPCIONES_D},
    },
}

import pandas as pd

import X5V5_niveles as niv
from X5V5_motor import Ajuste

UMBRAL = 0.50
PESO = 0.95
RATIO_PM = 2


def _posicion(e):
    if e.minimo is None or e.maximo is None or e.maximo <= e.minimo:
        return None
    return (e.precio - e.minimo) / (e.maximo - e.minimo)


def politica(e, p):
    # La primera hora no tiene historia (mínimo y máximo en None): el reloj espera a la siguiente.
    if e.minimo is None:
        return None
    cuerpo, fecha = p.d.split('@')
    dias, ancho, pct = cuerpo.split('_')
    ancho = int(ancho[1:]) / 100.0
    a = max(p.a, int(pct[1:]) / 1000.0 * e.precio)
    pos = _posicion(e)
    pm = p.perdida_max
    # El precio está en el 50 % de arriba del rango visto (posición desde 0,50).
    if pos is not None and pos >= 1.0 - UMBRAL:
        pm = p.perdida_max / RATIO_PM
    # Antes de la fecha de partida no se ponen niveles; con niveles ya puestos se siguen regenerando.
    if not e.actualiza or e.ts < pd.Timestamp(fecha):
        return Ajuste(a=a, perdida_max=pm)
    # Siempre con una parte pareja: si el precio cierra justo en el mínimo visto, la parte angosta no deja peso y la forma
    # sola fallaría.
    forma = niv.mezcla((PESO, niv.tramo((1.0 - ancho) * e.precio, e.precio)), (1.0 - PESO, niv.uniforme))
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles, a=a, perdida_max=pm,
                  delta_h=24.0 * int(dias[1:]))
