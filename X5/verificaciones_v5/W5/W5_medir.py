"""[X5V5-W5] Cuánto se pasan las OA del cupo en la mejor hipótesis de cada activo, hoy y con la regla
«a lo más k × (cupo − OA) OE» (k = 0 es hoy, sin la regla). Se corrió antes de llevar la regla al código (k = 0 era la regla vieja); la regla se aplicaba parchando el simulador aquí.
Volver a correrlo hoy da con k = 0 lo mismo que con k = 1 y pisa el CSV."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partialmethod
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / 'scripts'))

import pandas as pd

import config as gc
import reglas_ordenes as reglas
import X4_v4_recolector as r
import X5V5_activos as activos
import X5V5_correr as corr
import X5V5_exportar as exp


def _decidir_con_regla(self, precio, precio_cuenta, k=1):
    if not self._operable:
        return
    p = self.p
    cupo, limite = None, p.limite_oe
    if p.tope is not None:
        cupo = self._cupo(self.valor_cuenta(precio_cuenta))
        if len(self.oa) >= cupo:
            self.tope_activado = True
        libres = k * max(cupo - len(self.oa), 0)
        limite = libres if limite is None else min(limite, libres)
    d = reglas.decidir_ordenes(self.soportes, self.oe, self.oa, precio, p.a, p.min_lotaje, p.units,
                               max_oe=len(self.soportes), pausa=self._pausa(precio), cupo=cupo, lista=self._lista)
    if limite is not None:
        d = reglas.limitar_oe(d, self.oe, limite)
    self.oe.difference_update(d.cancelar)
    self.oe.update(d.poner)


def medir(tarea):
    activo, k = tarea
    if k:
        r.Simulador._decidir = partialmethod(_decidir_con_regla, k=k)
    exportado, cargada, valores = exp.cargar(activo)
    velas, minutos, mercado = corr._cargar(activo, exportado['inicio'])
    velas = velas[velas.index <= pd.Timestamp(exportado['datos_hasta'])]
    sim, params, decl = corr._armar(cargada, valores, (velas, minutos, mercado))
    res = sim.correr(velas)
    tablas = corr._tablas(sim, res)
    m = corr._metricas(activo, tablas, res, params, decl)
    c = tablas['curva']
    fila = {'activo': activo, 'k': k, 'valor_final': m['valor_final'], 'peor_caida': m['peor_caida'],
            'compras': m['compras'], 'max_oa': m['max_oa'], 'puntaje': m['puntaje']}
    if params.tope is not None:
        exceso = c['n_oa'] - c['cupo_oa']
        expuesto = c['n_oa'] + c['n_oe'] - c['cupo_oa']
        fila.update(cupo_final=int(c['cupo_oa'].iloc[-1]), max_exceso_oa=int(exceso.max()),
                    horas_sobre_cupo=float((exceso > 0).mean()), max_si_entran_todas=int(expuesto.max()),
                    med_si_entran_todas=float(expuesto.median()))
    return fila


if __name__ == '__main__':
    tareas = [(a, k) for a in activos.fichas_conocidas() for k in (0, 1, 2, 3)]
    with ProcessPoolExecutor(max_workers=8, max_tasks_per_child=1) as ex:
        filas = list(ex.map(medir, tareas))
    t = pd.DataFrame(filas)
    t.to_csv(Path(__file__).with_name('W5_medicion.csv'), index=False)
    pd.set_option('display.width', 250)
    print(t.round(4).to_string(index=False))
