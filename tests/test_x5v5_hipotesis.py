"""
[X5V5-B1] Formato de una hipótesis de X5 v5 (scripts/X5V5_hipotesis.py): el revisor rechaza lo incompleto y lo que sale
de los límites del activo, el sello detecta una hipótesis cambiada después de correr y la guardia corta una política que
devuelve algo fuera de lo que declaró.

    conda run -n revenAI python -m pytest tests -q
"""

import copy
import dataclasses
import math
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

import X5V5_hipotesis as h  # noqa: E402
import X5V5_motor as m  # noqa: E402
from test_x5v5_reloj import plana  # noqa: E402
from test_x5v5_motor import params  # noqa: E402

DECLARACION = {
    'id': 'H000',
    'activo': 'BTCUSD',
    'compara_con': None,
    'cambio': 'Referencia: grilla pareja con los parámetros de la demo.',
    'mecanismo': 'Con niveles repartidos parejo el precio siempre pasa cerca de alguno.',
    'comprobacion': 'Valor final y peor caída contra la cuenta de la demo.',
    'nivel_riesgo': 10,
    'reglas': {
        'n': {'regla': 'Siempre 180 niveles', 'inicial': 180, 'rango': (180, 180)},
        'a': {'regla': 'Siempre 3 USD', 'inicial': 3.0, 'rango': (3.0, 3.0)},
        'factor_b': {'regla': 'Siempre 0,5', 'inicial': 0.5, 'rango': (0.5, 0.5)},
        'perdida_max': {'regla': 'Siempre 250 USD', 'inicial': 250.0, 'rango': (250.0, 250.0)},
        'delta_h': {'regla': 'Cada 24 horas', 'inicial': 24.0, 'rango': (24.0, 24.0)},
        'd': {'regla': 'Grilla equidistante entre el mínimo y el máximo vistos', 'azar': False, 'semilla': None},
    },
}

POLITICA = '''
import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e):
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(HIPOTESIS['reglas']['n']['inicial'], e.minimo, e.maximo, oa=e.niveles_oa).niveles)
'''


# Con variantes o azar la política recibe también la combinación.
POLITICA_P = '''
import X5V5_niveles as niv
from X5V5_motor import Ajuste


def politica(e, p):
    if not e.actualiza or e.minimo is None:
        return None
    return Ajuste(niveles=niv.generar(p.n, e.minimo, e.maximo, oa=e.niveles_oa).niveles)
'''


def fuente(declaracion: dict, politica: str = POLITICA) -> str:
    return f'HIPOTESIS = {declaracion!r}\n{politica}'


@pytest.fixture
def carpeta(tmp_path):
    (tmp_path / 'BTCUSD').mkdir()
    return tmp_path


def escribir(carpeta: Path, id_='H000', declaracion=None, politica=POLITICA, activo='BTCUSD') -> Path:
    d = copy.deepcopy(DECLARACION if declaracion is None else declaracion)
    ruta = carpeta / activo / f'{id_}.py'
    ruta.write_text(fuente(d, politica), encoding='utf-8')
    return ruta


def variante(**cambios) -> dict:
    """La declaración válida con cambios. Una clave `a__rango` cambia `reglas['a']['rango']`; un valor `...` borra la clave."""
    d = copy.deepcopy(DECLARACION)
    for k, v in cambios.items():
        destino, clave = d, k
        if '__' in k:
            regla, clave = k.split('__')
            destino = d['reglas'][regla]
        if v is ...:
            del destino[clave]
        else:
            destino[clave] = v
    return d


def problemas(carpeta) -> list:
    return h.revisar('BTCUSD', 'H000', carpeta)


# ─── Una hipótesis completa ──────────────────────────────────────────────────────────────────────

def test_una_hipotesis_completa_pasa_y_se_carga(carpeta):
    escribir(carpeta)
    assert h.revisar('BTCUSD', 'H000', carpeta) == []
    c = h.cargar('BTCUSD', 'H000', carpeta)
    assert c.id == 'H000' and c.activo == 'BTCUSD' and callable(c.politica)
    assert c.declaracion['reglas']['a']['inicial'] == 3.0


@pytest.mark.parametrize('clave', ['id', 'activo', 'compara_con', 'cambio', 'mecanismo', 'comprobacion', 'nivel_riesgo',
                                   'reglas'])
def test_falta_una_clave_de_la_declaracion(carpeta, clave):
    escribir(carpeta, declaracion=variante(**{clave: ...}))
    assert any(f'falta `{clave}`' in p for p in problemas(carpeta))


@pytest.mark.parametrize('regla', ['n', 'a', 'factor_b', 'perdida_max', 'delta_h', 'd'])
def test_falta_una_regla(carpeta, regla):
    d = copy.deepcopy(DECLARACION)
    del d['reglas'][regla]
    escribir(carpeta, declaracion=d)
    assert any(f'reglas: falta `{regla}`' in p for p in problemas(carpeta))


@pytest.mark.parametrize('campo', ['regla', 'inicial', 'rango'])
def test_falta_un_campo_de_una_regla(carpeta, campo):
    escribir(carpeta, declaracion=variante(**{f'a__{campo}': ...}))
    assert any(f'reglas.a: falta `{campo}`' in p for p in problemas(carpeta))


