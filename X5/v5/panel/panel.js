/* Panel de hipótesis de X5 v5 ([X5V5-C1]). Lee datos/meta.json, datos/hipotesis.json, datos/curvas.json y
   datos/parametros.json ([X5V5-C8]) (los arma scripts/X5V5_panel.py). Todo va de principio a fin: no hay tramo apartado ([X5V5-R1]). */
(function () {
  'use strict';

  const parseDia = d3.utcParse('%Y-%m-%d');
  const fmtDia = d3.utcFormat('%Y-%m-%d');
  const DIA_MS = 864e5;
  const ALMACEN = 'x5v5-panel-v1';
  const TOP_MAX = 8;   // el panel trae las 8 mejores por activo (`[X5V5-F13]`); «Top N» deja las N primeras (`[X5V5-C12]`)

  const DEFINICIONES = {
    valor_final: 'Lo que vale la cuenta al cierre de cada día, con lo flotante de las órdenes abiertas.',
    peor_caida: 'Cuánto está la cuenta por debajo de su máximo anterior. Los 3.000 del inicio cuentan como primer máximo.',
  };

  // Título propio de la tarjeta de líneas (Mauricio, 2026-12-24); el plano, la tabla y los ejes siguen con la etiqueta de COMPONENTES.
  const TITULOS = {
    peor_caida: 'DrawDown (Caída desde el máximo)',
  };

  const S = { meta: null, hip: [], cur: [], par: [], param: null, activo: null, ver: new Set(), top: 8, puestos: new Map(), front: new Set(), colores: new Map(), otrosAbierto: false, ficha: null, orden: { col: 'puntaje', dir: -1 }, ancho: 0 };
  let pref = leerPref();

  // ─── Formato ──────────────────────────────────────────────────────────────────────────────────
  function num(v, dec) {
    if (v == null || !isFinite(v)) return '—';
    dec = dec || 0;
    const neg = v < 0 && Math.round(Math.abs(v) * Math.pow(10, dec)) > 0;
    const partes = Math.abs(v).toFixed(dec).split('.');
    const miles = partes[0].replace(/\B(?=(\d{3})+(?!\d))/g, '.');
    return (neg ? '−' : '') + miles + (partes[1] ? ',' + partes[1] : '');
  }
  // `n` cifras significativas, para que una cuenta con pesos y promedios chicos se pueda rehacer a mano.
  function sig(v, n) {
    if (v == null || !isFinite(v)) return '—';
    return v === 0 ? '0' : num(v, Math.max(0, n - 1 - Math.floor(Math.log10(Math.abs(v)))));
  }
  const pct = (v, dec) => (v == null ? '—' : num(v * 100, dec == null ? 1 : dec) + ' %');
  function formatoEje(u) {
    if (u === 'USD') return v => num(v, 0);
    if (u === 'fracción') return v => pct(v, 0);
    return v => num(v, 2).replace(/,00$/, '');
  }
  function formatoFino(u) {
    if (u === 'USD') return v => num(v, 2) + ' USD';
    if (u === 'fracción') return v => pct(v, 1);
    return v => num(v, 2).replace(/,00$/, '') + ' ' + u;
  }
  // Colores (`[X5V5-C5]`): las 8 mejores según el criterio vigente llevan un color de la paleta (`color` de 1 a 8 en hipotesis.json,
  // que fija X5V5_panel.py y conserva mientras la hipótesis siga entre las 8); el resto va en gris, dentro de "Otros".
  // COLORES-INICIO
  const colorDe = h => { const k = S.colores.get(h); return k ? 'var(--s' + k + ')' : 'var(--gris)'; };
  const enColor = h => S.colores.has(h);
  function recolorear(hips) { S.colores = new Map(hips.filter(h => h.color).map(h => [h.hipotesis, h.color])); }
  // COLORES-FIN
  // FRONTERA-INICIO
  // Frontera entre `filas` (`[X5V5-C12]`): las que ninguna otra supera en todos los `comps` a la vez y mejor en alguno. Como `frontera_n`
  // de X5V5_metricas.py: no entran las quemadas ni las que operan poco, y de dos con los mismos valores queda la primera por nombre.
  function fronteraDe(filas, comps) {
    const signo = comps.map(c => (c.sentido === 'max' ? 1 : -1));
    const vec = h => comps.map((c, i) => h[c.clave] * signo[i]);
    const vistos = new Set();
    const cand = filas.filter(h => !h.quemada && h.opera !== false).sort((p, q) => (p.hipotesis < q.hipotesis ? -1 : 1))
      .map(h => ({ h: h.hipotesis, v: vec(h) }))
      .filter(x => { const k = x.v.join('|'); if (vistos.has(k)) return false; vistos.add(k); return true; });
    const domina = (o, x) => o.v.every((t, i) => t >= x.v[i]) && o.v.some((t, i) => t > x.v[i]);
    return cand.filter(x => !cand.some(o => o !== x && domina(o, x))).map(x => x.h);
  }
  // FRONTERA-FIN
  const limitar = (v, a, b) => Math.max(a, Math.min(b, v));

  // ─── Preferencias de quien mira (solo comodidad; sin ellas todo funciona igual) ───────────────
  function leerPref() {
    try { return JSON.parse(localStorage.getItem(ALMACEN)) || {}; } catch (e) { return {}; }
  }
  function guardarPref() {
    try { localStorage.setItem(ALMACEN, JSON.stringify(pref)); } catch (e) { /* sin almacenamiento */ }
  }

  // ─── Datos ────────────────────────────────────────────────────────────────────────────────────
  async function cargar() {
    const leer = n => fetch('datos/' + n + '.json', { cache: 'no-cache' }).then(r => {
      if (!r.ok) throw new Error(n + ' ' + r.status);
      return r.json();
    });
    // parametros.json es del gráfico de evolución: si falta, el resto del panel igual se ve.
    const [meta, hip, cur, par] = await Promise.all([leer('meta'), leer('hipotesis'), leer('curvas'), leer('parametros').catch(() => [])]);
    S.meta = meta; S.hip = hip; S.cur = cur; S.par = par;
  }
  const info = () => S.meta.activos.find(a => a.activo === S.activo);
  // «Top N» (`[X5V5-C12]`) es un filtro de todo el panel: lo que pasa por `hipsDe`, `cursDe` y `parsDe` ya trae solo las N mejores.
  const todasDe = () => S.hip.filter(h => h.activo === S.activo).sort((a, b) => a.hipotesis.localeCompare(b.hipotesis));
  const enTop = h => (S.puestos.get(h) || Infinity) <= S.top;
  const hipsDe = () => todasDe().filter(h => enTop(h.hipotesis));
  const cursDe = () => S.cur.filter(c => c.activo === S.activo && enTop(c.hipotesis));
  const parsDe = () => S.par.filter(r => r.activo === S.activo && enTop(r.hipotesis));
  const enFrontera = h => S.front.has(h.hipotesis);
  function recalcularTop() {
    S.puestos = new Map(todasDe().map(h => [h.hipotesis, h.puesto]));
    S.front = new Set(fronteraDe(hipsDe(), componentes()));
  }
  const componentes = () => S.meta.componentes;

  const porPuesto = () => hipsDe().sort((a, b) => a.puesto - b.puesto);
  function elegirActivo(a) {
    S.activo = a;
    recalcularTop();
    // Se guardan las ocultas, no las visibles: una hipótesis nueva aparece sola.
    const ocultas = new Set((pref.ocultas || {})[a] || []);
    S.ver = new Set(todasDe().map(h => h.hipotesis).filter(h => !ocultas.has(h)));
    recolorear(todasDe());
    const f = (pref.ficha || {})[a];
    S.ficha = hipsDe().some(h => h.hipotesis === f) ? f : (info().mejor || hipsDe()[0].hipotesis);
    pref.activo = a; guardarPref();
  }
  function guardarVer() {
    pref.ocultas = Object.assign(pref.ocultas || {}, { [S.activo]: todasDe().map(h => h.hipotesis).filter(h => !S.ver.has(h)) });
    guardarPref();
  }

  // ─── Cabecera, filtros y pie ──────────────────────────────────────────────────────────────────
  function pintarResumen() {
    const a = info(), hs = todasDe(), mejor = hs.find(h => h.hipotesis === a.mejor);
    let t = a.activo + ': ' + hs.length + (hs.length === 1 ? ' hipótesis corrida' : ' hipótesis corridas');
    t += mejor
      ? '. La mejor es ' + mejor.hipotesis + ', con puntaje ' + num(mejor.puntaje, 3) + '. Termina el ' + a.hasta +
        ' en ' + num(mejor.valor_final, 0) + ' USD de ' + num(a.capital, 0) + ' y su peor caída es ' + pct(mejor.peor_caida, 1) + '.'
      : '. Ninguna sobrevivió: todas quemaron la cuenta.';
    if (S.top < hs.length) t += S.top === 1 ? ' Se muestra solo la mejor.' : ' Se muestran las ' + S.top + ' mejores.';
    document.getElementById('resumen').textContent = t;
  }
  function pintarPie() {
    const a = info(), pie = document.getElementById('pie');
    pie.replaceChildren();
    [
      'Datos de principio a fin: del ' + a.desde + ' al ' + a.hasta + ', sin tramo apartado.',
      'Datos armados el ' + S.meta.generado.replace('T', ' ').replace('Z', ' UTC') + '.',
      (a.avisos || []).length ? 'No se pudo leer la corrida de ' + a.avisos.map(v => v.hipotesis).join(', ') + '. Se reintenta con la siguiente.' : null,
    ].filter(Boolean).forEach(t => { const p = document.createElement('p'); p.textContent = t; pie.appendChild(p); });
  }
  // El criterio vigente ([X5V5-C6]): la fórmula, los tres pesos y de dónde salieron, una sola vez. Todo viene de meta.json.
  function pintarCriterio() {
    const c = info().criterio, caja = document.getElementById('criterio'), obj = c.objetivos || [];
    caja.replaceChildren();
    const h2 = document.createElement('h2'); h2.id = 't-criterio'; h2.textContent = 'Criterio vigente (v' + c.version + ')'; caja.appendChild(h2);
    const nota = t => { const p = document.createElement('p'); p.className = 'nota'; p.textContent = t; return p; };
    caja.appendChild(nota(c.formula + '. La mejor es la de mayor puntaje. ' + (c.validez ? c.validez + ' ' : '') + 'Cada hipótesis se muestra con su mejor combinación y el promedio de sus semillas.'));
    if (!obj.length) return;
    const dentro = document.createElement('div'); dentro.className = 'kpi corto';
    const scroll = document.createElement('div'); scroll.className = 'scroll';
    const t = document.createElement('table'), cab = document.createElement('thead'), cr = document.createElement('tr');
    // El peso va segundo: en el celular la tabla se desliza de lado y así se ve sin deslizar.
    ['Término', 'Peso', 'α', 'Promedio de F', 'Qué es F'].forEach(x => { const th = document.createElement('th'); th.scope = 'col'; th.textContent = x; cr.appendChild(th); });
    cab.appendChild(cr); t.appendChild(cab);
    const cuerpo = document.createElement('tbody');
    obj.forEach(o => {
      const tr = document.createElement('tr');
      [(o.signo > 0 ? '+ ' : '− ') + o.peso_simbolo + ' · ' + o.simbolo, o.peso_simbolo + ' = ' + sig(o.peso, 4),
        o.alpha_simbolo + ' = ' + sig(o.alpha, 4), sig(o.promedio, 4), o.simbolo + ' = ' + o.mide].forEach((x, i) => {
        const td = document.createElement('td'); td.textContent = x; if (i === 1 || i === 2) td.className = 'da'; tr.appendChild(td);
      });
      cuerpo.appendChild(tr);
    });
    t.appendChild(cuerpo); scroll.appendChild(t); dentro.appendChild(scroll); caja.appendChild(dentro);
    caja.appendChild(nota([c.regla_pesos, c.origen_pesos].filter(Boolean).join(' ')));
  }
  function pintarSelectorActivo() {
    const sel = document.getElementById('activo');
    sel.replaceChildren();
    S.meta.activos.forEach(a => sel.appendChild(new Option(a.activo, a.activo)));
    sel.value = S.activo;
    sel.onchange = () => { elegirActivo(sel.value); todo(); };
  }
  function pintarSelectorTop() {
    const sel = document.getElementById('top');
    sel.replaceChildren();
    for (let n = 1; n <= TOP_MAX; n++) sel.appendChild(new Option('Top ' + n, n));
    sel.value = S.top;
    sel.onchange = () => {
      S.top = Number(sel.value); pref.top = S.top; guardarPref();
      recalcularTop();
      if (!hipsDe().some(h => h.hipotesis === S.ficha)) S.ficha = info().mejor || hipsDe()[0].hipotesis;
      pintarResumen(); pintarChips(); pintarGraficos(); pintarTabla(); pintarFicha();
    };
  }
  function chip(h) {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'chip';
    b.setAttribute('aria-pressed', S.ver.has(h.hipotesis));
    const llave = document.createElement('span');
    llave.className = 'llave'; llave.style.background = colorDe(h.hipotesis);
    b.appendChild(llave);
    b.appendChild(document.createTextNode(h.hipotesis + (info().quemadas.includes(h.hipotesis) ? ' (quemada)' : '')));
    b.onclick = () => {
      if (S.ver.has(h.hipotesis)) S.ver.delete(h.hipotesis); else S.ver.add(h.hipotesis);
      guardarVer(); pintarChips(); pintarGraficos(); pintarTabla();
    };
    return b;
  }
  // La simbología a la derecha de cada gráfico: las que van en color (marcadas o no) y las grises que estén marcadas.
  function leyenda() {
    const l = document.createElement('div');
    l.className = 'leyenda'; l.setAttribute('role', 'group'); l.setAttribute('aria-label', 'Hipótesis del gráfico');
    porPuesto().filter(h => enColor(h.hipotesis) || S.ver.has(h.hipotesis)).forEach(h => l.appendChild(chip(h)));
    return l;
  }
  function pintarChips() {
    const caja = document.getElementById('chips'), otros = document.getElementById('chips-otros'), det = document.getElementById('otros');
    caja.replaceChildren(); otros.replaceChildren();
    const hs = porPuesto(), mejores = hs.filter(h => enColor(h.hipotesis)), resto = hs.filter(h => !enColor(h.hipotesis));
    mejores.forEach(h => caja.appendChild(chip(h)));
    resto.forEach(h => otros.appendChild(chip(h)));
    det.hidden = !resto.length;
    det.open = S.otrosAbierto;
    det.querySelector('summary').textContent = 'Otros (' + resto.length + ')';
    det.ontoggle = () => { S.otrosAbierto = det.open; pref.otrosAbierto = det.open; guardarPref(); };
  }

  // ─── Piezas comunes de los gráficos ───────────────────────────────────────────────────────────
  function tarjeta(titulo, nota) {
    const s = document.createElement('section');
    s.className = 'tarjeta';
    const h = document.createElement('h2'); h.textContent = titulo; s.appendChild(h);
    if (nota) { const p = document.createElement('p'); p.className = 'nota'; p.textContent = nota; s.appendChild(p); }
    const lienzo = document.createElement('div'); lienzo.className = 'lienzo'; 
    const cuerpo = document.createElement('div'); cuerpo.className = 'cuerpo'; cuerpo.append(lienzo, leyenda()); s.appendChild(cuerpo);
    return { seccion: s, lienzo: lienzo, cuerpo: cuerpo };
  }
  function crearTip(lienzo) {
    const t = document.createElement('div'); t.className = 'tip'; t.hidden = true; lienzo.appendChild(t);
    return t;
  }
  function ponerTip(tip, lienzo, px, py, ancho) {
    tip.hidden = false;
    const w = tip.offsetWidth, h = tip.offsetHeight;
    let izq = px + 14;
    if (izq + w > ancho - 2) izq = px - w - 14;
    tip.style.left = Math.max(2, izq) + 'px';
    tip.style.top = Math.max(0, Math.min(py - h / 2, lienzo.clientHeight - h)) + 'px';
  }
  function filaTip(caja, color, valor, nombre, otro) {
    const f = document.createElement('div'); f.className = 'fila-tip' + (otro ? ' otro' : '');
    const k = document.createElement('span'); k.className = 'tip-llave'; k.style.background = color;
    const v = document.createElement('span'); v.className = 'tip-valor'; v.textContent = valor;
    const n = document.createElement('span'); n.className = 'tip-nombre'; n.textContent = nombre;
    f.append(k, v, n); caja.appendChild(f);
  }
  function mensaje(lienzo, texto) {
    const p = document.createElement('p'); p.className = 'vacio'; p.textContent = texto; lienzo.appendChild(p);
  }

  // ─── Líneas en el tiempo (un gráfico por componente) ──────────────────────────────────────────
  function lineas(lienzo, comp) {
    const a = info(), W = Math.max(280, lienzo.clientWidth), chico = W < 520, H = chico ? 250 : 300;
    const m = { t: 14, r: 14, b: 28, l: chico ? 46 : 56 };
    const visibles = cursDe().filter(c => S.ver.has(c.hipotesis) && c[comp.clave]);
    if (!visibles.length) { mensaje(lienzo, 'Marca al menos una hipótesis para ver su línea.'); return; }
    const d0 = parseDia(a.desde), d1 = parseDia(a.hasta);
    const x = d3.scaleUtc().domain([d0, d1]).range([m.l, W - m.r]);
    const valores = visibles.flatMap(c => c[comp.clave]).filter(v => v != null);
    const ref = (a.referencias || {})[comp.clave];
    let lo = Math.min(0, d3.min(valores)), hi = d3.max(valores);
    if (ref != null) { lo = Math.min(lo, ref); hi = Math.max(hi, ref); }
    const menosEsMejor = comp.sentido === 'min';
    const y = d3.scaleLinear().domain(menosEsMejor ? [0, hi] : [lo, hi]).nice()
      .range(menosEsMejor ? [m.t, H - m.b] : [H - m.b, m.t]);
    const fEje = formatoEje(comp.unidad), fFino = formatoFino(comp.unidad);

    const svg = d3.select(lienzo).append('svg').attr('viewBox', '0 0 ' + W + ' ' + H).attr('role', 'img').attr('tabindex', 0)
      .attr('aria-label', comp.etiqueta + ' de ' + visibles.length + (visibles.length === 1 ? ' hipótesis' : ' hipótesis') +
        ' entre ' + a.desde + ' y ' + a.hasta + '. La tabla de abajo trae las cifras.');

    svg.append('g').attr('class', 'eje').attr('transform', 'translate(' + m.l + ',0)')
      .call(d3.axisLeft(y).ticks(5).tickSize(-(W - m.l - m.r)).tickFormat(fEje).tickPadding(8));
    svg.append('g').attr('class', 'eje eje-x').attr('transform', 'translate(0,' + (H - m.b) + ')')
      .call(d3.axisBottom(x).ticks(d3.utcYear.every(1)).tickFormat(d3.utcFormat('%Y')).tickPadding(8));

    if (ref != null) {
      svg.append('line').attr('class', 'referencia').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y(ref)).attr('y2', y(ref));
      svg.append('text').attr('class', 'texto-ref').attr('x', m.l + 6).attr('y', y(ref) - 6).text(fEje(ref) + ' al partir');
    }

    const mejor = a.mejor, front = S.front;
    // Las grises van finas y debajo de las 8 en color; entre las de color, la mejor y las de la frontera quedan encima.
    const grosor = c => (!enColor(c.hipotesis) ? 1.1 : c.hipotesis === mejor || front.has(c.hipotesis) ? 2.4 : 1.5);
    const dibujo = visibles.slice().sort((p, q) => grosor(p) - grosor(q));
    const trazo = d3.line().defined(d => d.v != null).x(d => x(d.t)).y(d => y(d.v));
    const puntos = c => { const t0 = parseDia(c.desde); return c[comp.clave].map((v, i) => ({ t: d3.utcDay.offset(t0, i), v: v })); };
    dibujo.forEach(c => {
      svg.append('path').datum(puntos(c)).attr('fill', 'none').attr('stroke-linejoin', 'round').attr('stroke-linecap', 'round')
        .attr('stroke-width', grosor(c)).style('stroke', colorDe(c.hipotesis)).attr('d', trazo);
    });

    // Mira y tooltip: la mira se pega al día más cercano; con teclado, flechas.
    const tip = crearTip(lienzo);
    const mira = svg.append('line').attr('class', 'mira').attr('y1', m.t).attr('y2', H - m.b).style('display', 'none');
    const nDias = Math.round((d1 - d0) / DIA_MS);
    const valorDia = (h, dia) => {
      const s = visibles.find(c => c.hipotesis === h);
      if (!s) return null;
      const i = dia - Math.round((parseDia(s.desde) - d0) / DIA_MS), v = s[comp.clave][i];
      return i >= 0 && v != null ? v : null;
    };
    function ver(dia) {
      const t = d3.utcDay.offset(d0, dia);
      mira.style('display', null).attr('x1', x(t)).attr('x2', x(t));
      tip.replaceChildren();
      const f = document.createElement('div'); f.className = 'fecha'; f.textContent = fmtDia(t); tip.appendChild(f);
      const filas = [];
      visibles.forEach(c => {
        const v = valorDia(c.hipotesis, dia);
        if (v != null) filas.push({ h: c.hipotesis, v: v });
      });
      // Primero las 8 en color y debajo, más chicas, las de "Otros"; cada grupo de mejor a peor.
      filas.sort((p, q) => (enColor(q.h) - enColor(p.h)) || (menosEsMejor ? p.v - q.v : q.v - p.v));
      const grises = document.createElement('div'); grises.className = 'tip-otros';   // en dos columnas para que quepan 12 más
      filas.forEach(r => filaTip(enColor(r.h) ? tip : grises, colorDe(r.h), fFino(r.v), r.h, !enColor(r.h)));
      tip.classList.toggle('con-otros', grises.children.length > 0);
      if (grises.children.length) tip.appendChild(grises);
      if (!filas.length) { const p = document.createElement('div'); p.textContent = 'Sin datos este día'; tip.appendChild(p); }
      ponerTip(tip, lienzo, x(t), m.t + 40, W);
    }
    function soltar() { mira.style('display', 'none'); tip.hidden = true; }
    const capa = svg.append('rect').attr('x', m.l).attr('y', m.t).attr('width', W - m.l - m.r).attr('height', H - m.t - m.b)
      .attr('fill', 'transparent').style('touch-action', 'pan-y');
    capa.on('pointermove', ev => {
      const t = x.invert(d3.pointer(ev, svg.node())[0]);
      ver(limitar(Math.round((t - d0) / DIA_MS), 0, nDias));
    }).on('pointerleave pointercancel', soltar);
    let kb = nDias;
    svg.on('keydown', ev => {
      const paso = ev.shiftKey ? 30 : 1;
      if (ev.key === 'ArrowLeft') kb = limitar(kb - paso, 0, nDias);
      else if (ev.key === 'ArrowRight') kb = limitar(kb + paso, 0, nDias);
      else if (ev.key === 'Escape') { soltar(); return; } else return;
      ev.preventDefault(); ver(kb);
    }).on('blur', soltar);
  }

  // ─── Plano de dos componentes ─────────────────────────────────────────────────────────────────
  function plano(lienzo, ka, kb, dosComponentes) {
    const a = info(), W = Math.max(280, lienzo.clientWidth), chico = W < 520, H = chico ? 300 : 360;
    const m = { t: 14, r: 22, b: 40, l: chico ? 68 : 72 };
    const filas = hipsDe().filter(h => S.ver.has(h.hipotesis));
    if (!filas.length) { mensaje(lienzo, 'Marca al menos una hipótesis para ver su punto.'); return; }
    const extender = (vals, unidad) => {
      let lo = d3.min(vals), hi = d3.max(vals);
      const pad = lo === hi ? (Math.abs(lo) * 0.1 || 1) : (hi - lo) * 0.12;
      lo -= pad; hi += pad;
      if (unidad === 'fracción') { lo = Math.max(0, lo); hi = Math.min(1, hi); }
      return [lo, hi];
    };
    const x = d3.scaleLinear().domain(extender(filas.map(h => h[kb.clave]), kb.unidad)).nice().range([m.l, W - m.r]);
    const y = d3.scaleLinear().domain(extender(filas.map(h => h[ka.clave]), ka.unidad)).nice().range([H - m.b, m.t]);
    const mejorDe = k => (k.sentido === 'max' ? 'más es mejor' : 'menos es mejor');
    const svg = d3.select(lienzo).append('svg').attr('viewBox', '0 0 ' + W + ' ' + H).attr('role', 'img')
      .attr('aria-label', ka.etiqueta + ' contra ' + kb.etiqueta + ', un punto por hipótesis. La tabla de abajo trae las cifras.');
    svg.append('g').attr('class', 'eje').attr('transform', 'translate(' + m.l + ',0)')
      .call(d3.axisLeft(y).ticks(5).tickSize(-(W - m.l - m.r)).tickFormat(formatoEje(ka.unidad)).tickPadding(8));
    svg.append('g').attr('class', 'eje eje-x').attr('transform', 'translate(0,' + (H - m.b) + ')')
      .call(d3.axisBottom(x).ticks(chico ? 4 : 6).tickSize(-(H - m.t - m.b)).tickFormat(formatoEje(kb.unidad)).tickPadding(8));
    svg.append('text').attr('class', 'texto-ref').attr('x', (m.l + W - m.r) / 2).attr('y', H - 6).attr('text-anchor', 'middle')
      .text(kb.etiqueta + ' (' + mejorDe(kb) + ')');
    svg.append('text').attr('class', 'texto-ref').attr('transform', 'rotate(-90)').attr('x', -(m.t + H - m.b) / 2).attr('y', 14)
      .attr('text-anchor', 'middle').text(ka.etiqueta + ' (' + mejorDe(ka) + ')');

    const front = filas.filter(enFrontera).sort((p, q) => p[kb.clave] - q[kb.clave]);
    if (dosComponentes && front.length > 1) {
      svg.append('path').attr('class', 'frontera').attr('d', d3.line().x(h => x(h[kb.clave])).y(h => y(h[ka.clave]))(front));
    }
    filas.slice().sort((p, q) => enColor(p.hipotesis) - enColor(q.hipotesis)).forEach(h => {   // las grises quedan debajo
      const px = x(h[kb.clave]), py = y(h[ka.clave]), c = colorDe(h.hipotesis);
      if (h.quemada) {
        svg.append('path').attr('d', d3.symbol(d3.symbolCross, 90)()).attr('transform', 'translate(' + px + ',' + py + ') rotate(45)')
          .style('fill', 'var(--gris)');
      } else {
        svg.append('circle').attr('cx', px).attr('cy', py).attr('r', 6.5).style('fill', c).style('stroke', 'var(--panel)').attr('stroke-width', 2);
      }
      if (h.hipotesis === a.mejor) svg.append('circle').attr('class', 'anillo').attr('cx', px).attr('cy', py).attr('r', 11);
      if (enColor(h.hipotesis) || enFrontera(h)) {
        const afuera = px > W - m.r - 48;   // cerca del borde derecho el nombre va a la izquierda del punto
        svg.append('text').attr('class', 'punto-texto').attr('text-anchor', afuera ? 'end' : 'start')
          .attr('x', afuera ? px - 13 : px + 13).attr('y', py + 4).text(h.hipotesis);
      }
    });

    const tip = crearTip(lienzo);
    svg.append('rect').attr('x', 0).attr('y', 0).attr('width', W).attr('height', H).attr('fill', 'transparent').style('cursor', 'pointer')
      .on('pointermove', ev => {
        const [mx, my] = d3.pointer(ev, svg.node());
        const h = d3.least(filas, d => Math.hypot(x(d[kb.clave]) - mx, y(d[ka.clave]) - my));
        const d = Math.hypot(x(h[kb.clave]) - mx, y(h[ka.clave]) - my);
        if (d > 32) { tip.hidden = true; return; }
        tip.replaceChildren();
        const t = document.createElement('div'); t.className = 'fecha'; t.textContent = h.hipotesis + (h.quemada ? ' (quemada)' : '');
        tip.appendChild(t);
        filaTip(tip, colorDe(h.hipotesis), formatoFino(ka.unidad)(h[ka.clave]), ka.etiqueta);
        filaTip(tip, colorDe(h.hipotesis), formatoFino(kb.unidad)(h[kb.clave]), kb.etiqueta);
        ponerTip(tip, lienzo, x(h[kb.clave]), y(h[ka.clave]), W);
      })
      .on('pointerleave pointercancel', () => { tip.hidden = true; })
      .on('click', ev => {
        const [mx, my] = d3.pointer(ev, svg.node());
        const h = d3.least(filas, d => Math.hypot(x(d[kb.clave]) - mx, y(d[ka.clave]) - my));
        if (h && Math.hypot(x(h[kb.clave]) - mx, y(h[ka.clave]) - my) <= 32) elegirFicha(h.hipotesis);
      });
  }

  // ─── Evolución de un parámetro C1 ([X5V5-C8]) ─────────────────────────────────────────────────
  // El activo y las hipótesis son los de arriba; el parámetro se elige en la misma tarjeta. Cada serie es una lista de
  // cambios [hora, valor]: el valor rige hasta el cambio siguiente, por eso la línea es escalonada.
  const parseHora = d3.utcParse('%Y-%m-%dT%H');
  const PARAMETROS = [
    { clave: 'a', nombre: 'A', unidad: 'USD', que: 'A: distancia mínima entre el precio y un nivel para dejarlo como OE, y ganancia con que parte el trailing stop (USD, a lote mínimo).' },
    { clave: 'factor_b', nombre: 'factor_B', unidad: '', que: 'factor_B: B = factor_B × A es cuánto por debajo del precio va el trailing stop.' },
    { clave: 'perdida_max', nombre: 'PERDIDA_MAX', unidad: 'USD', que: 'PERDIDA_MAX: pérdida a la que se cierra una OA (USD, a lote mínimo).' },
    { clave: 'tope', nombre: 'Tope', unidad: 'de la cuenta', que: 'Tope: fracción de la cuenta que perderían las OA abiertas si todas llegaran a su PERDIDA_MAX.' },
    { clave: 'n', nombre: 'N', unidad: 'niveles', que: 'N: cantidad de niveles que reparte la hipótesis.' },
    { clave: 'cupo_oa', nombre: 'OA_max', unidad: 'OA', que: 'OA_max: tope de OA, cuántas deja abrir el motor a la vez, piso(tope × valor de la cuenta / PERDIDA_MAX); cambia con la cuenta. No son las OA abiertas: si la cuenta cae, el tope baja y las que ya están abiertas siguen, así que pueden quedar sobre la línea.' },
  ];

  function parametro(lienzo, p) {
    const a = info(), W = Math.max(280, lienzo.clientWidth), chico = W < 520, H = chico ? 250 : 300;
    const m = { t: 14, r: 14, b: 28, l: chico ? 46 : 56 };
    const marcadas = parsDe().filter(r => S.ver.has(r.hipotesis));
    if (!marcadas.length) { mensaje(lienzo, 'Marca al menos una hipótesis para ver su línea.'); return; }
    const filas = marcadas.filter(r => (r.series[p.clave] || []).length);
    if (!filas.length) { mensaje(lienzo, 'Las hipótesis marcadas no tienen guardado ' + p.nombre + '.'); return; }
    const d0 = parseDia(a.desde), d1 = parseDia(a.hasta);
    const x = d3.scaleUtc().domain([d0, d3.utcDay.offset(d1, 1)]).range([m.l, W - m.r]);
    // Una serie hasta la última hora de su corrida (una cuenta quemada termina antes que las demás).
    const puntos = r => {
      const pts = r.series[p.clave].map(c => ({ t: parseHora(c[0]), v: c[1] }));
      pts.push({ t: d3.utcHour.offset(parseHora(r.hasta), 1), v: pts[pts.length - 1].v });
      return pts;
    };
    const valores = filas.flatMap(r => r.series[p.clave].map(c => c[1]));
    const lo = d3.min(valores), hi = d3.max(valores), pad = lo === hi ? (Math.abs(lo) * 0.1 || 1) : (hi - lo) * 0.1;
    const y = d3.scaleLinear().domain([Math.max(0, lo - pad), hi + pad]).nice().range([H - m.b, m.t]);
    const fEje = v => num(v, 2).replace(/,00$/, '').replace(/(,\d)0$/, '$1');
    const fFino = v => fEje(v) + (p.unidad ? ' ' + p.unidad : '');

    const svg = d3.select(lienzo).append('svg').attr('viewBox', '0 0 ' + W + ' ' + H).attr('role', 'img').attr('tabindex', 0)
      .attr('aria-label', 'Evolución de ' + p.nombre + ' de ' + filas.length + (filas.length === 1 ? ' hipótesis' : ' hipótesis') +
        ' entre ' + a.desde + ' y ' + a.hasta + '.');
    svg.append('g').attr('class', 'eje').attr('transform', 'translate(' + m.l + ',0)')
      .call(d3.axisLeft(y).ticks(5).tickSize(-(W - m.l - m.r)).tickFormat(fEje).tickPadding(8));
    svg.append('g').attr('class', 'eje eje-x').attr('transform', 'translate(0,' + (H - m.b) + ')')
      .call(d3.axisBottom(x).ticks(d3.utcYear.every(1)).tickFormat(d3.utcFormat('%Y')).tickPadding(8));

    const mejor = a.mejor, front = S.front;
    const grosor = r => (!enColor(r.hipotesis) ? 1.1 : r.hipotesis === mejor || front.has(r.hipotesis) ? 2.4 : 1.5);
    const trazo = d3.line().x(d => x(d.t)).y(d => y(d.v)).curve(d3.curveStepAfter);
    filas.slice().sort((q, r) => grosor(q) - grosor(r)).forEach(r => {
      svg.append('path').datum(puntos(r)).attr('fill', 'none').attr('stroke-linejoin', 'round').attr('stroke-linecap', 'round')
        .attr('stroke-width', grosor(r)).style('stroke', colorDe(r.hipotesis)).attr('d', trazo);
    });

    // Mira y tooltip, como en los otros gráficos: el valor que rige al comienzo de ese día.
    const tip = crearTip(lienzo);
    const mira = svg.append('line').attr('class', 'mira').attr('y1', m.t).attr('y2', H - m.b).style('display', 'none');
    const nDias = Math.round((d1 - d0) / DIA_MS);
    const cursor = d3.bisector(d => d.t).right;
    const valorEn = (r, t) => {
      const pts = puntos(r), i = cursor(pts, t) - 1;
      return i >= 0 && t < pts[pts.length - 1].t ? pts[i].v : null;
    };
    function ver(dia) {
      const t = d3.utcDay.offset(d0, dia);
      mira.style('display', null).attr('x1', x(t)).attr('x2', x(t));
      tip.replaceChildren();
      const f = document.createElement('div'); f.className = 'fecha'; f.textContent = fmtDia(t); tip.appendChild(f);
      const lista = [];
      filas.forEach(r => { const v = valorEn(r, t); if (v != null) lista.push({ h: r.hipotesis, v: v }); });
      lista.sort((q, r) => (enColor(r.h) - enColor(q.h)) || r.v - q.v);
      const grises = document.createElement('div'); grises.className = 'tip-otros';
      lista.forEach(r => filaTip(enColor(r.h) ? tip : grises, colorDe(r.h), fFino(r.v), r.h, !enColor(r.h)));
      tip.classList.toggle('con-otros', grises.children.length > 0);
      if (grises.children.length) tip.appendChild(grises);
      if (!lista.length) { const q = document.createElement('div'); q.textContent = 'Sin datos este día'; tip.appendChild(q); }
      ponerTip(tip, lienzo, x(t), m.t + 40, W);
    }
    function soltar() { mira.style('display', 'none'); tip.hidden = true; }
    const capa = svg.append('rect').attr('x', m.l).attr('y', m.t).attr('width', W - m.l - m.r).attr('height', H - m.t - m.b)
      .attr('fill', 'transparent').style('touch-action', 'pan-y');
    capa.on('pointermove', ev => {
      ver(limitar(Math.round((x.invert(d3.pointer(ev, svg.node())[0]) - d0) / DIA_MS), 0, nDias));
    }).on('pointerleave pointercancel', soltar);
    let kb = nDias;
    svg.on('keydown', ev => {
      const paso = ev.shiftKey ? 30 : 1;
      if (ev.key === 'ArrowLeft') kb = limitar(kb - paso, 0, nDias);
      else if (ev.key === 'ArrowRight') kb = limitar(kb + paso, 0, nDias);
      else if (ev.key === 'Escape') { soltar(); return; } else return;
      ev.preventDefault(); ver(kb);
    }).on('blur', soltar);
  }

  // Misma estructura que los gráficos de arriba (título, nota, gráfico); el selector de parámetro va justo sobre el gráfico.
  // Sin parámetro elegido no hay gráfico, ni ejes vacíos. Se agrega a `caja` antes de dibujar: el gráfico mide su ancho en la página.
  function pintarParametro(caja) {
    const p = PARAMETROS.find(q => q.clave === S.param);
    const filas = p ? parsDe().filter(r => S.ver.has(r.hipotesis) && (r.series[p.clave] || []).length) : [];
    const partes = [];
    if (!p) {
      partes.push('Elige un parámetro para ver cómo cambió en el tiempo en cada hipótesis. Usa el activo y las hipótesis marcadas arriba.');
    } else {
      const planas = filas.filter(r => r.series[p.clave].length === 1);
      const recalculadas = filas.filter(r => (r.calculado || []).includes(p.clave)).map(r => r.hipotesis);
      const declaradas = filas.filter(r => (r.declarado || []).includes(p.clave)).map(r => r.hipotesis);
      partes.push(p.que + ' El valor se mantiene hasta el próximo cambio. Línea gruesa: la mejor o en la frontera.');
      if (planas.length) partes.push(planas.length === filas.length ? 'Ninguna lo cambia: todas van planas.' : planas.length + ' de ' + filas.length + ' van planas: no lo cambian.');
      if (new Set(filas.map(r => JSON.stringify(r.series[p.clave]))).size < filas.length) partes.push('Las líneas con el mismo valor se tapan; la mira las lista todas.');
      if (recalculadas.length) partes.push('Recalculado con la fórmula, no guardado hora a hora: ' + recalculadas.join(', ') + '.');
      if (declaradas.length) partes.push('Es el que declara la corrida, no se guardó hora a hora: ' + declaradas.join(', ') + '.');
    }
    const t = tarjeta(p ? 'Evolución de ' + p.nombre + (p.unidad ? ' (' + p.unidad + ')' : '') : 'Evolución de un parámetro', partes.join(' '));
    const selector = document.createElement('div');
    selector.className = 'chips parametros'; selector.setAttribute('role', 'group'); selector.setAttribute('aria-label', 'Parámetro');
    PARAMETROS.forEach(q => {
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'chip'; b.textContent = q.nombre; b.setAttribute('aria-pressed', q === p);
      b.onclick = () => { S.param = q === p ? null : q.clave; pintarGraficos(); };
      selector.appendChild(b);
    });
    t.seccion.insertBefore(selector, t.cuerpo);
    caja.appendChild(t.seccion);
    if (p) parametro(t.lienzo, p); else t.cuerpo.remove();
  }

  function pintarGraficos() {
    const caja = document.getElementById('graficos');
    caja.style.minHeight = caja.offsetHeight + 'px';   // sin esto, al tocar la leyenda la página salta
    caja.replaceChildren();
    const comps = componentes().filter(c => cursDe().some(r => r[c.clave]));
    comps.forEach(c => {
      const nota = (c.sentido === 'max' ? 'Más arriba es mejor. ' : 'Más abajo es peor. ') + (DEFINICIONES[c.clave] || '') +
        ' Línea gruesa: la mejor o en la frontera.';
      const t = tarjeta((TITULOS[c.clave] || c.etiqueta) + ' (' + (c.unidad === 'fracción' ? '%' : c.unidad) + ')', nota.trim());
      caja.appendChild(t.seccion);
      lineas(t.lienzo, c);
    });
    pintarParametro(caja);   // arriba de los planos (Mauricio, 2026-12-24)
    const medidas = componentes();
    for (let i = 0; i < medidas.length; i++) {
      for (let j = i + 1; j < medidas.length; j++) {
        const t = tarjeta(medidas[i].etiqueta + ' contra ' + medidas[j].etiqueta.toLowerCase(),
          'Un punto por hipótesis; toca un punto para abrir su ficha. ' +
          (medidas.length === 2 ? 'La línea punteada une la frontera: ninguna otra hipótesis la supera en las dos medidas a la vez. ' : '') +
          'El anillo marca la mejor; la cruz, una cuenta quemada.');
        caja.appendChild(t.seccion);
        plano(t.lienzo, medidas[i], medidas[j], medidas.length === 2);
      }
    }
    caja.style.minHeight = '';
  }

  // ─── Tabla y ficha ────────────────────────────────────────────────────────────────────────────
  function columnas() {
    const anios = Array.from(new Set(hipsDe().flatMap(h => Object.keys(h.por_anio || {})))).sort();
    const grupoPuntaje = 'Cómo sale el puntaje (promedio de las semillas)';
    const criterio = (info().criterio.objetivos || []).flatMap(o => [
      { id: o.clave, g: grupoPuntaje, t: o.simbolo, v: h => h[o.clave], f: h => num(h[o.clave], o.clave === 'f3' ? 4 : 3) },
      { id: 'aporte_' + o.clave, g: grupoPuntaje, t: (o.signo > 0 ? '' : '−') + o.peso_simbolo + '·' + o.simbolo,
        v: h => (h.aportes ? o.signo * h.aportes[o.clave] : null), f: h => (h.aportes ? num(o.signo * h.aportes[o.clave], 3) : '—') },
    ]);
    const base = [
      { id: 'hipotesis', t: 'Hipótesis', v: h => h.hipotesis },
      { id: 'puntaje', t: 'Puntaje', v: h => h.puntaje, f: h => num(h.puntaje, 3) },
    ].concat(criterio, [
      { id: 'confiabilidad', t: 'Confiabilidad', v: h => (kpi(h) ? kpi(h).ganadora.confiabilidad : null),
        f: h => (kpi(h) ? pct(kpi(h).ganadora.confiabilidad, 0) : (h.confiabilidad && h.confiabilidad.una_corrida ? 'una corrida' : '—')) },
      { id: 'valor_final', t: 'Valor final (USD)', v: h => h.valor_final, f: h => num(h.valor_final, 0) },
      { id: 'resultado', t: 'Resultado (USD)', v: h => h.resultado, f: h => num(h.resultado, 0), signo: true },
      { id: 'peor_caida', t: 'Peor caída', v: h => h.peor_caida, f: h => pct(h.peor_caida, 1) },
      { id: 'caida_dias', t: 'Días de esa caída', v: h => h.caida_dias, f: h => num(h.caida_dias, 0) },
      { id: 'recuperada', t: 'Recuperada', v: h => (h.recuperada ? 1 : 0), f: h => (h.recuperada ? 'sí' : 'no') },
      { id: 'nivel_riesgo', t: 'Nivel de riesgo', v: h => h.nivel_riesgo, f: h => h.nivel_riesgo + ' (' + h.zona + ')' },
      { id: 'en_juego_max', t: 'En juego máx.', v: h => h.en_juego_max, f: h => pct(h.en_juego_max, 0) },
      { id: 'max_oa', t: 'Máx. OA abiertas', v: h => h.max_oa, f: h => num(h.max_oa, 0) },
      { id: 'compras', t: 'Compras', v: h => h.compras, f: h => num(h.compras, 0) },
      { id: 'costo_spread_usd', t: 'Costo de spread (USD)', v: h => h.costo_spread_usd, f: h => num(h.costo_spread_usd, 0) },
    ]);
    return { base: base, anios: anios.map(an => ({ id: 'a' + an, g: 'Resultado por año (USD)', t: an, v: h => (h.por_anio || {})[an], f: h => num((h.por_anio || {})[an], 0), signo: true })) };
  }
  function pintarTabla() {
    const caja = document.getElementById('tabla');
    caja.replaceChildren();
    const { base, anios } = columnas(), todas = base.concat(anios);
    const cols = todas.slice();
    const tabla = document.createElement('table');
    const cab = document.createElement('thead');
    const grupos = [];
    cols.forEach(c => {
      const t = c.g || '', u = grupos[grupos.length - 1];
      if (u && u.t === t) u.n++; else grupos.push({ t: t, n: 1 });
    });
    if (grupos.some(g => g.t)) {
      const g = document.createElement('tr'); g.className = 'grupo';
      grupos.forEach(x => {
        const th = document.createElement('th'); th.colSpan = x.n;
        th.textContent = x.t;
        g.appendChild(th);
      });
      cab.appendChild(g);
    }
    const fila = document.createElement('tr');
    cols.forEach(c => {
      const th = document.createElement('th'); th.scope = 'col';
      th.setAttribute('aria-sort', S.orden.col === c.id ? (S.orden.dir > 0 ? 'ascending' : 'descending') : 'none');
      const b = document.createElement('button'); b.type = 'button'; b.textContent = c.t;
      b.onclick = () => {
        S.orden = { col: c.id, dir: S.orden.col === c.id ? -S.orden.dir : (c.id === 'hipotesis' ? 1 : -1) };
        pintarTabla();
      };
      th.appendChild(b); fila.appendChild(th);
    });
    cab.appendChild(fila); tabla.appendChild(cab);
    const orden = cols.find(c => c.id === S.orden.col) || cols[1];
    const filas = hipsDe().slice().sort((p, q) => {
      const a = orden.v(p), b = orden.v(q);
      if (a == null) return 1;
      if (b == null) return -1;
      return (typeof a === 'string' ? a.localeCompare(b) : a - b) * S.orden.dir;
    });
    const cuerpo = document.createElement('tbody');
    filas.forEach(h => {
      const tr = document.createElement('tr'); tr.className = 'fila-tabla'; tr.tabIndex = 0;
      tr.setAttribute('aria-selected', h.hipotesis === S.ficha);
      tr.onclick = () => elegirFicha(h.hipotesis);
      tr.onkeydown = ev => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); elegirFicha(h.hipotesis); } };
      cols.forEach((c, i) => {
        const td = document.createElement('td');
        if (i === 0) {
          const s = document.createElement('span'); s.className = 'nombre-celda';
          const k = document.createElement('span'); k.className = 'llave'; k.style.background = colorDe(h.hipotesis);
          if (!S.ver.has(h.hipotesis)) k.style.opacity = 0.3;
          s.appendChild(k); s.appendChild(document.createTextNode(h.hipotesis));
          insignias(h).forEach(x => s.appendChild(x));
          td.appendChild(s);
        } else {
          td.textContent = c.f(h);
          const v = c.v(h);
          if (c.signo && v != null) td.className = v < 0 ? 'neg' : v > 0 ? 'pos' : '';
        }
        tr.appendChild(td);
      });
      cuerpo.appendChild(tr);
    });
    tabla.appendChild(cuerpo); caja.appendChild(tabla);
  }
  function insignias(h) {
    const out = [];
    const nueva = (t, c) => { const s = document.createElement('span'); s.className = 'insignia ' + c; s.textContent = t; out.push(s); };
    if (h.mejor) nueva('mejor', 'mejor');
    if (enFrontera(h) && !h.mejor) nueva('frontera', 'frontera');
    if (h.quemada) nueva('quemada', 'quemada');
    if (h.opera === false && !h.quemada) nueva('sin operar', 'sinoperar');
    return out;
  }
  function elegirFicha(h) {
    S.ficha = h; pref.ficha = Object.assign(pref.ficha || {}, { [S.activo]: h }); guardarPref();
    pintarTabla(); pintarFicha();
    document.getElementById('t-ficha').scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  }
  function pintarFicha() {
    const caja = document.getElementById('ficha');
    caja.replaceChildren();
    const h = hipsDe().find(x => x.hipotesis === S.ficha);
    if (!h) return;
    const wrap = document.createElement('div'); wrap.className = 'ficha';
    const cab = document.createElement('div'); cab.className = 'ficha-cab';
    const n = document.createElement('span'); n.className = 'nombre'; n.textContent = h.hipotesis; cab.appendChild(n);
    insignias(h).forEach(x => cab.appendChild(x));
    if (h.compara_con) { const p = document.createElement('span'); p.className = 'nota'; p.textContent = 'Se compara con ' + h.compara_con; cab.appendChild(p); }
    wrap.appendChild(cab);
    wrap.appendChild(bloqueReparto(h));
    const dl = document.createElement('dl');
    [
      ['Qué cambió', h.cambio], ['Por qué debería servir', h.mecanismo], ['Cómo se comprueba', h.comprobacion],
      ['Qué pasó', h.que_paso || 'Todavía sin analizar.'], ['Qué se aprendió', h.aprendizaje || 'Todavía sin analizar.'],
      ['Qué sigue', h.sigue || '—'],
    ].forEach(par => {
      const g = document.createElement('div');
      const dt = document.createElement('dt'); dt.textContent = par[0];
      const dd = document.createElement('dd'); dd.textContent = par[1] || '—';
      g.append(dt, dd); dl.appendChild(g);
    });
    wrap.appendChild(dl); wrap.appendChild(bloquePuntaje(h)); wrap.appendChild(bloqueConfiabilidad(h)); wrap.appendChild(bloqueParametros(h));
    caja.appendChild(wrap);
  }
  // Cómo reparte los niveles la hipótesis, escrito, y qué quiere decir cada término.
  const GLOSARIO = [
    ['Nivel', 'Un precio donde la hipótesis quiere comprar. Si está bajo el precio de hoy puede ser una OE; si no, espera como O0.'],
    ['Mínimo, máximo y rango visto', 'El precio más bajo y más alto que se conocían en ese momento de la simulación (nunca el futuro). Si el mínimo es 100 y el máximo 500, un precio de 200 está en el 25 % del rango visto. Ningún nivel sale de ahí.'],
    ['Uniforme entre a y b', 'Todos los precios entre a y b tienen la misma posibilidad de tener un nivel. No se concentra en ninguna parte.'],
    ['Regular', 'Sin sorteo. Los niveles se ponen de modo que entre dos seguidos quede la misma parte del reparto. Con 5 niveles uniformes entre 100 y 200 salen 100, 125, 150, 175 y 200, siempre.'],
    ['Al azar', 'Los niveles se sortean con el reparto como probabilidad. Con 5 niveles uniformes entre 100 y 200 puede salir 103, 118, 121, 164 y 197: quedan huecos y grupos.'],
    ['Semilla', 'El número que fija un sorteo: la misma semilla da los mismos niveles. Se corren varias para ver cuánto del resultado es suerte.'],
    ['Grilla con desorden', 'Primero la grilla regular y después cada nivel se corre un poco al azar. Con un nivel cada 10 USD y desorden de 5 %, cada uno se mueve hasta 0,5 USD.'],
    ['Banda o tramo', 'Una franja de precios que se lleva una parte de los niveles. La banda del precio − 6 % al precio, con el precio en 100, va de 94 a 100.'],
    ['Parte pareja', 'El porcentaje que se reparte uniforme en todo el rango visto, aparte de las bandas. Puede caer también dentro de ellas.'],
    ['Con las OA', 'Cada OA ocupa el lugar del nivel que le queda más cerca, para no comprar dos veces al mismo precio. En las hipótesis que dicen "más las OA abiertas", si pasan de 250 quedan solo los 250 más cercanos al precio.'],
    ['Cuándo se rehace', 'Los niveles quedan fijos hasta que la hipótesis los vuelve a generar con el precio, mínimo y máximo de ese momento.'],
  ];
  function bloqueReparto(h) {
    const caja = document.createElement('div'); caja.className = 'kpi';
    const tit = document.createElement('h3'); tit.textContent = 'Reparto de los niveles'; caja.appendChild(tit);
    const p = document.createElement('p'); p.className = 'reparto';
    p.textContent = h.reparto || 'Sin escribir todavía para esta hipótesis.';
    caja.appendChild(p);
    const det = document.createElement('details'), res = document.createElement('summary');
    res.textContent = 'Qué quiere decir cada término'; det.appendChild(res);
    const dl = document.createElement('dl');
    GLOSARIO.forEach(par => {
      const g = document.createElement('div');
      const dt = document.createElement('dt'); dt.textContent = par[0];
      const dd = document.createElement('dd'); dd.textContent = par[1];
      g.append(dt, dd); dl.appendChild(g);
    });
    det.appendChild(dl); caja.appendChild(det);
    return caja;
  }

  // La cuenta del puntaje de la hipótesis ([X5V5-C6]): cada término con su peso y su F, y la suma.
  function bloquePuntaje(h) {
    const c = info().criterio, obj = c.objetivos || [];
    const caja = document.createElement('div'); caja.className = 'kpi corto';
    const tit = document.createElement('h3'); tit.textContent = 'Cómo sale el puntaje'; caja.appendChild(tit);
    const nota = t => { const p = document.createElement('p'); p.className = 'nota'; p.textContent = t; return p; };
    if (!obj.length || !h.aportes) { caja.appendChild(nota('Sin el detalle de los términos: se arma con la próxima corrida del panel.')); return caja; }
    const filas = obj.map(o => [(o.signo > 0 ? '+ ' : '− ') + o.peso_simbolo + ' · ' + o.simbolo + ' (' + o.mide + ')',
      sig(o.peso, 4) + ' × ' + sig(h[o.clave], 4), num(o.signo * h.aportes[o.clave], 4)]);
    const suma = obj.map((o, i) => (i ? (o.signo > 0 ? ' + ' : ' − ') : (o.signo > 0 ? '' : '−')) + num(h.aportes[o.clave], 4)).join('');
    filas.push(['Puntaje', suma, num(h.puntaje, 4)]);
    caja.appendChild(nota(c.formula + ', con los pesos del bloque "Criterio vigente". Las cifras van redondeadas: la suma puede diferir en la última.'));
    const scroll = document.createElement('div'); scroll.className = 'scroll';
    const t = document.createElement('table'), cab = document.createElement('thead'), cr = document.createElement('tr');
    ['Término', 'Aporte', 'Cuenta con los números de ' + h.hipotesis].forEach(x => { const th = document.createElement('th'); th.scope = 'col'; th.textContent = x; cr.appendChild(th); });
    cab.appendChild(cr); t.appendChild(cab);
    const cuerpo = document.createElement('tbody');
    filas.forEach(f => {
      const tr = document.createElement('tr');
      [f[0], f[2], f[1]].forEach((x, i) => { const td = document.createElement('td'); td.textContent = x; if (i === 1) td.className = 'da'; if (i === 2) td.className = 'calc'; tr.appendChild(td); });
      cuerpo.appendChild(tr);
    });
    t.appendChild(cuerpo); scroll.appendChild(t); caja.appendChild(scroll);
    return caja;
  }
  // La confiabilidad de la combinación ganadora ([X5V5-C3]): cada número con su fórmula y su cuenta, para poder revisarla.
  const kpi = h => (h.confiabilidad && !h.confiabilidad.una_corrida ? h.confiabilidad : null);
  const NOMBRE_DECISION = { n: 'N', a: 'A', factor_b: 'factor B', perdida_max: 'pérdida máx.', delta_h: 'Δ (horas)', d: 'distribución' };
  function diferencias(a, b) {
    const dif = Object.keys(a).filter(k => a[k] !== b[k]).map(k => (NOMBRE_DECISION[k] || k) + ' = ' + (b[k] == null ? '—' : num(b[k], 2).replace(/,00$/, '')));
    return dif.length ? dif.join(', ') : 'mismas decisiones';
  }
  function bloqueConfiabilidad(h) {
    const caja = document.createElement('div'); caja.className = 'kpi';
    const tit = document.createElement('h3'); tit.textContent = 'Confiabilidad del promedio'; caja.appendChild(tit);
    const nota = t => { const p = document.createElement('p'); p.className = 'nota'; p.textContent = t; return p; };
    const k = kpi(h);
    if (!k) {
      caja.appendChild(nota(h.confiabilidad && h.confiabilidad.una_corrida
        ? 'Una sola corrida: sin desviación, confiabilidad no medible.'
        : 'Sin calcular: esta corrida es anterior al indicador (se rehace con --reanalizar).'));
      return caja;
    }
    const g = k.ganadora, n = g.n, d3 = v => num(v, 3), neg = v => (v < 0 ? '(' + d3(v) + ')' : d3(v));
    caja.appendChild(nota('Cuán seguros estamos de que el promedio de las ' + n + ' semillas sea el promedio real de esta combinación: ' +
      'la probabilidad de que el promedio real esté a menos de ' + num(k.tol, 2) + ' de puntaje del que medimos. ' +
      'F_t es la distribución t de Student acumulada.'));
    const filas = [
      ['Promedio', 'suma de los puntajes / n', d3(g.suma) + ' / ' + n, d3(g.promedio)],
      ['Desvío', '√( Σ (puntaje − promedio)² / (n − 1) )', '√( ' + d3(g.suma_cuadrados) + ' / ' + (n - 1) + ' )', d3(g.desvio)],
      ['Error estándar (EE)', 'desvío / √n', d3(g.desvio) + ' / √' + n, d3(g.ee)],
      ['Confiabilidad', '2 · F_t( tol / EE ; n − 1 ) − 1',
        g.t == null ? 'sin dispersión: todas las semillas dieron lo mismo' :
          '2 · F_t( ' + num(k.tol, 2) + ' / ' + d3(g.ee) + ' = ' + d3(g.t) + ' ; ' + g.grados_libertad + ' ) − 1', pct(g.confiabilidad, 0)],
      ['Semillas para ' + pct(0.95, 0), 'el menor n con confiabilidad ≥ ' + pct(0.95, 0) + ', con este mismo desvío', '', 'unas ' + num(g.semillas_para_confiable, 0)],
      ['Valor final (USD)', 'promedio ± desvío de las semillas', '', num(g.valor_final.promedio, 0) + ' ± ' + num(g.valor_final.desvio, 0)],
      ['Peor caída', 'promedio ± desvío de las semillas', '', pct(g.peor_caida.promedio, 1) + ' ± ' + pct(g.peor_caida.desvio, 1)],
    ];
    const s2 = k.segunda;
    if (s2) {
      filas.push(['Separación de la segunda (' + diferencias(k.opciones, s2.opciones) + ')',
        '( promedio₁ − promedio₂ ) / √( EE₁² + EE₂² )',
        s2.separacion == null ? 'sin dispersión' :
          '( ' + d3(g.promedio) + ' − ' + neg(s2.promedio) + ' ) / √( ' + d3(g.ee) + '² + ' + d3(s2.ee) + '² )',
        s2.separacion == null ? '—' : num(s2.separacion, 2) + ' errores']);
    }
    const scroll = document.createElement('div'); scroll.className = 'scroll';
    const t = document.createElement('table');
    const cab = document.createElement('thead'), cr = document.createElement('tr');
    ['Medida', 'Da', 'Fórmula', 'Con los números de ' + h.hipotesis].forEach(x => { const th = document.createElement('th'); th.scope = 'col'; th.textContent = x; cr.appendChild(th); });
    cab.appendChild(cr); t.appendChild(cab);
    const cuerpo = document.createElement('tbody');
    filas.forEach(f => {
      const tr = document.createElement('tr');
      // El resultado va segundo: en el celular la tabla se desliza de lado y así se ve sin deslizar.
      [f[0], f[3], f[1], f[2]].forEach((x, i) => { const td = document.createElement('td'); td.textContent = x; if (i === 1) td.className = 'da'; if (i === 3) td.className = 'calc'; tr.appendChild(td); });
      cuerpo.appendChild(tr);
    });
    t.appendChild(cuerpo); scroll.appendChild(t); caja.appendChild(scroll);
    (k.antes || []).forEach(a => {
      caja.appendChild(nota('Esta combinación ya se había corrido en ' + a.hipotesis + ': promedio ' + d3(a.promedio) +
        (a.desvio == null ? ', una sola corrida (sin desvío).' :
          ', desvío ' + d3(a.desvio) + ', EE ' + d3(a.ee) + ', ' + a.n + ' semillas, confiabilidad ' + pct(a.confiabilidad, 0) + '.') +
        ' Cada hipótesis tiene su propio promedio: las semillas no se juntan.'));
    });
    return caja;
  }

  // Los seis parámetros C1 de la hipótesis ([X5V5-C10]): su valor al partir y cómo los decide. Nombre y unidad salen de PARAMETROS.
  const SUFIJO_PARAMETRO = { a: ' USD', perdida_max: ' USD', tope: ' de la cuenta', n: ' niveles', cupo_oa: ' OA' };
  function bloqueParametros(h) {
    const caja = document.createElement('div'); caja.className = 'kpi';
    const tit = document.createElement('h3'); tit.textContent = 'Parámetros C1'; caja.appendChild(tit);
    const nota = t => { const p = document.createElement('p'); p.className = 'nota'; p.textContent = t; return p; };
    if (!h.parametros_c1) { caja.appendChild(nota('Sin el detalle de los parámetros: se arma con la próxima corrida del panel.')); return caja; }
    caja.appendChild(nota('Valor con que parte la corrida (el de la combinación ganadora, si hubo variantes) y cómo lo decide la hipótesis; ' +
      'lo que cambia con el estado lo dice la descripción.'));
    const scroll = document.createElement('div'); scroll.className = 'scroll';
    const tabla = document.createElement('table'), cab = document.createElement('thead'), cr = document.createElement('tr');
    ['Parámetro', 'Valor', 'Cómo se decide'].forEach(x => { const th = document.createElement('th'); th.scope = 'col'; th.textContent = x; cr.appendChild(th); });
    cab.appendChild(cr); tabla.appendChild(cab);
    const cuerpo = document.createElement('tbody');
    h.parametros_c1.forEach(f => {
      const p = PARAMETROS.find(q => q.clave === f.clave);
      const valor = f.valor == null ? '—' : num(f.valor, 2).replace(/,00$/, '').replace(/(,\d)0$/, '$1') + (SUFIJO_PARAMETRO[f.clave] || '');
      const tr = document.createElement('tr');
      [p ? p.nombre : f.clave, valor, f.regla || '—'].forEach((x, i) => { const td = document.createElement('td'); td.textContent = x; if (i === 1) td.className = 'da'; tr.appendChild(td); });
      cuerpo.appendChild(tr);
    });
    tabla.appendChild(cuerpo); scroll.appendChild(tabla); caja.appendChild(scroll);
    return caja;
  }

  // ─── Arranque ─────────────────────────────────────────────────────────────────────────────────
  function todo() {
    pintarSelectorActivo(); pintarSelectorTop(); pintarResumen(); pintarChips(); pintarGraficos(); pintarCriterio(); pintarTabla(); pintarFicha(); pintarPie();
  }
  async function iniciar() {
    try {
      await cargar();
    } catch (e) {
      document.getElementById('resumen').textContent =
        'No se pudieron leer los datos del panel (' + e.message + '). Hay que volver a publicarlos.';
      return;
    }
    if (!S.meta.activos.length) { document.getElementById('resumen').textContent = 'Todavía no hay hipótesis corridas.'; return; }
    S.otrosAbierto = !!pref.otrosAbierto;
    S.top = Number.isInteger(pref.top) && pref.top >= 1 && pref.top <= TOP_MAX ? pref.top : TOP_MAX;
    elegirActivo(S.meta.activos.some(a => a.activo === pref.activo) ? pref.activo : S.meta.activos[0].activo);
    todo();
    const caja = document.getElementById('graficos');
    S.ancho = caja.clientWidth;
    let cuadro = 0;
    new ResizeObserver(() => {
      if (caja.clientWidth === S.ancho) return;
      S.ancho = caja.clientWidth;
      cancelAnimationFrame(cuadro);
      cuadro = requestAnimationFrame(pintarGraficos);
    }).observe(caja);
  }
  iniciar();
}());
