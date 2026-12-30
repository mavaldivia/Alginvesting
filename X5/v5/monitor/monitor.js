// Monitor de loops X5 v5 ([X5V5-C13], docs/plans/x5v5_monitor.md).
// La página no calcula estados: le pide a /estado (scripts/X5V5_monitor.py) y pinta. Lo único propio es restar
// `termino - hora actual` cada segundo y dejar de hacerlo si el servidor deja de responder.
// Para las pruebas: ?fuente=URL cambia de dónde se lee el estado y ?ahora=ISO fija el reloj de la página.
'use strict';

const params = new URLSearchParams(location.search);
const FUENTE = params.get('fuente') || '/estado';
const AHORA_FIJO = params.get('ahora') ? Date.parse(params.get('ahora')) : null;
const reloj = () => (AHORA_FIJO !== null ? AHORA_FIJO : Date.now());
const SONDEO_MS = 2000;
const FALLOS_PARA_DESCONECTAR = 3;

// El anillo: orden de arriba hacia abajo desde BTCUSD (el del prototipo). Cada activo lleva su logo en `logos/{id}.svg`.
// Un activo nuevo entra agregándolo aquí y poniendo su logo: la geometría sale de ANILLO.length.
const ANILLO = [
  { id: 'BTCUSD' }, { id: 'TSLA' }, { id: 'MSFT' }, { id: 'GOOGL' },
  { id: 'NVDA' }, { id: 'AMZN' }, { id: 'ANT' }, { id: 'ETHUSD' },
];

const FASES = {
  iniciando: 'iniciando', formulando: 'definiendo hipótesis', corriendo: 'corriendo el backtesting',
  cerrando: 'análisis, panel y resumen', ciclo_listo: 'ciclo terminado, eligiendo el siguiente', terminado: 'loops detenidos',
};

const $ = (id) => document.getElementById(id);
const dos = (n) => String(n).padStart(2, '0');
const hhmm = (iso) => { const d = new Date(iso); return isNaN(d) ? '—' : `${dos(d.getHours())}:${dos(d.getMinutes())}`; };
const num = (n) => Number(n).toLocaleString('es-CL');
function dur(s) {
  s = Math.max(0, Math.round(s));
  if (s < 60) return `${s} s`;
  if (s < 3600) return `${Math.floor(s / 60)} m ${dos(s % 60)} s`;
  return `${Math.floor(s / 3600)} h ${dos(Math.floor((s % 3600) / 60))} m`;
}

// ---------------------------------------------------------------------------------------------------------------------
// Cilindro: n franjas, una por activo. Si falla no se cae el resto de la página.
// ---------------------------------------------------------------------------------------------------------------------
const ALTO_FRANJA = 150;
// Polígono regular de n lados con la franja como lado: ángulo entre franjas, apotema (hasta el centro de la franja) y radio exterior.
function geometria(n) {
  return { paso: 360 / n, radio: ALTO_FRANJA / (2 * Math.tan(Math.PI / n)), radioExt: ALTO_FRANJA / (2 * Math.sin(Math.PI / n)) };
}
// Pasos con signo desde la franja `actual` hasta la `i` por el camino más corto; con n par, un salto de n/2 pasos tiene dos
// caminos iguales y se va hacia abajo (positivo).
function camino(actual, i, n) {
  let d = (((i - actual) % n) + n) % n;
  if (d > n / 2) d -= n;
  return d;
}
const N = ANILLO.length;
const { paso: PASO, radio: RADIO, radioExt: RADIO_EXT } = geometria(N);
let franjas = [];
let pos = 0, destino = 0, girando = false, indiceActivo = -1;

function armarCilindro() {
  const cil = $('cilindro');
  $('escena').style.height = `${Math.ceil(2 * RADIO_EXT + 24)}px`;
  franjas = ANILLO.map((a, i) => {
    const f = document.createElement('div');
    f.className = 'faceta';
    f.style.transform = `rotateX(${-i * PASO}deg) translateZ(${RADIO}px)`;
    f.innerHTML = `<div class="insignia"><img src="logos/${a.id}.svg" alt="" draggable="false"></div>` +
      `<div class="nombre">${a.id}</div><div class="sombra"></div>`;
    // Sin su logo se queda con el ticker, para que la franja no quede vacía.
    f.querySelector('img').addEventListener('error', (ev) => {
      ev.target.replaceWith(Object.assign(document.createElement('span'), { className: 't', textContent: a.id }));
    });
    cil.appendChild(f);
    return f;
  });
  pintarCilindro(0);
}

function pintarCilindro(p) {
  $('cilindro').style.transform = `rotateX(${p * PASO}deg)`;
  franjas.forEach((f, i) => {
    let d = (((i - p) % N) + N) % N;
    if (d > N / 2) d -= N;
    const luz = Math.max(0, Math.cos(d * Math.PI * 2 / N));
    f.style.setProperty('--sombra', (0.72 * (1 - luz)).toFixed(3));
    f.classList.toggle('activa', i === indiceActivo);
  });
}

function paso() {
  const dif = destino - pos;
  if (Math.abs(dif) < 0.002) { pos = destino; girando = false; pintarCilindro(pos); return; }
  pos += dif * 0.08;
  pintarCilindro(pos);
  requestAnimationFrame(paso);
}