def test_max_oa_no_se_elige(carpeta):
    d = variante()
    d['reglas']['max_oa'] = {'regla': 'Siempre 10', 'inicial': 10, 'rango': (10, 10)}
    escribir(carpeta, declaracion=d)
    assert any('`max_oa` no se elige' in p and 'cupo_oa' in p for p in problemas(carpeta))


def test_una_clave_que_no_existe(carpeta):
    d = variante()
    d['spread'] = 0
    escribir(carpeta, declaracion=d)
    assert any('clave desconocida `spread`' in p for p in problemas(carpeta))


@pytest.mark.parametrize('campo', ['cambio', 'mecanismo', 'comprobacion'])
@pytest.mark.parametrize('texto', ['', '   ', 'ok', None, 5])
def test_los_textos_no_pueden_ir_vacios(carpeta, campo, texto):
    escribir(carpeta, declaracion=variante(**{campo: texto}))
    assert any(p.startswith(campo) for p in problemas(carpeta))


def test_el_texto_de_una_regla_tampoco_puede_ir_vacio(carpeta):
    escribir(carpeta, declaracion=variante(delta_h__regla=''))
    assert any(p.startswith('reglas.delta_h.regla') for p in problemas(carpeta))


# ─── Límites del activo ──────────────────────────────────────────────────────────────────────────

def test_los_limites_son_pisos_de_validez_y_los_unicos_topes_son_factor_b_y_n():
    lim = h.limites_de('BTCUSD')
    assert lim.a == (3.0, math.inf)               # piso de la ficha (`a_minimo`): hasta dónde se le cree al motor
    assert lim.n == (2, 250) and lim.factor_b == (0.01, 1.0) and lim.perdida_max == (1.0, math.inf)   # topes: N y factor_B
    assert lim.delta_h == (1.0, math.inf) and lim.nivel_riesgo == 10


def test_a_nunca_baja_de_0_5_aunque_la_ficha_diga_menos(monkeypatch):
    """MT5 se satura de solicitudes con un `A` muy chico (Mauricio, 2026-12-22): el piso de 0,5 rige sobre `a_minimo`."""
    ficha = dataclasses.replace(h.activos.ficha_de('BTCUSD'), a_minimo=0.2)
    monkeypatch.setattr(h.activos, 'ficha_de', lambda activo: ficha)
    assert h.limites_de('BTCUSD').a == (0.5, math.inf)


@pytest.mark.parametrize('regla, rango, inicial', [
    ('a', (1.0, 1.0), 1.0),                 # bajo el `A` mínimo: el motor promete plata que no existe
    ('factor_b', (0.0, 0.5), 0.5),
    ('perdida_max', (0.0, 250.0), 250.0),
    ('delta_h', (0.5, 24.0), 24.0),         # menos de una hora
    ('n', (1, 180), 180),                   # una grilla necesita dos puntas
])
def test_un_rango_bajo_el_piso_del_activo_se_rechaza(carpeta, regla, rango, inicial):
    escribir(carpeta, declaracion=variante(**{f'{regla}__rango': rango, f'{regla}__inicial': inicial}))
    assert any(p.startswith(f'reglas.{regla}.rango') and 'piso de validez' in p for p in problemas(carpeta))


@pytest.mark.parametrize('rango, inicial', [((0.5, 1.4), 0.5), ((0.7, 2.0), 0.7), ((1.2, 4.0), 2.0)])
def test_factor_b_no_pasa_de_1(carpeta, rango, inicial):
    """`factor_B` es una proporción de `A` (Mauricio, 2026-12-24): con más de 1, `B` > `A` y el primer stop queda bajo el precio de compra."""
    escribir(carpeta, declaracion=variante(factor_b__rango=rango, factor_b__inicial=inicial))
    assert any(p.startswith('reglas.factor_b.rango') and 'tope de validez' in p for p in problemas(carpeta))


def test_una_opcion_de_factor_b_sobre_1_se_rechaza_aunque_el_rango_diga_otra_cosa(carpeta):
    escribir(carpeta, declaracion=variante(factor_b__rango=(0.5, 1.0), factor_b__inicial=0.5, factor_b__opciones=[0.5, 1.4]))
    assert any('factor_b.opciones' in p and 'fuera de su rango' in p for p in problemas(carpeta))


@pytest.mark.parametrize('rango, inicial', [((180, 251), 180), ((180, 300), 180), ((2, 720), 720), ((720, 720), 720)])
def test_n_no_pasa_de_250(carpeta, rango, inicial):
    """La cantidad de OE no pasa de 250 por activo (Mauricio, 2026-12-24: "máximo máximo N = 250")."""
    escribir(carpeta, declaracion=variante(n__rango=rango, n__inicial=inicial))
    assert any(p.startswith('reglas.n.rango') and 'tope de validez (250)' in p for p in problemas(carpeta))


def test_una_opcion_de_n_sobre_250_se_rechaza_aunque_el_rango_diga_otra_cosa(carpeta):
    escribir(carpeta, declaracion=variante(n__rango=(100, 250), n__inicial=180, n__opciones=[180, 300]))
    assert any('n.opciones' in p and 'fuera de su rango' in p for p in problemas(carpeta))


