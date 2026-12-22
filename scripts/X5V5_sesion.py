"""
Sesión regular de un activo que no opera 24/7 (`[X5V5-F2]`).

Las velas H1 de `Data/` están en UTC, no en hora del servidor del bróker: en TSLA el volumen salta a las 13:00 en
verano y a las 14:00 en invierno, que es la apertura de Nueva York (9:30, o sea 13:30 y 14:30 UTC) vista desde la vela
que la contiene. Antes de eso el bróker entrega velas de pre-market (en TSLA desde las 6:00 de Nueva York, con 10 a 20
veces menos volumen y el doble de spread) y desde el 2026-12-07 también de noche. En la demo todas las compras de
TSLA fueron dentro de la sesión regular y X1 solo puede cerrar posiciones fuera de ella (`market_status.py`).

Aquí está el horario de esa sesión y las dos preguntas que el motor necesita: qué velas la tocan y cuál es la de
apertura de cada día. El horario sale de la ficha del activo, sin importar `market_status.py` (necesita MetaTrader5).
"""

from typing import Mapping

import numpy as np
import pandas as pd

SESION_USA = {'zona': 'America/New_York', 'abre': '09:30', 'cierra': '16:00'}


def _minutos(hhmm: str) -> int:
    hora, minuto = hhmm.split(':')
    return int(hora) * 60 + int(minuto)


def _local(indice: pd.DatetimeIndex, sesion: Mapping) -> pd.DatetimeIndex:
    return indice.tz_localize('UTC').tz_convert(sesion['zona'])


def en_sesion(indice: pd.DatetimeIndex, sesion: Mapping) -> np.ndarray:
    """Máscara de las velas H1 que tocan la sesión regular: terminan después de la apertura y parten antes del cierre.
    La vela de las 13:00 UTC en verano mezcla media hora de pre-market con media hora de sesión y cuenta como sesión."""
    local = _local(indice, sesion)
    inicio = (local.hour * 60 + local.minute).to_numpy()
    return (inicio + 60 > _minutos(sesion['abre'])) & (inicio < _minutos(sesion['cierra']))


def aperturas(indice: pd.DatetimeIndex, sesion: Mapping) -> frozenset:
    """La primera vela de la sesión regular de cada día de Nueva York. Un fin de semana o un feriado no tiene velas
    de sesión y por eso no tiene apertura; el cambio de hora lo resuelve la zona horaria."""
    en = en_sesion(indice, sesion)
    regulares = pd.Series(indice[en])
    dias = np.asarray(_local(indice[en], sesion).date)
    return frozenset(regulares.groupby(dias).min())