function irA(id) {
  const i = ANILLO.findIndex((a) => a.id === id);
  if (i < 0 || i === indiceActivo) return;            // un activo desconocido se ignora
  const primera = indiceActivo < 0;
  indiceActivo = i;
  const actual = ((Math.round(destino) % N) + N) % N;
  destino = Math.round(destino) + camino(actual, i, N);
  if (primera) { pos = destino; pintarCilindro(pos); return; }
  if (!girando) { girando = true; requestAnimationFrame(paso); }
}

// En una pestaña oculta requestAnimationFrame se detiene: al volver se salta a la posición final.
document.addEventListener('visibilitychange', () => {
  if (!document.hidden && franjas.length) { pos = destino; girando = false; pintarCilindro(pos); }
});

// ---------------------------------------------------------------------------------------------------------------------
// Sondeo y pintado
// ---------------------------------------------------------------------------------------------------------------------
let ultimo = null;          // el último /estado bueno
let ultimoOk = null;        // cuándo llegó (ms)
let fallos = 0;

async function sondear() {
  try {
    const r = await fetch(FUENTE, { cache: 'no-store' });
    if (!r.ok) throw new Error(r.status);
    ultimo = await r.json();
    ultimoOk = reloj();
    fallos = 0;
  } catch (e) {
    fallos += 1;
  }
  dibujar();
}

function banda(texto, ambar, nota) {
  const b = $('banda');
  b.className = 'banda' + (ambar ? ' ambar' : '') + (texto ? '' : ' vacia');
  b.innerHTML = texto ? `${texto}${nota ? `<small>${nota}</small>` : ''}` : '';
}

function dibujar() {
  const sinConexion = fallos >= FALLOS_PARA_DESCONECTAR;
  const e = ultimo;
  const ahora = sinConexion && ultimoOk !== null ? ultimoOk : reloj();      // sin conexión la cuenta regresiva se congela

  if (!e) {
    $('ciclo').textContent = '';
    $('fase').textContent = '';
    $('relleno').style.setProperty('--p', '0%');
    $('pct').textContent = '';
    $('detalle').textContent = '';
    $('restante').textContent = '—';
    $('termino').textContent = '—';
    $('proximo').textContent = 'por definir';
    banda(sinConexion ? 'sin conexión con el monitor' : '', true, sinConexion ? 'todavía sin datos' : '');
    return;
  }

  const fase = e.fase;
  $('ciclo').textContent = e.ciclo ? `ciclo ${e.ciclo}${e.n_ciclos ? ` de ${e.n_ciclos}` : ''}` : '';
  $('fase').textContent = FASES[fase] || '';
  if (e.activo) irA(e.activo);
  $('escena').classList.toggle('apagada', e.estado === 'detenido' || e.estado === 'sin_datos');

  // Barra: con corridas, el avance; en las fases sin log, una barra sin porcentaje
  const conAvance = (fase === 'corriendo' || fase === 'cerrando') && e.total;
  const riel = document.querySelector('.riel');
  riel.classList.toggle('indeterminada', !conAvance && e.estado !== 'detenido' && e.estado !== 'sin_datos');
  const p = conAvance ? Math.round(100 * e.hechas / e.total) : 0;
  $('relleno').style.setProperty('--p', `${p}%`);
  $('pct').textContent = conAvance ? `${p} %` : '';

  const trozos = [];
  if (e.activo) trozos.push(`<b>${e.activo}${e.hipotesis ? ' ' + e.hipotesis : ''}</b>`);
  if (conAvance) trozos.push(`corridas <b>${num(e.hechas)}</b> de <b>${num(e.total)}</b>`, `transcurrido <b>${dur(e.transcurrido_s)}</b>`);
  // En esta fase no hay log que mostrar: el texto y el tiempo (la edad del dato es desde que partió la fase) dicen que sigue vivo
  const definiendo = fase === 'formulando';
  if (definiendo) trozos.push(FASES[fase], `<b>${dur(e.edad_dato_s)}</b>`);
  $('detalle').classList.toggle('definiendo', definiendo);
  if (e.aviso && e.estado !== 'sin_datos') trozos.push(e.aviso);
  $('detalle').innerHTML = trozos.join(' · ');

  const enCurso = fase === 'corriendo' || fase === 'cerrando';
  const termino = e.termino ? Date.parse(e.termino) : null;
  $('restante').textContent = enCurso && termino ? dur((termino - ahora) / 1000) : '—';
  $('termino').textContent = enCurso && termino ? hhmm(e.termino) : '—';
  $('proximo').textContent = e.proximo || 'por definir';

  if (sinConexion) {
    banda('sin conexión con el monitor', true, `último dato a las ${hhmm(new Date(ultimoOk).toISOString())}`);
  } else if (e.estado === 'sin_avance') {
    banda(`sin avance desde las ${hhmm(e.sin_avance_desde)}`, true, 'si el Mac estuvo dormido, es normal');
  } else if (e.estado === 'sin_senal') {
    banda(`sin señal desde las ${hhmm(e.sin_avance_desde)}`, true, 'si el Mac estuvo dormido, es normal');
  } else if (e.estado === 'detenido') {
    banda(`loops detenidos a las ${hhmm(e.terminado)}`, false, e.motivo || '');
  } else if (e.estado === 'sin_datos') {
    banda(e.aviso || 'sin datos', false, '');
  } else {
    banda('', false, '');
  }
}

try { armarCilindro(); } catch (err) { console.error('cilindro', err); }
sondear();
setInterval(sondear, SONDEO_MS);
setInterval(dibujar, 1000);