def test_n_igual_a_250_si_se_acepta(carpeta):
    escribir(carpeta, declaracion=variante(n__rango=(100, 250), n__inicial=250))
    assert problemas(carpeta) == []


def test_factor_b_igual_a_1_si_se_acepta(carpeta):
    """Con 1, `B` = `A`: el primer stop queda justo en el precio de compra."""
    escribir(carpeta, declaracion=variante(factor_b__rango=(0.5, 1.0), factor_b__inicial=1.0))
    assert problemas(carpeta) == []


@pytest.mark.parametrize('regla, rango, inicial', [
    ('a', (3.0, 25.0), 3.0),                # sobre el viejo máximo del sampleo (20)
    ('factor_b', (0.1, 0.9), 0.5),          # bajo 0,2 y sobre 0,7, los viejos bordes
    ('perdida_max', (100.0, 500.0), 250.0),
    ('n', (30, 250), 180),                  # hasta el tope de N
])
def test_no_hay_maximos_ni_los_viejos_minimos_del_sampleo(carpeta, regla, rango, inicial):
    """Si la mejor cae en el borde de lo probado, la siguiente hipótesis tiene que poder pasarlo (2026-12-22, Mauricio)."""
    escribir(carpeta, declaracion=variante(**{f'{regla}__rango': rango, f'{regla}__inicial': inicial}))
    assert problemas(carpeta) == []


def test_delta_no_tiene_tope_pero_si_minimo(carpeta):
    escribir(carpeta, declaracion=variante(delta_h__rango=(24.0, 24.0 * 30), delta_h__inicial=168.0))
    assert problemas(carpeta) == []


def test_el_valor_inicial_debe_estar_en_su_rango(carpeta):
    escribir(carpeta, declaracion=variante(a__rango=(3.0, 5.0), a__inicial=8.0))
    assert any('reglas.a.inicial' in p and 'fuera de su rango' in p for p in problemas(carpeta))


@pytest.mark.parametrize('rango', [(5.0, 3.0), (3.0,), '3 a 5', (3.0, None), (3.0, True)])
def test_un_rango_mal_formado(carpeta, rango):
    escribir(carpeta, declaracion=variante(a__rango=rango))
    assert any(p.startswith('reglas.a.rango') for p in problemas(carpeta))


def test_la_cantidad_de_niveles_es_entera(carpeta):
    escribir(carpeta, declaracion=variante(n__rango=(100.5, 180), n__inicial=150))
    assert any('reglas.n.rango' in p and 'entero' in p for p in problemas(carpeta))


@pytest.mark.parametrize('nivel', [0, 14, 25, 100])
def test_el_nivel_de_riesgo_lo_elige_la_hipotesis(carpeta, nivel):
    escribir(carpeta, declaracion=variante(nivel_riesgo=nivel))
    assert problemas(carpeta) == []


@pytest.mark.parametrize('nivel', [-1, 101, 10.0, True, '10'])
def test_el_nivel_de_riesgo_es_un_entero_de_0_a_100(carpeta, nivel):
    escribir(carpeta, declaracion=variante(nivel_riesgo=nivel))
    assert any(p.startswith('nivel_riesgo') for p in problemas(carpeta))


def test_con_azar_hace_falta_semilla(carpeta):
    escribir(carpeta, declaracion=variante(d__azar=True))
    assert any('reglas.d.semilla' in p for p in problemas(carpeta))
    escribir(carpeta, declaracion=variante(d__azar=True, d__semilla=7, d__semillas=3), politica=POLITICA_P)
    assert problemas(carpeta) == []


# ─── Identidad y comparación ─────────────────────────────────────────────────────────────────────

def test_el_id_y_el_activo_son_los_del_archivo(carpeta):
    escribir(carpeta, declaracion=variante(id='H001', activo='ETHUSD'))
    p = problemas(carpeta)
    assert any(x.startswith('id:') for x in p) and any(x.startswith('activo:') for x in p)


def test_un_id_que_no_es_h_y_tres_digitos(carpeta):
    assert h.revisar('BTCUSD', 'hipotesis1', carpeta)[0].startswith("id 'hipotesis1'")


def test_el_archivo_tiene_que_existir(carpeta):
    assert 'no existe' in h.revisar('BTCUSD', 'H007', carpeta)[0]


def test_h000_no_se_compara_con_nada_y_las_demas_con_una_anterior_que_exista(carpeta):
    escribir(carpeta, declaracion=variante(compara_con='H001'))
    assert any(p.startswith('compara_con') for p in problemas(carpeta))

    escribir(carpeta)
    escribir(carpeta, 'H001', variante(id='H001', compara_con=None))
    assert any(p.startswith('compara_con') for p in h.revisar('BTCUSD', 'H001', carpeta))
    for malo in ('H001', 'H002', 'H009', 'H0', 5):
        escribir(carpeta, 'H001', variante(id='H001', compara_con=malo))
        assert any(p.startswith('compara_con') for p in h.revisar('BTCUSD', 'H001', carpeta)), malo
    escribir(carpeta, 'H001', variante(id='H001', compara_con='H000'))
    assert h.revisar('BTCUSD', 'H001', carpeta) == []


