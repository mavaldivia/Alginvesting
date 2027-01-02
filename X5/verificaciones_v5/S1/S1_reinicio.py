"""Lo que hace X1 al partir: niveles de la corrida simulada (con sus OA) contra los que saldrían con las OA reales (ninguna), a la misma hora de la última regeneración."""
import os,sys; os.environ['VECLIB_MAXIMUM_THREADS']='1'; sys.dont_write_bytecode=True
from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
import json; from dataclasses import replace
import X5V5_exportar as exp, X5V5_correr as corr, config as gc
for a in sys.argv[1:]:
    e,c,v=exp.cargar(a); datos=corr._cargar(a,e['inicio']); sim,p,_=corr._armar(c,v,datos)
    o=sim.politica; ult={}
    def pol(x):
        y=o(x)
        if y is not None and y.niveles is not None and x.actualiza: ult.update(x=x,y=y)
        return y
    sim.politica=pol; sim.correr(datos[0]); x=ult['x']
    import reglas_ordenes as rg
    A=rg.normalizar_soportes(ult['y'].niveles); y0=o(replace(x,niveles_oa=(),n_oa=0,valor=3600.,balance=3600.,drawdown=0.,valor_maximo=3600.))
    B=rg.normalizar_soportes(y0.niveles) if y0 and y0.niveles else []
    px=float(datos[0].Close.iloc[-1]); oa=set(x.niveles_oa)
    print(json.dumps(dict(activo=a,regen=str(x.ts),precio=px,n=len(A),oa_sim=len(oa),niveles_que_son_oa_sim=len(oa&set(A)),bajo_precio=sum(s<px for s in A),sin_oa_n=len(B),sin_oa_bajo=sum(s<px for s in B),en_comun=len(set(A)&set(B)),valor_sim=round(x.valor))),flush=True)
