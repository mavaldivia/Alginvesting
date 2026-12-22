/* Panel de hipótesis de X5 v5 ([X5V5-C1]). Lee datos/meta.json, datos/hipotesis.json y datos/curvas.json
   (los arma scripts/X5V5_panel.py). Solo el tramo de aprendizaje, salvo el grupo "Periodo validación" de la tabla y la línea punteada, que son del reservado. */
(function () {
  'use strict';

  const parseDia = d3.utcParse('%Y-%m-%d');
  const fmtDia = d3.utcFormat('%Y-%m-%d');
  const DIA_MS = 864e5;
  const ALMACEN = 'x5v5-panel-v1';

  const DEFINICIONES = {
    valor_final: 'Lo que vale la cuenta al cierre de cada día, con lo flotante de las órdenes abiertas.',
    peor_caida: 'Cuánto está la cuenta por debajo de su máximo anterior. Los 3.000 del inicio cuentan como primer máximo.',
  };

  const S = { meta: null, hip: [], cur: [], res: [], val: [], valAbierto: false, activo: null, ver: new Set(), colores: new Map(), otrosAbierto: false, ficha: null, orden: { col: 'puntaje', dir: -1 }, ancho: 0 };
  let pref = leerPref();
  let idUnico = 0;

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
    // El tramo reservado lo publica otra sesión, a pedido: si el archivo no está, el panel sigue igual.
    const opcional = n => fetch('datos/' + n + '.json', { cache: 'no-cache' }).then(r => (r.ok ? r.json() : [])).catch(() => []);
    const [meta, hip, cur, res, val] = await Promise.all([leer('meta'), leer('hipotesis'), leer('curvas'), opcional('reservado'), opcional('validacion')]);
    S.meta = meta; S.hip = hip; S.cur = cur; S.res = Array.isArray(res) ? res : []; S.val = Array.isArray(val) ? val : [];
  }
  const info = () => S.meta.activos.find(a => a.activo === S.activo);
  const hipsDe = () => S.hip.filter(h => h.activo === S.activo).sort((a, b) => a.hipotesis.localeCompare(b.hipotesis));
  const cursDe = () => S.cur.filter(c => c.activo === S.activo);
  const resDe = () => S.res.filter(c => c.activo === S.activo);
  const valDe = h => S.val.find(v => v.activo === S.activo && v.hipotesis === h.hipotesis) || null;
  const componentes = () => S.meta.componentes;

  const porPuesto = () => hipsDe().sort((a, b) => a.puesto - b.puesto);
  const todasVisibles = () => new Set(hipsDe().map(h => h.hipotesis));
  function elegirActivo(a) {
    S.activo = a;
    // Se guardan las ocultas, no las visibles: una hipótesis nueva aparece sola.
    const ocultas = new Set((pref.ocultas || {})[a] || []);
    S.ver = new Set(Array.from(todasVisibles()).filter(h => !ocultas.has(h)));
    recolorear(hipsDe());
    const f = (pref.ficha || {})[a];
    S.ficha = hipsDe().some(h => h.hipotesis === f) ? f : (info().mejor || hipsDe()[0].hipotesis);
    pref.activo = a; guardarPref();
  }
  function guardarVer() {
    pref.ocultas = Object.assign(pref.ocultas || {}, { [S.activo]: hipsDe().map(h => h.hipotesis).filter(h => !S.ver.has(h)) });
    guardarPref();
  }

  // ─── Cabecera, filtros y pie ──────────────────────────────────────────────────────────────────
  function pintarResumen() {
    const a = info(), hs = hipsDe(), mejor = hs.find(h => h.hipotesis === a.mejor);
    let t = a.activo + ': ' + hs.length + (hs.length === 1 ? ' hipótesis corrida' : ' hipótesis corridas');
    t += mejor
      ? '. La mejor es ' + mejor.hipotesis + ', con puntaje ' + num(mejor.puntaje, 3) + '. Termina el aprendizaje (' + a.aprendizaje_hasta +
        ') en ' + num(mejor.valor_final, 0) + ' USD de ' + num(a.capital, 0) + ' y su peor caída es ' + pct(mejor.peor_caida, 1) + '.'
      : '. Ninguna sobrevivió: todas quemaron la cuenta.';
    document.getElementById('resumen').textContent = t;
  }
  function pintarPie() {
    const a = info(), pie = document.getElementById('pie');
    pie.replaceChildren();
    const rs = resDe(), clave = componentes()[0].clave;
    const hastaRes = rs.length ? fmtDia(d3.max(rs, q => d3.utcDay.offset(parseDia(q.desde), q[clave].length - 1))) : null;
    [
      'Datos del aprendizaje hasta ' + a.aprendizaje_hasta + '. El tramo reservado parte el ' + a.reservado_desde +
        (rs.length
          ? ' y la línea punteada (solo de las 8 en color) llega hasta el ' + hastaRes + '. Entra también al grupo "Periodo validación" de la tabla, con la corrida guardada de cada hipótesis. Se publica aparte, y mirarla para decidir qué probar le quita su valor para validar.'
          : ' y no se grafica ni entra a las cifras: se abre una sola vez por candidata.'),
      S.val.some(v => v.activo === a.activo) ? 'Validación en el tramo reservado: ' + S.val.filter(v => v.activo === a.activo).map(v => v.hipotesis + ' ' + (v.validada ? 'validada' : 'no validada')).join(', ') + '. Una candidata se abre una sola vez.' : null,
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
    caja.appendChild(nota(c.formula + '. La mejor es la de mayor puntaje. Cada hipótesis se muestra con su mejor combinación y el promedio de sus semillas.'));
    if (!obj.length) return;
    const dentro = document.createElement('div'); dentro.className = 'kpi corto';
    const scroll = document.createElement('div'); scroll.className = 'scroll';
    const t = document.createElement('table'), cab = document.createElement('thead'), cr = document.createElement('tr');
    // El peso va segundo: en el celular la tabla se desliza de lado y así se ve sin deslizar.
    ['Término', 'Peso', 'Promedio de F', 'Qué es F'].forEach(x => { const th = document.createElement('th'); th.scope = 'col'; th.textContent = x; cr.appendChild(th); });
    cab.appendChild(cr); t.appendChild(cab);
    const cuerpo = document.createElement('tbody');
    obj.forEach(o => {
      const tr = document.createElement('tr');
      [(o.signo > 0 ? '+ ' : '− ') + o.peso_simbolo + ' · ' + o.simbolo, o.peso_simbolo + ' = ' + sig(o.peso, 4), sig(o.promedio, 4),
        o.simbolo + ' = ' + o.mide].forEach((x, i) => {
        const td = document.createElement('td'); td.textContent = x; if (i === 1) td.className = 'da'; tr.appendChild(td);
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
  function pintarChips() {
    const caja = document.getElementById('chips'), otros = document.getElementById('chips-otros'), det = document.getElementById('otros');
    caja.replaceChildren(); otros.replaceChildren();
    const quemadas = new Set(info().quemadas);
    const repintar = () => { guardarVer(); pintarChips(); pintarGraficos(); pintarTabla(); };
    const chip = h => {
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'chip';
      b.setAttribute('aria-pressed', S.ver.has(h.hipotesis));
      const llave = document.createElement('span');
      llave.className = 'llave'; llave.style.background = colorDe(h.hipotesis);
      b.appendChild(llave);
      b.appendChild(document.createTextNode(h.hipotesis + (quemadas.has(h.hipotesis) ? ' (quemada)' : '')));
      b.onclick = () => { if (S.ver.has(h.hipotesis)) S.ver.delete(h.hipotesis); else S.ver.add(h.hipotesis); repintar(); };
      return b;
    };
    const hs = porPuesto(), mejores = hs.filter(h => enColor(h.hipotesis)), resto = hs.filter(h => !enColor(h.hipotesis));
    mejores.forEach(h => caja.appendChild(chip(h)));
    resto.forEach(h => otros.appendChild(chip(h)));
    det.hidden = !resto.length;
    det.open = S.otrosAbierto;
    det.querySelector('summary').textContent = 'Otros (' + resto.length + ')';
    det.ontoggle = () => { S.otrosAbierto = det.open; pref.otrosAbierto = det.open; guardarPref(); };
    document.getElementById('todas').onclick = () => { S.ver = todasVisibles(); repintar(); };
    document.getElementById('solo8').onclick = () => { S.ver = new Set(mejores.map(h => h.hipotesis)); repintar(); };
  }

  // ─── Piezas comunes de los gráficos ───────────────────────────────────────────────────────────
  function tarjeta(titulo, nota) {
    const s = document.createElement('section');
    s.className = 'tarjeta';
    const h = document.createElement('h2'); h.textContent = titulo; s.appendChild(h);
    if (nota) { const p = document.createElement('p'); p.className = 'nota'; p.textContent = nota; s.appendChild(p); }
    const lienzo = document.createElement('div'); lienzo.className = 'lienzo'; s.appendChild(lienzo);
    return { seccion: s, lienzo: lienzo };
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
  function rayas(svg, id) {
    const p = svg.append('defs').append('pattern').attr('id', id).attr('width', 7).attr('height', 7)
      .attr('patternUnits', 'userSpaceOnUse').attr('patternTransform', 'rotate(45)');
    p.append('line').attr('x1', 0).attr('y1', 0).attr('x2', 0).attr('y2', 7).attr('class', 'raya-reserva');
  }
  function separar(items, minimo, tope) {
    items.sort((a, b) => a.y - b.y);
    items.forEach((it, i) => { if (i && it.y - items[i - 1].y < minimo) it.y = items[i - 1].y + minimo; });
    const exceso = items.length && items[items.length - 1].y - tope;
    if (exceso > 0) items.forEach(it => { it.y -= exceso; });
  }

  // ─── Líneas en el tiempo (un gráfico por componente) ──────────────────────────────────────────
  function lineas(lienzo, comp) {
    const a = info(), W = Math.max(280, lienzo.clientWidth), chico = W < 520, H = chico ? 250 : 300;
    const m = { t: 14, r: chico ? 46 : 58, b: 28, l: chico ? 46 : 56 };
    const visibles = cursDe().filter(c => S.ver.has(c.hipotesis) && c[comp.clave]);
    if (!visibles.length) { mensaje(lienzo, 'Marca al menos una hipótesis para ver su línea.'); return; }
    const reservadas = resDe().filter(c => S.ver.has(c.hipotesis) && enColor(c.hipotesis) && c[comp.clave]);   // el punteado es solo de las 8 en color
    const d0 = parseDia(a.desde), d1 = parseDia(a.corte || a.aprendizaje_hasta), dRes = parseDia(a.reservado_desde);
    const dFin = parseDia(a.aprendizaje_hasta);
    const x = d3.scaleUtc().domain([d0, d1]).range([m.l, W - m.r]);
    const valores = visibles.concat(reservadas).flatMap(c => c[comp.clave]).filter(v => v != null);
    const ref = (a.referencias || {})[comp.clave];
    let lo = Math.min(0, d3.min(valores)), hi = d3.max(valores);
    if (ref != null) { lo = Math.min(lo, ref); hi = Math.max(hi, ref); }
    const menosEsMejor = comp.sentido === 'min';
    const y = d3.scaleLinear().domain(menosEsMejor ? [0, hi] : [lo, hi]).nice()
      .range(menosEsMejor ? [m.t, H - m.b] : [H - m.b, m.t]);
    const fEje = formatoEje(comp.unidad), fFino = formatoFino(comp.unidad);
    const pid = 'rayas' + (++idUnico);

    const svg = d3.select(lienzo).append('svg').attr('viewBox', '0 0 ' + W + ' ' + H).attr('role', 'img').attr('tabindex', 0)
      .attr('aria-label', comp.etiqueta + ' de ' + visibles.length + (visibles.length === 1 ? ' hipótesis' : ' hipótesis') +
        ' entre ' + a.desde + ' y ' + a.aprendizaje_hasta + '. La tabla de abajo trae las cifras.');
    rayas(svg, pid);

    svg.append('rect').attr('class', 'reserva').attr('x', x(dRes)).attr('y', m.t).attr('width', Math.max(0, x(d1) - x(dRes))).attr('height', H - m.t - m.b);
    svg.append('rect').attr('fill', 'url(#' + pid + ')').attr('x', x(dRes)).attr('y', m.t).attr('width', Math.max(0, x(d1) - x(dRes))).attr('height', H - m.t - m.b);

    svg.append('g').attr('class', 'eje').attr('transform', 'translate(' + m.l + ',0)')
      .call(d3.axisLeft(y).ticks(5).tickSize(-(W - m.l - m.r)).tickFormat(fEje).tickPadding(8));
    svg.append('g').attr('class', 'eje eje-x').attr('transform', 'translate(0,' + (H - m.b) + ')')
      .call(d3.axisBottom(x).ticks(d3.utcYear.every(1)).tickFormat(d3.utcFormat('%Y')).tickPadding(8));

    if (ref != null) {
      svg.append('line').attr('class', 'referencia').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y(ref)).attr('y2', y(ref));
      svg.append('text').attr('class', 'texto-ref').attr('x', m.l + 6).attr('y', y(ref) - 6).text(fEje(ref) + ' al partir');
    }

    const mejor = a.mejor, front = new Set(a.frontera);
    // Las grises van finas y debajo de las 8 en color; entre las de color, la mejor y las de la frontera quedan encima.
    const grosor = c => (!enColor(c.hipotesis) ? 1.1 : c.hipotesis === mejor || front.has(c.hipotesis) ? 2.4 : 1.5);
    const dibujo = visibles.slice().sort((p, q) => grosor(p) - grosor(q));
    const trazo = d3.line().defined(d => d.v != null).x(d => x(d.t)).y(d => y(d.v));
    const puntos = c => { const t0 = parseDia(c.desde); return c[comp.clave].map((v, i) => ({ t: d3.utcDay.offset(t0, i), v: v })); };
    dibujo.forEach(c => {
      svg.append('path').datum(puntos(c)).attr('fill', 'none').attr('stroke-linejoin', 'round').attr('stroke-linecap', 'round')
        .attr('stroke-width', grosor(c)).style('stroke', colorDe(c.hipotesis)).attr('d', trazo);
    });
    reservadas.slice().sort((p, q) => grosor(p) - grosor(q)).forEach(c => {
      svg.append('path').datum(puntos(c)).attr('fill', 'none').attr('stroke-linecap', 'round').attr('stroke-dasharray', '6 4')
        .attr('stroke-width', grosor(c)).style('stroke', colorDe(c.hipotesis)).attr('d', trazo);
    });

    const prioridad = c => (c.hipotesis === mejor ? 0 : front.has(c.hipotesis) ? 1 : 2);
    const rot = visibles.filter(c => enColor(c.hipotesis)).sort((p, q) => prioridad(p) - prioridad(q) || p.hipotesis.localeCompare(q.hipotesis)).slice(0, 4)
      .map(c => {
        const f = reservadas.find(z => z.hipotesis === c.hipotesis) || c, v = f[comp.clave];
        return { h: c.hipotesis, y: y(v[v.length - 1]), x: x(d3.utcDay.offset(parseDia(f.desde), v.length - 1)) };
      });
    separar(rot, 14, H - m.b);
    rot.forEach(r => svg.append('text').attr('class', 'rotulo').attr('x', r.x + 6).attr('y', r.y + 4).text(r.h));

    if (d1 > dRes) {
      const ley = document.createElement('p'); ley.className = 'leyenda';
      const mu = document.createElement('span'); mu.className = 'muestra-reserva'; ley.appendChild(mu);
      ley.appendChild(document.createTextNode('Tramo reservado, desde el ' + a.reservado_desde + (reservadas.length ? ': línea punteada.' : ': sin curva ni cifras.')));
      lienzo.appendChild(ley);
    }

    // Mira y tooltip: la mira se pega al día más cercano; con teclado, flechas.
    const tip = crearTip(lienzo);
    const mira = svg.append('line').attr('class', 'mira').attr('y1', m.t).attr('y2', H - m.b).style('display', 'none');
    const finRes = reservadas.length ? d3.max(reservadas, q => d3.utcDay.offset(parseDia(q.desde), q[comp.clave].length - 1)) : dFin;
    const nApr = Math.round((dFin - d0) / DIA_MS), nDias = Math.round((Math.max(dFin, finRes) - d0) / DIA_MS);
    const valorDia = (h, dia) => {
      const buscar = s => {
        if (!s) return null;
        const i = dia - Math.round((parseDia(s.desde) - d0) / DIA_MS), v = s[comp.clave][i];
        return i >= 0 && v != null ? v : null;
      };
      const v = buscar(visibles.find(c => c.hipotesis === h));
      return v != null ? v : buscar(reservadas.find(c => c.hipotesis === h));
    };
    function ver(dia) {
      const t = d3.utcDay.offset(d0, dia);
      mira.style('display', null).attr('x1', x(t)).attr('x2', x(t));
      tip.replaceChildren();
      const f = document.createElement('div'); f.className = 'fecha'; f.textContent = fmtDia(t) + (dia > nApr ? ' · tramo reservado' : ''); tip.appendChild(f);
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
      if (t > dFin && !reservadas.length) {
        mira.style('display', 'none'); tip.replaceChildren();
        const p = document.createElement('div'); p.textContent = 'Tramo reservado: sin cifras'; tip.appendChild(p);
        ponerTip(tip, lienzo, d3.pointer(ev, svg.node())[0], m.t + 40, W); return;
      }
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

    const front = filas.filter(h => h.en_frontera).sort((p, q) => p[kb.clave] - q[kb.clave]);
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
      if (enColor(h.hipotesis) || h.en_frontera) {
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

  function pintarGraficos() {
    const caja = document.getElementById('graficos');
    caja.replaceChildren();
    const comps = componentes().filter(c => cursDe().some(r => r[c.clave]));
    comps.forEach(c => {
      const nota = (c.sentido === 'max' ? 'Más arriba es mejor. ' : 'Más abajo es peor. ') + (DEFINICIONES[c.clave] || '') +
        ' Línea gruesa: la mejor o en la frontera.' + (resDe().length ? ' Punteada: tramo reservado.' : '');
      const t = tarjeta(c.etiqueta + ' (' + (c.unidad === 'fracción' ? '%' : c.unidad) + ')', nota.trim());
      caja.appendChild(t.seccion);
      lineas(t.lienzo, c);
    });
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
      { id: 'max_oa', t: 'Máx. OA', v: h => h.max_oa, f: h => num(h.max_oa, 0) },
      { id: 'compras', t: 'Compras', v: h => h.compras, f: h => num(h.compras, 0) },
      { id: 'costo_spread_usd', t: 'Costo de spread (USD)', v: h => h.costo_spread_usd, f: h => num(h.costo_spread_usd, 0) },
    ]);
    return { base: base, anios: anios.map(an => ({ id: 'a' + an, g: 'Resultado por año (USD)', t: an, v: h => (h.por_anio || {})[an], f: h => num((h.por_anio || {})[an], 0), signo: true })), validacion: columnasValidacion() };
  }
  // Periodo validación: el tramo reservado de la corrida guardada de cada hipótesis. Cerrado muestra la ganancia; abierto,
  // la ganancia y el drawdown máximo. La ganancia es contra el valor de la cuenta cuando parte el tramo; el drawdown, contra
  // el máximo de toda la cuenta, sea de antes o de dentro del tramo. Sale de datos/reservado.json.
  const GRUPO_VALIDACION = 'Periodo validación';
  const tramoDe = h => resDe().find(r => r.hipotesis === h.hipotesis) || null;
  function columnasValidacion() {
    if (!resDe().length) return [];
    const mas = v => (v > 0 ? '+' : '') + pct(v, 1);
    const ganancia = { id: 'val_ganancia', g: GRUPO_VALIDACION, t: 'Ganancia', signo: true,
      v: h => (tramoDe(h) ? tramoDe(h).ganancia : null),
      f: h => (tramoDe(h) && tramoDe(h).ganancia != null ? mas(tramoDe(h).ganancia) + ' (' + num(tramoDe(h).ganancia_usd, 0) + ' USD)' : '—') };
    const drawdown = { id: 'val_drawdown', g: GRUPO_VALIDACION, t: 'Drawdown máx.',
      v: h => (tramoDe(h) ? tramoDe(h).drawdown_max : null),
      f: h => (tramoDe(h) ? pct(tramoDe(h).drawdown_max, 1) : '—') };
    return S.valAbierto ? [ganancia, drawdown] : [ganancia];
  }
  function pintarTabla() {
    const caja = document.getElementById('tabla');
    caja.replaceChildren();
    const { base, anios, validacion } = columnas(), todas = base.slice(0, 2).concat(validacion, base.slice(2), anios);   // el periodo validación va junto al puntaje, para verlo sin deslizar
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
        if (x.t === GRUPO_VALIDACION) {
          const b = document.createElement('button'); b.type = 'button'; b.className = 'abre-grupo';
          b.textContent = x.t + (S.valAbierto ? ' ◂' : ' ▸'); b.setAttribute('aria-expanded', S.valAbierto);
          b.title = S.valAbierto ? 'Cerrar: dejar solo la ganancia' : 'Abrir: ganancia y drawdown máximo';
          b.onclick = () => { S.valAbierto = !S.valAbierto; pref.valAbierto = S.valAbierto; guardarPref(); pintarTabla(); };
          th.appendChild(b);
        } else th.textContent = x.t;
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
    if (h.en_frontera && !h.mejor) nueva('frontera', 'frontera');
    if (h.quemada) nueva('quemada', 'quemada');
    const v = valDe(h);
    if (v) nueva(v.validada ? 'validada' : 'no validada', v.validada ? 'validada' : 'no-validada');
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
    wrap.appendChild(dl); wrap.appendChild(bloquePuntaje(h)); wrap.appendChild(bloqueConfiabilidad(h));
    const bv = bloqueValidacion(h); if (bv) wrap.appendChild(bv);
    caja.appendChild(wrap);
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
  // La validación en el tramo reservado ([X5V5-D6]): la regla, las dos cuentas y si quedó validada. Viene de datos/validacion.json.
  const CUENTA = { venia: 'La cuenta que venía', nueva: 'Una cuenta nueva de 3.000 USD' };
  function bloqueValidacion(h) {
    const v = valDe(h);
    if (!v) return null;
    const caja = document.createElement('div'); caja.className = 'kpi';
    const tit = document.createElement('h3'); tit.textContent = 'Validación en el tramo reservado'; caja.appendChild(tit);
    const nota = t => { const p = document.createElement('p'); p.className = 'nota'; p.textContent = t; return p; };
    caja.appendChild(nota((v.validada ? 'Validada' : 'No validada') + ' contra ' + v.referencia + ', con los datos hasta el ' + v.hasta + '. ' + v.regla));
    caja.appendChild(nota('Resultado en USD: promedio de las semillas, con el mínimo y el máximo entre corchetes. Los puntajes son los del criterio vigente sobre el tramo.'));
    const scroll = document.createElement('div'); scroll.className = 'scroll';
    const t = document.createElement('table'), cab = document.createElement('thead'), cr = document.createElement('tr');
    ['Cuenta', 'Puntaje ' + h.hipotesis, 'Puntaje ' + v.referencia, 'Resultado ' + h.hipotesis, 'Resultado ' + v.referencia, 'Quemadas', '¿Gana?']
      .forEach(x => { const th = document.createElement('th'); th.scope = 'col'; th.textContent = x; cr.appendChild(th); });
    cab.appendChild(cr); t.appendChild(cab);
    const cuerpo = document.createElement('tbody');
    const resultado = k => num(k.resultado_promedio, 0) + (k.n > 1 ? ' [' + num(k.resultado_min, 0) + '; ' + num(k.resultado_max, 0) + ']' : '');
    Object.keys(CUENTA).filter(c => v.cuentas[c]).forEach(c => {
      const x = v.cuentas[c], tr = document.createElement('tr');
      [CUENTA[c], num(x.candidata.puntaje, 3), num(x.referencia.puntaje, 3), resultado(x.candidata), resultado(x.referencia),
        x.candidata.quemadas + ' de ' + x.candidata.n, x.gana ? 'sí' : 'no'].forEach((y, i) => {
        const td = document.createElement('td'); td.textContent = y; if (i === 6) td.className = x.gana ? 'pos' : 'neg'; tr.appendChild(td);
      });
      cuerpo.appendChild(tr);
    });
    t.appendChild(cuerpo); scroll.appendChild(t); caja.appendChild(scroll);
    if (v.conteo > 1) caja.appendChild(nota('El tramo se abrió ' + v.conteo + ' veces para esta candidata: la primera cuenta como validación y las siguientes ya no son limpias.'));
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

  // ─── Arranque ─────────────────────────────────────────────────────────────────────────────────
  function todo() {
    pintarSelectorActivo(); pintarResumen(); pintarChips(); pintarGraficos(); pintarCriterio(); pintarTabla(); pintarFicha(); pintarPie();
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
    S.valAbierto = !!pref.valAbierto; S.otrosAbierto = !!pref.otrosAbierto;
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