# ─── El archivo mismo ────────────────────────────────────────────────────────────────────────────

def test_sin_politica(carpeta):
    escribir(carpeta, politica='')
    assert any('falta la función `politica(estado)`' in p for p in problemas(carpeta))


@pytest.mark.parametrize('firma', ['def politica():\n    return None', 'def politica(e, p, otro):\n    return None'])
def test_la_politica_recibe_el_estado_y_a_lo_mas_la_combinacion(carpeta, firma):
    escribir(carpeta, politica=firma)
    assert any('el estado (un argumento) o el estado y la combinación (dos)' in p for p in problemas(carpeta))


def test_sin_declaracion(carpeta):
    (carpeta / 'BTCUSD' / 'H000.py').write_text(POLITICA, encoding='utf-8')
    assert any('falta `HIPOTESIS`' in p for p in problemas(carpeta))


def test_un_archivo_que_no_se_puede_ejecutar_se_informa_sin_romper(carpeta):
    (carpeta / 'BTCUSD' / 'H000.py').write_text('HIPOTESIS = {', encoding='utf-8')
    p = problemas(carpeta)
    assert len(p) == 1 and p[0].startswith('no se pudo ejecutar el archivo: SyntaxError')


def test_cargar_con_problemas_los_lleva_todos(carpeta):
    escribir(carpeta, declaracion=variante(cambio='', a__rango=(1.0, 1.0), a__inicial=1.0))
    with pytest.raises(h.HipotesisInvalida) as e:
        h.cargar('BTCUSD', 'H000', carpeta)
    assert len(e.value.problemas) == 2


def test_un_activo_sin_ficha_falla_con_un_mensaje_claro(carpeta):
    (carpeta / 'ZZZ').mkdir()
    (carpeta / 'ZZZ' / 'H000.py').write_text(fuente(variante(activo='ZZZ')), encoding='utf-8')
    with pytest.raises(KeyError, match='ZZZ no tiene ficha'):
        h.revisar('ZZZ', 'H000', carpeta)


# ─── Huella y sello ──────────────────────────────────────────────────────────────────────────────

def test_sin_sello_la_hipotesis_se_puede_corregir_antes_de_correr(carpeta):
    escribir(carpeta)
    escribir(carpeta, declaracion=variante(cambio='Referencia con otro texto igual de largo.'))
    assert h.revisar('BTCUSD', 'H000', carpeta) == []


def test_una_hipotesis_cambiada_despues_de_sellar_se_detecta_por_su_huella(carpeta):
    ruta = escribir(carpeta)
    sello = h.sellar('BTCUSD', 'H000', carpeta)
    assert sello['huella'] == h.cargar('BTCUSD', 'H000', carpeta).huella
    assert h.revisar('BTCUSD', 'H000', carpeta) == []

    ruta.write_text(ruta.read_text(encoding='utf-8').replace('Referencia:', 'Otra cosa:'), encoding='utf-8')
    p = h.revisar('BTCUSD', 'H000', carpeta)
    assert len(p) == 1 and 'cambió después de sellarla' in p[0]
    with pytest.raises(h.HipotesisInvalida):
        h.sellar('BTCUSD', 'H000', carpeta)
    assert h.leer_sellos('BTCUSD', carpeta)['H000']['huella'] == sello['huella']   # el sello no se pisa


def test_un_cambio_del_mismo_largo_en_el_mismo_segundo_tambien_se_detecta(carpeta):
    ruta = escribir(carpeta)
    h.sellar('BTCUSD', 'H000', carpeta)
    ruta.write_text(ruta.read_text(encoding='utf-8').replace('250.0', '260.0'), encoding='utf-8')   # mismo tamaño
    assert any('cambió después de sellarla' in p for p in h.revisar('BTCUSD', 'H000', carpeta))


def test_sellar_dos_veces_la_misma_no_cambia_el_sello(carpeta):
    escribir(carpeta)
    a = h.sellar('BTCUSD', 'H000', carpeta)
    assert h.sellar('BTCUSD', 'H000', carpeta) == a


def test_el_fin_de_linea_no_cambia_la_huella(carpeta):
    ruta = escribir(carpeta)
    antes = h.cargar('BTCUSD', 'H000', carpeta).huella
    ruta.write_bytes(ruta.read_bytes().replace(b'\n', b'\r\n'))
    assert h.cargar('BTCUSD', 'H000', carpeta).huella == antes


def test_no_se_sella_una_hipotesis_que_no_pasa_la_revision(carpeta):
    escribir(carpeta, declaracion=variante(mecanismo=''))
    with pytest.raises(h.HipotesisInvalida):
        h.sellar('BTCUSD', 'H000', carpeta)
    assert h.leer_sellos('BTCUSD', carpeta) == {}


def test_cada_hipotesis_tiene_su_sello(carpeta):
    escribir(carpeta)
    escribir(carpeta, 'H001', variante(id='H001', compara_con='H000', delta_h__inicial=168.0,
                                      delta_h__rango=(168.0, 168.0)))
    h.sellar('BTCUSD', 'H000', carpeta)
    h.sellar('BTCUSD', 'H001', carpeta)
    sellos = h.leer_sellos('BTCUSD', carpeta)
    assert set(sellos) == {'H000', 'H001'} and sellos['H000']['huella'] != sellos['H001']['huella']


