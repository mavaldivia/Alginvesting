"""
[X5V5-B1] Formato de una hipótesis de X5 v5 (scripts/X5V5_hipotesis.py): el revisor rechaza lo incompleto y lo que sale
de los límites del activo, el sello detecta una hipótesis cambiada después de correr y la guardia corta una política que
devuelve algo fuera de lo que declaró.

    conda run -n revenAI python -m pytest tests -q
"""

import copy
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

def test_los_limites_de_btcusd_salen_de_la_ficha_y_del_sampleo():
    lim = h.limites_de('BTCUSD')
    assert lim.a == (3.0, 20.0)                  # piso de la ficha (`a_minimo`), no el 1 del sampleo
    assert lim.n == (40, 180) and lim.factor_b == (0.2, 0.7) and lim.perdida_max == (150.0, 400.0)
    assert lim.delta_h[0] == 1.0 and lim.nivel_riesgo == 10


@pytest.mark.parametrize('regla, rango, inicial', [
    ('a', (1.0, 1.0), 1.0),                 # bajo el `A` mínimo: el motor promete plata que no existe
    ('a', (3.0, 25.0), 3.0),                # sobre el máximo del sampleo
    ('factor_b', (0.1, 0.5), 0.5),
    ('factor_b', (0.5, 0.9), 0.5),
    ('perdida_max', (100.0, 250.0), 250.0),
    ('perdida_max', (250.0, 500.0), 250.0),
    ('delta_h', (0.5, 24.0), 24.0),         # menos de una hora
    ('n', (30, 180), 180),
    ('n', (180, 250), 180),
])
def test_un_rango_fuera_del_limite_del_activo_se_rechaza(carpeta, regla, rango, inicial):
    escribir(carpeta, declaracion=variante(**{f'{regla}__rango': rango, f'{regla}__inicial': inicial}))
    assert any(p.startswith(f'reglas.{regla}.rango') and 'límite del activo' in p for p in problemas(carpeta))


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


@pytest.mark.parametrize('nivel', [0, 14, 10.0, True, '10'])
def test_el_nivel_de_riesgo_es_el_de_la_ficha(carpeta, nivel):
    escribir(carpeta, declaracion=variante(nivel_riesgo=nivel))
    assert any(p.startswith('nivel_riesgo') for p in problemas(carpeta))


def test_con_azar_hace_falta_semilla(carpeta):
    escribir(carpeta, declaracion=variante(d__azar=True))
    assert any('reglas.d.semilla' in p for p in problemas(carpeta))
    escribir(carpeta, declaracion=variante(d__azar=True, d__semilla=7))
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


@pytest.mark.parametrize('firma', ['def politica():\n    return None', 'def politica(e, otro):\n    return None'])
def test_la_politica_recibe_solo_el_estado(carpeta, firma):
    escribir(carpeta, politica=firma)
    assert any('un solo argumento' in p for p in problemas(carpeta))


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
