HIPOTESIS = {
    'id': 'H900',
    'activo': 'BTCUSD',
    'compara_con': 'H019',
    'cambio': 'Prueba de `[X5V5-D7]`, no es una hipótesis del loop. Mismos niveles que H019 (40 niveles, 95 % entre la '
              'mitad del precio y el precio con más peso cerca del precio, Δ de 5 días), pero `A` lo decide una '
              'regresión lineal múltiple (RLM): predice cuánto se va a mover el precio en las próximas 24 horas y, si '
              'espera más que la mediana de lo visto hasta ahora, `A` sube de 3 a 6 USD. La opción `fijo` es H019 con '
              'piso50_95, sin modelo.',
    'mecanismo': 'Con más movimiento esperado, un trailing stop más ancho cierra menos OA por un tirón de pocas horas. '
                 'Digamos que la RLM espera 0,8 % de desviación por hora y la mediana de lo visto es 0,5 %: usa A 6. '
                 'Si espera 0,3 %, usa A 3.',
    'comprobacion': 'La opción fijo tiene que dar lo mismo que piso50_95 de H019 con la misma semilla. La RLM se compara '
                    'contra fijo semilla por semilla. Además: cambiar los datos futuros no cambia lo decidido antes, y '
                    'cada corrida da lo mismo sola, en lote o en paralelo.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 40 niveles', 'inicial': 40, 'rango': (40, 40)},
        'a': {'regla': 'Con rlm, 3 USD o 6 USD según lo que espere el modelo; con fijo, siempre 3 USD',
              'inicial': 3.0, 'rango': (3.0, 6.0)},
        'factor_b': {'regla': 'Siempre 0,2', 'inicial': 0.2, 'rango': (0.2, 0.2)},
        'perdida_max': {'regla': 'Siempre 400 USD', 'inicial': 400.0, 'rango': (400.0, 400.0)},
        'delta_h': {'regla': 'Cada 5 días; la primera vez se espera entre 1 hora y 5 días según el desfase',
                    'inicial': 120.0, 'rango': (1.0, 120.0)},
        'd': {'regla': '95 % de los niveles entre la mitad del precio y el precio, con más peso cerca del precio '
                       '(t + 0,1); el resto pareja entre el mínimo y el máximo vistos. No hay azar en los niveles: la '
                       'semilla de cada corrida solo fija el desfase de la primera regeneración',
              'azar': True, 'semilla': 0, 'semillas': 3,
              'opciones': ['fijo', 'rlm']},
    },
}

from dataclasses import replace

import numpy as np
from sklearn.linear_model import LinearRegression

import X5V5_niveles as niv
from X5V5_motor import Ajuste

SEMILLAS = HIPOTESIS['reglas']['d']['semillas']
PARTE, PISO = 0.95, 0.5          # piso50_95 de H019
A_BAJO, A_ALTO = 3.0, 6.0

VENTANA = 24                     # horas hacia atrás de las que salen las variables
HORIZONTE = 24                   # horas hacia adelante que predice el modelo
REENTRENAR = 24                  # cada cuántas horas se vuelve a ajustar
MINIMO = 24 * 30                 # sin 30 días de ejemplos ya completos, el modelo no decide y queda A como venía


class _Visto:
    """Lo que la política vio hasta ahora. El motor la llama una vez por hora con el `Estado` y nada más, así que lo
    que aprende lo guarda aquí. Se borra cuando `e.ts` no avanza: el mismo módulo corre otra combinación o semilla y,
    sin borrar, esa corrida entrenaría con el futuro de la anterior."""

    def __init__(self):
        self.reiniciar()

    def reiniciar(self):
        self.ts = None
        self.cierres = []
        self.drawdowns = []
        self.filas = []      # variables de cada hora, en el orden en que se vieron
        self.metas = []      # lo que pasó en las HORIZONTE horas siguientes a cada fila, cuando ya se sabe
        self.modelo = None
        self.umbral = None
        self.reajuste = 0

    def ver(self, e):
        if self.ts is not None and e.ts <= self.ts:
            self.reiniciar()
        self.ts = e.ts
        if e.precio is None:
            return
        self.cierres.append(e.precio)
        self.drawdowns.append(e.drawdown)
        n = len(self.cierres)
        if n > VENTANA:
            c = np.log(np.asarray(self.cierres[-VENTANA - 1:]))
            self.filas.append([np.std(np.diff(c)), c[-1] - c[0], self.drawdowns[-1]])
        else:
            self.filas.append(None)
        # La fila j (cierre j) se completa cuando ya se vieron HORIZONTE cierres después.
        j = n - 1 - HORIZONTE
        if j >= 0 and self.filas[j] is not None:
            c = np.log(np.asarray(self.cierres[j:j + HORIZONTE + 1]))
            self.metas.append((j, np.std(np.diff(c))))
        self.reajuste += 1
        if self.reajuste >= REENTRENAR and len(self.metas) >= MINIMO:
            self._entrenar()
            self.reajuste = 0

    def _entrenar(self):
        X = np.asarray([self.filas[j] for j, _ in self.metas])
        y = np.asarray([m for _, m in self.metas])
        self.modelo = LinearRegression().fit(X, y)
        self.umbral = float(np.median(y))

    def a_para(self):
        if self.modelo is None or self.filas[-1] is None:
            return None
        esperado = float(self.modelo.predict(np.asarray([self.filas[-1]]))[0])
        return A_ALTO if esperado > self.umbral else A_BAJO


_VISTO = _Visto()


def _tramo(precio):
    desde = PISO * precio

    def forma(p):
        t = np.clip((p - desde) / (precio - desde), 0.0, 1.0)
        return np.where((p >= desde) & (p <= precio), t + 0.1, 0.0)
    return forma


def politica(e, p):
    if p.d == 'rlm':
        _VISTO.ver(e)    # con fijo no se ve ni se entrena nada: es H019 y cuesta lo mismo
    ajuste = None
    if e.actualiza and e.minimo is not None:
        forma = niv.mezcla((PARTE, _tramo(e.precio)), (1.0 - PARTE, niv.uniforme))
        niveles = niv.generar(p.n, e.minimo, e.maximo, forma=forma, oa=e.niveles_oa).niveles
        # Sin niveles puestos todavía es la primera regeneración: desfase de k/SEMILLAS de Δ, como en H015 a H019.
        if len(e.niveles) == 0:
            fase = (p.semilla * p.delta_h) // SEMILLAS
            ajuste = Ajuste(niveles=niveles, delta_h=fase) if fase >= 1 else Ajuste(niveles=niveles)
        else:
            ajuste = Ajuste(niveles=niveles, delta_h=p.delta_h)
    if p.d == 'rlm':
        a = _VISTO.a_para()
        if a is not None and a != e.a:
            ajuste = replace(ajuste or Ajuste(), a=a)
    return ajuste