# ─── Guardia ─────────────────────────────────────────────────────────────────────────────────────

def estado(**kw):
    base = dict(ts=pd.Timestamp('2026-01-02'), precio=100.0, minimo=90.0, maximo=110.0, valor=3000.0, balance=3000.0,
                valor_maximo=3000.0, drawdown=0.0, n_oa=0, n_oe=0, niveles=(), a=3.0, factor_b=0.5, perdida_max=250.0)
    return m.Estado(**{**base, **kw})


def vigilada(ajuste, declaracion=None):
    return h.vigilar(lambda e: ajuste, declaracion or DECLARACION)


NIVELES_OK = [90.0 + i for i in range(0, 20)]


def declaracion_con(**cambios):
    d = variante(**cambios)
    d['reglas']['n']['rango'] = (1, 180)
    return d


def test_la_guardia_deja_pasar_none_y_lo_que_esta_dentro_de_lo_declarado():
    d = declaracion_con(a__rango=(3.0, 8.0), perdida_max__rango=(200.0, 300.0))
    assert vigilada(None, d)(estado()) is None
    ajuste = m.Ajuste(niveles=NIVELES_OK, a=5.0, factor_b=0.5, perdida_max=300.0, delta_h=24.0)
    assert vigilada(ajuste, d)(estado()) is ajuste


@pytest.mark.parametrize('campo, valor', [('a', 2.0), ('a', 4.0), ('factor_b', 0.6), ('perdida_max', 100.0), ('delta_h', 12.0),
                                          ('a', float('nan'))])
def test_la_guardia_corta_un_parametro_fuera_de_su_rango(campo, valor):
    with pytest.raises(h.FueraDeLimites, match=campo):
        vigilada(m.Ajuste(**{campo: valor}))(estado())


def test_el_borde_del_rango_vale_con_error_de_redondeo():
    d = declaracion_con(factor_b__rango=(0.2, 0.7), factor_b__inicial=0.5)
    vigilada(m.Ajuste(factor_b=0.7000000000001), d)(estado())
    vigilada(m.Ajuste(factor_b=0.2), d)(estado())


@pytest.mark.parametrize('niveles, mensaje', [
    ([80.0] + NIVELES_OK, 'fuera del mínimo y máximo vistos'),    # bajo el mínimo conocido
    (NIVELES_OK + [150.0], 'fuera del mínimo y máximo vistos'),   # sobre el máximo conocido
    ([], 'fuera de su rango declarado'),
    ([95.0, float('nan')], 'no finitos'),
])
def test_la_guardia_corta_niveles_fuera_de_lo_conocido_o_en_cantidad_equivocada(niveles, mensaje):
    d = variante()
    d['reglas']['n']['rango'] = (1, 25)
    with pytest.raises(h.FueraDeLimites, match=mensaje):
        vigilada(m.Ajuste(niveles=niveles), d)(estado())


def test_la_guardia_corta_mas_niveles_que_n():
    d = variante()
    d['reglas']['n']['rango'] = (1, 5)
    with pytest.raises(h.FueraDeLimites, match='fuera de su rango declarado'):
        vigilada(m.Ajuste(niveles=NIVELES_OK), d)(estado())


def test_la_guardia_acepta_menos_niveles_si_el_rango_visto_no_tiene_mas_precios():
    # Una acción en su primera hora: de 100,00 a 100,27 solo hay 28 precios distintos y n pide 180.
    d = variante()
    d['reglas']['n']['rango'] = (180, 180)
    angosto = estado(minimo=100.0, maximo=100.27, precio=100.1)
    todos = [round(100.0 + 0.01 * i, 2) for i in range(28)]
    ajuste = m.Ajuste(niveles=todos)
    assert vigilada(ajuste, d)(angosto) is ajuste
    with pytest.raises(h.FueraDeLimites, match='fuera de su rango declarado'):
        vigilada(m.Ajuste(niveles=todos[:20]), d)(angosto)   # caben 28 y dio 20: eso sí es un error
    with pytest.raises(h.FueraDeLimites, match='fuera de su rango declarado'):
        vigilada(m.Ajuste(niveles=todos[:20]), d)(estado())  # rango ancho: 180 sí caben


def test_la_guardia_no_deja_dar_niveles_sin_historia():
    with pytest.raises(h.FueraDeLimites, match='sin historia'):
        vigilada(m.Ajuste(niveles=[100.0]), declaracion_con())(estado(minimo=None, maximo=None, precio=None))


# ─── Sobre el motor ──────────────────────────────────────────────────────────────────────────────

def test_una_hipotesis_valida_corre_en_el_motor_con_la_guardia(carpeta):
    d = variante(n__inicial=40, n__rango=(40, 40))
    escribir(carpeta, declaracion=d)
    c = h.cargar('BTCUSD', 'H000', carpeta)
    sim = m.Motor([], params(), None, h.vigilar(c.politica, c.declaracion), reloj=m.Reloj(24.0))
    for n in range(50):
        plana(sim, n)
    horas = [(a['ts_efectiva'] - sim.actualizaciones[0]['ts_efectiva']) / pd.Timedelta(hours=1) for a in sim.actualizaciones]
    assert horas == [0, 24, 48]    # la hora 0 no tiene historia (la política deja None) y el reloj espera a la 1
    assert sim.actualizaciones[0]['cambio'] and sim.actualizaciones[0]['niveles'] == 40


# ─── Variantes: `[X5V5-B5]` ──────────────────────────────────────────────────────────────────────

def con_opciones(**opciones) -> dict:
    """La declaración válida con `opciones` en las decisiones dadas (la primera es `inicial`; el rango las cubre)."""
    d = copy.deepcopy(DECLARACION)
    for k, ops in opciones.items():
        d['reglas'][k]['opciones'] = list(ops)
        d['reglas'][k]['inicial'] = ops[0]
        d['reglas'][k]['rango'] = (min(ops), max(ops))
    return d


def test_h000_es_una_sola_corrida_y_el_plan_la_reproduce():
    plan = h.plan_de(DECLARACION)
    assert len(plan) == 1 and h.n_combinaciones(DECLARACION) == 1 and h.semillas_por_combinacion(DECLARACION) == 1
    assert plan[0].valores == h.Combinacion(180, 3.0, 0.5, 250.0, 24.0, None, None)
    assert (plan[0].indice, plan[0].combinacion, plan[0].j) == (0, 0, 0)


def test_las_combinaciones_son_el_producto_de_las_opciones_y_sin_azar_corren_una_vez():
    d = con_opciones(a=(3.0, 4.0), perdida_max=(200.0, 250.0, 300.0))
    plan = h.plan_de(d)
    assert h.n_combinaciones(d) == 6 and h.semillas_por_combinacion(d) == 1 and len(plan) == 6
    assert {(c.valores.a, c.valores.perdida_max) for c in plan} == {(a, p) for a in (3.0, 4.0) for p in (200.0, 250.0, 300.0)}
    assert [c.indice for c in plan] == list(range(6)) and [c.combinacion for c in plan] == list(range(6))
    assert all(c.valores.semilla is None for c in plan)


@pytest.mark.parametrize('combinaciones, semillas', [(1, 3), (1, 5000), (6, 20), (12, 416), (500, 10)])
def test_con_azar_las_semillas_las_elige_la_hipotesis(combinaciones, semillas):
    d = copy.deepcopy(DECLARACION)
    d['reglas']['d'].update(azar=True, semilla=100, semillas=semillas)
    d['reglas']['d']['opciones'] = [f'forma{i}' for i in range(combinaciones)]
    assert h.n_combinaciones(d) == combinaciones and h.semillas_por_combinacion(d) == semillas
    assert len(h.plan_de(d)) == combinaciones * semillas <= 5000


def test_profundidad_y_amplitud_son_dos_formas_de_repartir_las_corridas(carpeta):
    profunda = variante(d__azar=True, d__semilla=1, d__semillas=40)           # 1 combinación x 40 semillas
    escribir(carpeta, declaracion=profunda, politica=POLITICA_P)
    assert problemas(carpeta) == [] and len(h.plan_de(profunda)) == 40
    ancha = con_opciones(a=(3.0, 4.0, 5.0, 6.0), perdida_max=(200.0, 250.0, 300.0))  # 12 combinaciones x 2 semillas
    ancha['reglas']['d'].update(azar=True, semilla=1, semillas=2)
    escribir(carpeta, declaracion=ancha, politica=POLITICA_P)
    assert problemas(carpeta) == [] and len(h.plan_de(ancha)) == 24


def test_con_azar_hay_que_elegir_las_semillas_y_sin_azar_no_se_piden(carpeta):
    escribir(carpeta, declaracion=variante(d__azar=True, d__semilla=7), politica=POLITICA_P)
    assert any('reglas.d.semillas' in p and 'elegir' in p for p in problemas(carpeta))
    escribir(carpeta, declaracion=variante(d__semillas=5))
    assert any('reglas.d.semillas' in p and 'quita' in p for p in problemas(carpeta))
    escribir(carpeta, declaracion=variante(d__semillas=1))
    assert problemas(carpeta) == []


@pytest.mark.parametrize('semillas', [0, -3, 2.5, True, '10'])
def test_las_semillas_son_un_entero_desde_1(carpeta, semillas):
    escribir(carpeta, declaracion=variante(d__azar=True, d__semilla=7, d__semillas=semillas), politica=POLITICA_P)
    assert any('reglas.d.semillas' in p for p in problemas(carpeta))


def test_combinaciones_por_semillas_no_pasan_de_5000(carpeta):
    d = con_opciones(a=(3.0, 4.0))
    d['reglas']['d'].update(azar=True, semilla=1, semillas=2501)
    escribir(carpeta, declaracion=d, politica=POLITICA_P)
    assert any('2 combinaciones x 2501 semillas = 5002 corridas' in p and 'máximo es 5000' in p for p in problemas(carpeta))
    d['reglas']['d']['semillas'] = 2500
    escribir(carpeta, declaracion=d, politica=POLITICA_P)
    assert problemas(carpeta) == []


def test_las_semillas_son_la_base_mas_su_numero_y_cada_combinacion_repite_las_mismas():
    d = con_opciones(a=(3.0, 4.0, 5.0))
    d['reglas']['d'].update(azar=True, semilla=10, semillas=7)
    plan = h.plan_de(d)
    assert len(plan) == 3 * 7
    primera = [c.valores.semilla for c in plan if c.combinacion == 0]
    assert primera == list(range(10, 17))
    assert [c.valores.semilla for c in plan if c.combinacion == 2] == primera
    assert [c.j for c in plan if c.combinacion == 1] == list(range(7))


def test_una_hipotesis_con_opciones_pasa_y_cuenta_sus_corridas(carpeta):
    escribir(carpeta, declaracion=con_opciones(a=(3.0, 4.0, 5.0), factor_b=(0.3, 0.5)), politica=POLITICA_P)
    assert problemas(carpeta) == []
    c = h.cargar('BTCUSD', 'H000', carpeta)
    assert c.recibe_combinacion and len(h.plan_de(c.declaracion)) == 6


def test_con_variantes_la_politica_tiene_que_recibir_la_combinacion(carpeta):
    escribir(carpeta, declaracion=con_opciones(a=(3.0, 4.0)))   # POLITICA de un solo argumento
    assert any('2 corridas' in p and 'politica(e, p)' in p for p in problemas(carpeta))


def test_con_azar_y_una_sola_combinacion_tambien_son_muchas_corridas(carpeta):
    escribir(carpeta, declaracion=variante(d__azar=True, d__semilla=7, d__semillas=20))
    assert any('20 corridas' in p for p in problemas(carpeta))


def test_5000_combinaciones_pasan_y_5005_se_rechazan(carpeta):
    d = con_opciones(a=(3.0, 4.0, 5.0, 6.0, 7.0))      # 5
    d['reglas']['d']['opciones'] = [f'f{i}' for i in range(1001)]   # 5 x 1001 = 5005
    escribir(carpeta, declaracion=d, politica=POLITICA_P)
    assert any('5005 combinaciones x 1 semillas = 5005 corridas' in p and 'máximo es 5000' in p for p in problemas(carpeta))
    d['reglas']['d']['opciones'] = [f'f{i}' for i in range(1000)]   # 5000
    escribir(carpeta, declaracion=d, politica=POLITICA_P)
    assert problemas(carpeta) == []


# ─── Mínimo de 2.000 backtestings y tope de 2 horas (`[X5V5-R4]`) ──────────────────────────────────

@pytest.fixture
def con_rango(monkeypatch):
    monkeypatch.setattr(h, 'EXIGIR_RANGO_CORRIDAS', True)


def hipotesis_de(corridas: int) -> dict:
    """Una hipótesis de BTCUSD con esa cantidad de combinaciones, sin azar."""
    d = con_opciones(a=(3.0, 4.0))
    d['reglas']['d']['opciones'] = [f'f{i}' for i in range(corridas // 2)]
    return d


def test_el_rango_de_corridas_sale_del_tiempo_de_cada_activo():
    assert h.rango_corridas('BTCUSD') == (1392, 1392) and h.rango_corridas('ETHUSD') == (1224, 1224)
    assert h.rango_corridas('NVDA') == (2000, 5000) and h.rango_corridas('MSFT') == (2000, 5000)
    assert h.rango_corridas('ANT') == (2000, 5000)
    assert h.rango_corridas('SIN_MEDIR') == (1224, 1224)   # un activo sin medir usa el más lento
    assert round(h.horas_estimadas('ETHUSD', 500), 2) == 0.83


@pytest.mark.parametrize('activo', ['BTCUSD', 'ETHUSD', 'NVDA', 'MSFT', 'ANT', 'SIN_MEDIR'])
def test_el_plazo_para_lanzar_deja_correr_todo_lo_que_cabe_en_2_horas(activo):
    """`[X5V5-R5]`: una hipótesis del tamaño máximo lanza su última ronda antes del plazo; el tope solo corta a una más lenta
    de lo medido."""
    seg = h.activos.seg_backtesting(activo)
    rondas = math.ceil(h.corridas_que_caben(activo) / h.PROCESOS)
    assert (rondas - 1) * seg <= h.segundos_para_lanzar(activo) < rondas * seg
    assert h.segundos_para_lanzar('BTCUSD') == 7200 - 82


def test_una_hipotesis_nueva_corre_al_menos_el_minimo_de_backtestings(carpeta, con_rango):
    escribir(carpeta, declaracion=hipotesis_de(12), politica=POLITICA_P)
    assert any('12 corridas; el mínimo es 1392 (bajado de 2000' in p and 'amplitud' in p and 'profundidad' in p for p in problemas(carpeta))
    escribir(carpeta, declaracion=hipotesis_de(1392), politica=POLITICA_P)
    assert problemas(carpeta) == []


def test_en_profundidad_tambien_cuentan_las_semillas(carpeta, con_rango):
    d = variante(d__azar=True, d__semilla=1, d__semillas=1392)   # 1 combinación x 1392 semillas
    escribir(carpeta, declaracion=d, politica=POLITICA_P)
    assert problemas(carpeta) == []


def test_pasar_de_lo_que_cabe_en_2_horas_se_rechaza(carpeta, con_rango):
    escribir(carpeta, declaracion=hipotesis_de(1394), politica=POLITICA_P)   # caben 1.392
    assert any('1394 corridas tardarían unas 2.0 horas' in p and 'máximo es 1392' in p for p in problemas(carpeta))
    escribir(carpeta, declaracion=hipotesis_de(1392), politica=POLITICA_P)
    assert problemas(carpeta) == []


def test_si_el_minimo_no_cabe_en_2_horas_el_minimo_baja_a_los_que_caben(carpeta, con_rango, monkeypatch):
    monkeypatch.setitem(h.activos.SEG_BACKTESTING, 'BTCUSD', 1800.0)   # media hora cada una: caben (4 - 1) x 8 = 24
    assert h.rango_corridas('BTCUSD') == (24, 24)
    escribir(carpeta, declaracion=hipotesis_de(12), politica=POLITICA_P)
    assert any('12 corridas; el mínimo es 24 (bajado de 2000' in p for p in problemas(carpeta))
    escribir(carpeta, declaracion=hipotesis_de(24), politica=POLITICA_P)
    assert problemas(carpeta) == []


def test_una_hipotesis_ya_sellada_no_tiene_que_cumplir_el_minimo(carpeta, monkeypatch):
    escribir(carpeta, declaracion=hipotesis_de(12), politica=POLITICA_P)
    h.sellar('BTCUSD', 'H000', carpeta)
    monkeypatch.setattr(h, 'EXIGIR_RANGO_CORRIDAS', True)
    assert problemas(carpeta) == []


@pytest.mark.parametrize('cambio, texto', [
    ({'a__opciones': []}, 'lista no vacía'),
    ({'a__opciones': 3.0}, 'lista no vacía'),
    ({'a__opciones': [3.0, 'x']}, 'lista no vacía'),
    ({'a__opciones': [3.0, 3.0], 'a__rango': (3.0, 3.0)}, 'repetidas'),
    ({'a__opciones': [4.0, 5.0], 'a__rango': (3.0, 5.0)}, '`inicial` (3.0) debe ser una de las opciones'),
    ({'a__opciones': [3.0, 9.0], 'a__rango': (3.0, 5.0)}, 'la opción 9.0 está fuera de su rango'),
    ({'n__opciones': [180, 150.5], 'n__rango': (150, 180)}, 'entero'),
])
def test_opciones_mal_formadas_se_rechazan(carpeta, cambio, texto):
    escribir(carpeta, declaracion=variante(**cambio), politica=POLITICA_P)
    assert any(texto in p for p in problemas(carpeta)), problemas(carpeta)


def test_una_opcion_bajo_el_piso_del_activo_se_rechaza_por_su_rango(carpeta):
    escribir(carpeta, declaracion=con_opciones(a=(1.0, 5.0)), politica=POLITICA_P)
    assert any('reglas.a.rango' in p and 'piso de validez' in p for p in problemas(carpeta))


@pytest.mark.parametrize('opciones', [[], 'uniforme', ['uniforme', ''], ['uniforme', 'uniforme']])
def test_las_opciones_de_d_son_nombres(carpeta, opciones):
    d = variante()
    d['reglas']['d']['opciones'] = opciones
    escribir(carpeta, declaracion=d, politica=POLITICA_P)
    assert any('reglas.d.opciones' in p for p in problemas(carpeta))


def test_fijar_deja_el_valor_de_la_corrida_como_inicial_sin_tocar_el_rango_ni_la_original():
    d = con_opciones(a=(3.0, 4.0, 5.0))
    d['reglas']['d']['opciones'] = ['uniforme', 'normal']
    original = copy.deepcopy(d)
    corrida = h.plan_de(d)[5]    # a = 5.0, d = 'normal'
    f = h.fijar(d, corrida.valores)
    assert f['reglas']['a']['inicial'] == 5.0 and f['reglas']['a']['rango'] == (3.0, 5.0)
    assert 'opciones' not in f['reglas']['a'] and 'opciones' not in f['reglas']['d']
    assert d == original


def test_la_politica_de_una_corrida_recibe_su_combinacion(carpeta):
    escribir(carpeta, declaracion=con_opciones(n=(150, 180)), politica=POLITICA_P)
    c = h.cargar('BTCUSD', 'H000', carpeta)
    corrida = h.plan_de(c.declaracion)[1]
    vistas = []
    c2 = h.Cargada(**{**c.__dict__, 'politica': lambda e, p: vistas.append(p)})
    h.politica_de(c2, corrida.valores)('estado')
    assert vistas == [corrida.valores] and vistas[0].n == 180


def test_la_politica_de_un_argumento_se_llama_solo_con_el_estado(carpeta):
    escribir(carpeta)
    c = h.cargar('BTCUSD', 'H000', carpeta)
    assert not c.recibe_combinacion
    assert h.politica_de(c, h.plan_de(c.declaracion)[0].valores) is c.politica


def test_una_hipotesis_nueva_exige_el_reparto_escrito(monkeypatch):
    problemas = []
    h._revisar_reparto(None, problemas)
    h._revisar_reparto('x' * h.MIN_REPARTO, problemas)
    assert len(problemas) == 1 and 'reglas.d.reparto' in problemas[0]
