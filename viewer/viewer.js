(() => {
'use strict';
const g = JSON.parse(document.getElementById('data').textContent).graph;
const $ = id => document.getElementById(id);
const css = getComputedStyle(document.documentElement);
const TYPES = [['PERSON','People','circle'],['ORGANIZATION','Organizations','square'],['LOCATION','Places','hex'],['EVENT','Events','diamond'],['ARTIFACT','Artifacts','triangle']];
const COLOR = {}, SHAPE = {}, LABEL = {};
for (const [t,l,s] of TYPES) { COLOR[t] = css.getPropertyValue('--' + t.toLowerCase()).trim(); SHAPE[t] = s; LABEL[t] = l; }
const SINGULAR = {PERSON:'Person',ORGANIZATION:'Organization',LOCATION:'Place',EVENT:'Event',ARTIFACT:'Artifact'};
const CATS = {family:'Family',rule_and_office:'Rule and office',conflict:'Conflict',alliance_and_politics:'Alliances and politics',church:'Church',participation:'Participation',place:'Place',membership:'Membership',creation:'Creation',other:'Other'};
const fold = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ß/g,'ss').toLowerCase();
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids.filter(k => k != null)); return e; };

/* ---------- model ---------- */
const nodes = Object.entries(g.nodes).map(([id, n]) => {
  const m = n.metadata, d = m.dates;
  const ys = [d.birth, d.death, d.start, d.end].filter(y => y != null);
  return {id, label:n.label, ...m, eps:new Set(m.appearances.map(a => a.season + ':' + a.episode)), x0:m.x, y0:m.y,
    lo:ys.length ? Math.min(...ys) : null, hi:ys.length ? Math.max(...ys) : null,
    key:fold([n.label, ...m.aliases].join(' | ')), fl:fold(n.label), r:3 + Math.sqrt(m.connections) * 1.35, links:[]};
});
const byId = new Map(nodes.map(n => [n.id, n]));
const links = g.edges.map(e => ({...e, s:byId.get(e.source), t:byId.get(e.target), cat:e.metadata.category, ev:e.metadata.evidence,
  eps:new Set(e.metadata.evidence.map(v => v.season + ':' + v.episode))}));
for (const l of links) { l.s.links.push(l); l.t.links.push(l); }
const episodes = new Map();
for (const s of g.metadata.seasons) for (const e of s.episodes) episodes.set(s.season + ':' + e.episode, {...e, season:s.season});
const years = nodes.flatMap(n => n.lo == null ? [] : [n.lo, n.hi]);
const Y0 = d3.min(years), Y1 = d3.max(years);
const f = {types:new Set(TYPES.map(t => t[0])), eps:new Set(), y0:Y0, y1:Y1, undated:true, deg:1, cats:new Set(Object.keys(CATS)), now:null};
let path = null, lastPath = null;
let vis = [], visLinks = [], selected = null, hover = null, focus = false, near = new Set();

/* ---------- drawing ---------- */
const canvas = $('c'), ctx = canvas.getContext('2d');
let W = 0, H = 0, T = d3.zoomIdentity, queued = false;
const draw = () => { if (!queued) { queued = true; requestAnimationFrame(paint); } };
function shape(c, kind, x, y, r) {
  c.beginPath();
  if (kind === 'circle') c.arc(x, y, r, 0, 7);
  else if (kind === 'square') c.rect(x - r * .88, y - r * .88, r * 1.76, r * 1.76);
  else if (kind === 'diamond') { c.moveTo(x, y - r * 1.2); c.lineTo(x + r * 1.2, y); c.lineTo(x, y + r * 1.2); c.lineTo(x - r * 1.2, y); c.closePath(); }
  else if (kind === 'triangle') { c.moveTo(x, y - r * 1.2); c.lineTo(x + r * 1.12, y + r * .8); c.lineTo(x - r * 1.12, y + r * .8); c.closePath(); }
  else { for (let i = 0; i < 6; i++) c[i ? 'lineTo' : 'moveTo'](x + r * 1.08 * Math.cos(i * Math.PI / 3), y + r * 1.08 * Math.sin(i * Math.PI / 3)); c.closePath(); }
}
const scaleR = () => Math.min(1.5, Math.max(.62, Math.pow(T.k, .55)));
function paint() {
  queued = false;
  const dpr = devicePixelRatio || 1;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, W, H);
  const hot = hover || selected, k = scaleR(), way = !hover && path && path.stops;
  const nb = way ? new Set(way) : hot ? new Set([hot, ...hot.links.filter(l => l.on).flatMap(l => [l.s, l.t])]) : null;
  for (const n of vis) { n.px = T.applyX(n.x); n.py = T.applyY(n.y); n.pr = n.r * k; }
  ctx.lineWidth = 1; ctx.strokeStyle = '#4d5560';
  ctx.globalAlpha = way || (hot && !focus) ? .05 : (vis.length > 500 || f.now != null ? .11 : .24);
  ctx.beginPath();
  for (const l of visLinks) if (!hot || (l.s !== hot && l.t !== hot)) { ctx.moveTo(l.s.px, l.s.py); ctx.lineTo(l.t.px, l.t.py); }
  ctx.stroke();
  if (hot) {
    ctx.globalAlpha = .6; ctx.lineWidth = 1.4; ctx.strokeStyle = COLOR[hot.type]; ctx.beginPath();
    for (const l of visLinks) if (l.s === hot || l.t === hot) { ctx.moveTo(l.s.px, l.s.py); ctx.lineTo(l.t.px, l.t.py); }
    ctx.stroke();
  }
  if (way) {
    ctx.globalAlpha = 1; ctx.lineWidth = 3.5; ctx.strokeStyle = css.getPropertyValue('--accent'); ctx.beginPath();
    way.forEach((n, i) => ctx[i ? 'lineTo' : 'moveTo'](n.px, n.py)); ctx.stroke();
  }
  const inView = n => n.px > -40 && n.py > -40 && n.px < W + 40 && n.py < H + 40;
  for (const n of vis) {
    if (!inView(n)) continue;
    ctx.globalAlpha = nb && !nb.has(n) ? (focus ? .5 : .16) : past(n) ? .3 : 1;
    shape(ctx, SHAPE[n.type], n.px, n.py, n.pr);
    ctx.fillStyle = COLOR[n.type]; ctx.fill();
    ctx.lineWidth = n === selected ? 3 : 1; ctx.strokeStyle = n === selected ? '#1d2126' : '#f6f5f0'; ctx.stroke();
  }
  /* labels, most connected first, skipping collisions */
  const end = n => !!(way && (n === path.stops[0] || n === path.stops.at(-1)));
  const order = vis.filter(inView).sort((a, b) => (b === hot) - (a === hot) || end(b) - end(a) || (nb ? nb.has(b) - nb.has(a) : 0) || past(a) - past(b) || fresh(b) - fresh(a) || b.connections - a.connections);
  const boxes = [], max = Math.round(W * H / 9500 * Math.max(1, Math.min(2.2, T.k)));
  ctx.textAlign = 'center'; ctx.textBaseline = 'top'; ctx.lineJoin = 'round';
  for (const n of order) {
    if (boxes.length >= max) break;
    if (nb && !nb.has(n) && !focus) break;
    if (past(n) && !nb) break;
    const big = n === hot || (way && nb.has(n)) || fresh(n) || n.connections > 45, size = big ? 16 : 14;
    ctx.font = (big ? '700 ' : '500 ') + size + "px 'Alegreya Sans',sans-serif";
    const w = n['w' + size] ??= ctx.measureText(n.label).width + 6;
    const b = [n.px - w / 2, n.py + n.pr + 1, n.px + w / 2, n.py + n.pr + size + 3];
    const hit = () => boxes.some(o => b[0] < o[2] && b[2] > o[0] && b[1] < o[3] && b[3] > o[1]);
    /* on a path, try above the symbol before leaving a name out */
    if (hit()) { if (!way || !nb.has(n)) continue; b[3] = n.py - n.pr - 2; b[1] = b[3] - size - 2; if (hit()) continue; }
    boxes.push(b);
    ctx.globalAlpha = nb && !nb.has(n) ? .6 : 1;
    ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(246,245,240,.92)'; ctx.strokeText(n.label, n.px, b[1]);
    ctx.fillStyle = '#1d2126'; ctx.fillText(n.label, n.px, b[1]);
  }
  ctx.globalAlpha = 1;
}

/* ---------- filters ---------- */
function apply(keepView = true) {
  const epOk = o => { if (!f.eps.size) return true; for (const e of f.eps) if (o.eps.has(e)) return true; return false; };
  const base = n => f.types.has(n.type) && epOk(n) && (f.now != null ? n.lo != null && n.lo <= f.now && n.hi >= f.y0 : n.lo == null ? f.undated : n.hi >= f.y0 && n.lo <= f.y1);
  for (const n of nodes) { n.on = base(n); n.vd = 0; }
  const seen = new Set();
  for (const l of links) {
    l.on = l.s.on && l.t.on && f.cats.has(l.cat) && epOk(l) && (f.now == null || (l.metadata.start_year ?? 0) <= f.now);
    if (l.on) { const k = l.s.id < l.t.id ? l.s.id + l.t.id : l.t.id + l.s.id; if (!seen.has(k)) { seen.add(k); l.s.vd++; l.t.vd++; } }
  }
  for (const n of nodes) if (n.vd < f.deg) n.on = false;
  for (const l of links) l.on = l.on && l.s.on && l.t.on;
  if (selected && !selected.on) select(null, true);
  if (focus && selected) {
    near = new Set([selected, ...selected.links.filter(l => l.on).flatMap(l => [l.s, l.t])]);
    for (const n of nodes) n.on = near.has(n);
    for (const l of links) l.on = l.on && l.s.on && l.t.on;
  }
  vis = nodes.filter(n => n.on); visLinks = links.filter(l => l.on);
  $('count').textContent = `${vis.length.toLocaleString('en')} of ${nodes.length.toLocaleString('en')} entries, ${visLinks.length.toLocaleString('en')} links`;
  $('empty').hidden = vis.length > 0;
  hover = null; $('tip').hidden = true;
  if (!keepView) fit();
  if (path) showPath(false);
  draw();
}

/* ---------- layout and camera ---------- */
/* timeline: entries from more than three years ago are faded */
const past = n => f.now != null && n.hi < f.now - 3;
const fresh = n => f.now != null && n.type === 'EVENT' && n.lo <= f.now && n.hi >= f.now;

let anim = null;
function moveTo(target, then) {
  if (anim) anim.stop();
  const from = new Map(vis.map(n => [n, [n.x, n.y]]));
  const done = () => { for (const n of nodes) { const p = target.get(n); if (p) { n.x = p[0]; n.y = p[1]; } } draw(); then && then(); };
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return done();
  anim = d3.timer(t => {
    const u = d3.easeCubicInOut(Math.min(1, t / 450));
    for (const [n, a] of from) { const p = target.get(n); if (p) { n.x = a[0] + (p[0] - a[0]) * u; n.y = a[1] + (p[1] - a[1]) * u; } }
    draw();
    if (t >= 450) { anim.stop(); anim = null; done(); }
  });
}
function arrange() {
  const sim = vis.map(n => ({n, x:n.x, y:n.y, r:n.r, fx:focus && n === selected ? 0 : undefined, fy:focus && n === selected ? 0 : undefined}));
  const idx = new Map(sim.map(s => [s.n, s]));
  const pairs = new Map();
  for (const l of visLinks) { const k = l.s.id < l.t.id ? l.s.id + '|' + l.t.id : l.t.id + '|' + l.s.id; pairs.set(k, {source:idx.get(l.s), target:idx.get(l.t)}); }
  const big = sim.length > 400;
  d3.forceSimulation(sim).stop()
    .force('link', d3.forceLink([...pairs.values()]).distance(big ? 45 : 80))
    .force('charge', d3.forceManyBody().strength(big ? -90 : -340).distanceMax(900))
    .force('x', d3.forceX().strength(.07)).force('y', d3.forceY().strength(.09))
    .force('hit', d3.forceCollide(s => s.r + (big ? 4 : 16)))
    .tick(big ? 160 : 260);
  moveTo(new Map(sim.map(s => [s.n, [s.x, s.y]])), fit);
}
/* on phones the detail sheet covers the lower part of the map */
const viewH = () => { const d = $('detail'); if (d.hidden) return H; const b = d.getBoundingClientRect(), c = canvas.getBoundingClientRect(); return b.left < c.right - 1 && b.top < c.bottom && b.top > c.top ? b.top - c.top : H; };
/* height of the controls along the lower edge */
const low = () => viewH() < H ? 0 : H - (document.querySelector('.dock').getBoundingClientRect().top - canvas.getBoundingClientRect().top);
const home = () => moveTo(new Map(nodes.map(n => [n, [n.x0, n.y0]])), fit);
let arranged = false;
const visible = () => vis;
function fit(only) {
  const vis = Array.isArray(only) ? only : visible();
  if (!vis.length || !W) return;
  const xs = vis.map(n => n.x).sort(d3.ascending), ys = vis.map(n => n.y).sort(d3.ascending), q = vis.length > 300 ? .012 : 0;
  const [x0, x1, y0, y1] = [d3.quantile(xs, q), d3.quantile(xs, 1 - q), d3.quantile(ys, q), d3.quantile(ys, 1 - q)];
  const k = Math.min(2.4, Math.min((W - (Array.isArray(only) ? Math.min(300, W * .5) : W < 700 ? 50 : 110)) / Math.max(1, x1 - x0), (viewH() - low() - (W < 700 ? 70 : 90)) / Math.max(1, y1 - y0)));
  go(d3.zoomIdentity.translate(W / 2 - k * (x0 + x1) / 2, (viewH() - low() - 10) / 2 - k * (y0 + y1) / 2).scale(k));
}
const sel = d3.select(canvas);
const zoom = d3.zoom().scaleExtent([.08, 9]).on('zoom', e => { T = e.transform; draw(); });
const go = t => matchMedia('(prefers-reduced-motion: reduce)').matches ? sel.call(zoom.transform, t) : sel.transition().duration(450).call(zoom.transform, t);
const at = e => { const [x, y] = d3.pointer(e, canvas); let best = null, bd = 1e9; const touch = e.pointerType === 'touch' || e.touches;
  for (const n of vis) { const d = Math.hypot(n.px - x, n.py - y) - n.pr; if (d < (touch ? 14 : 5) && d < bd) { bd = d; best = n; } } return best; };
sel.call(d3.drag().container(canvas).subject(e => { const n = at(e.sourceEvent); return n && {n, x:T.applyX(n.x), y:T.applyY(n.y)}; })
  .on('drag', e => { e.subject.n.x = T.invertX(e.x); e.subject.n.y = T.invertY(e.y); $('tip').hidden = true; draw(); }));
sel.call(zoom).on('dblclick.zoom', null);
sel.on('click', e => { if (e.defaultPrevented) return; const n = at(e); if (n) select(n); else if (!focus && !path) select(null); })
  .on('dblclick', e => { const n = at(e); if (n) { select(n); setFocus(true); } })
  .on('pointermove', e => {
    if (e.pointerType === 'touch') return;
    const n = at(e), tip = $('tip');
    canvas.classList.toggle('over', !!n);
    if (n !== hover) { hover = n; draw(); }
    tip.hidden = !n || e.buttons > 0;
    if (n) {
      tip.replaceChildren(el('b', {textContent:n.label}), [SINGULAR[n.type], n.dates.display, n.connections + (n.connections === 1 ? ' connection' : ' connections')].filter(Boolean).join(', '));
      const [x, y] = d3.pointer(e, canvas);
      tip.style.left = Math.min(x + 14, W - tip.offsetWidth - 8) + 'px'; tip.style.top = Math.min(y + 14, H - tip.offsetHeight - 8) + 'px';
    }
  })
  .on('pointerleave', () => { hover = null; $('tip').hidden = true; draw(); });

/* ---------- details ---------- */
const glyph = t => { const c = el('canvas', {width:28, height:28, className:'glyph'}); c.setAttribute('aria-hidden', 'true'); const x = c.getContext('2d'); shape(x, SHAPE[t], 14, 14, 10); x.fillStyle = COLOR[t]; x.fill(); return c; };
const deep = (url, quote) => { const w = quote.trim().split(/\s+/); return /\d(st|nd|rd|th)\b/.test(quote) || w.length < 3 ? url : url + '#:~:text=' + encodeURIComponent(w.slice(0, 8).join(' ').replace(/[.,;:]$/, '')).replace(/-/g, '%2D'); };
const epNo = e => e.episode + (e.episode_to ? '/' + e.episode_to : '');
const epLabel = k => '#' + epNo(episodes.get(k));
const epTitle = e => e.title.replace(/^Episode [\d/&]+\s*[–:-]?\s*/i, '');
const dateNote = d => { const t = d.basis === 'inferred_from_events' ? 'Estimated from the dated events this entry is linked to.' : d.corrected ? 'Year corrected by hand.' : d.calculated?.length ? `Worked out from the wording, not stated as a number: ${d.calculated.join(', ')}.` : ''; return t ? el('p', {className:'note', textContent:t}) : null; };
/* one relation with its quotes; self is the entry the panel is about */
function relation(l, ...self) {
  const link = o => self.includes(o) ? o.label : el('button', {className:'link', type:'button', textContent:o.label, onclick:() => reveal(o)});
  const y = l.metadata.start_year, z = l.metadata.end_year;
  const q = el('details', {}, el('summary', {textContent:l.ev.length > 1 ? `Evidence (${l.ev.length})` : 'Evidence'}));
  for (const v of l.ev) { const k = v.season + ':' + v.episode, e = episodes.get(k); q.append(el('blockquote', {}, `“${v.quote}” `, el('a', {href:deep(e.url, v.quote), target:'_blank', rel:'noopener', textContent:epLabel(k)}))); }
  return el('div', {className:'rel'}, el('p', {}, link(l.s), ` ${l.relation} `, link(l.t), y ? el('small', {textContent:` (${y}${z && z !== y ? '–' + z : ''})`}) : null), q);
}
function select(n, silent) {
  if (n && timer) pause();
  if (n && path) { lastPath = path; path = null; }
  selected = n;
  const box = $('detail'), was = box.hidden;
  if (!n) { box.hidden = true; if (focus && !silent) setFocus(false); focus = silent ? false : focus; if (was !== box.hidden) resize(); draw(); return; }
  const head = el('div', {className:'kind'}, glyph(n.type), SINGULAR[n.type], el('button', {className:'btn', type:'button', textContent:'Close', onclick:() => { if (focus) setFocus(false); select(null); }}));
  const fb = el('button', {className:'btn', type:'button', id:'focusBtn', textContent:focus ? 'Show full graph' : 'Show only its links', onclick:() => setFocus(!focus)});
  const pb = el('button', {className:'btn', type:'button', textContent:'Find a path from here', onclick:() => openPath(n)});
  const back = lastPath && lastPath.stops ? el('button', {className:'btn', type:'button', textContent:'Back to path', onclick:() => { leaveFocus(); path = lastPath; selected = null; showPath(true); }}) : null;
  const plain = t => fold(t).replace(/[^a-z0-9]+/g, ' ').trim(), seenAka = new Set([plain(n.label)]);
  const akas = n.aliases.filter(a => { const p = plain(a); return !seenAka.has(p) && seenAka.add(p); }).slice(0, 8);
  const eps = el('ul', {className:'eplist'});
  for (const a of n.appearances) { const k = a.season + ':' + a.episode, e = episodes.get(k); if (!e) continue;
    const notes = n.notes.filter(x => x.episode === a.episode).map(x => x.text);
    eps.append(el('li', {}, el('a', {href:e.url, target:'_blank', rel:'noopener'}, el('b', {textContent:epLabel(k)}), el('span', {textContent:epTitle(e)})), el('p', {className:'epn', textContent:notes.length ? notes.join(' ') : 'Named in passing.'}))); }
  const seasons = [...new Set(n.appearances.map(a => a.season))];
  box.replaceChildren(...[head, el('h2', {textContent:n.label}), n.dates.display ? el('p', {className:'when', textContent:n.dates.display[0].toUpperCase() + n.dates.display.slice(1)}) : el('p', {className:'when', textContent:'No year given in the transcripts'}),
    dateNote(n.dates), el('p', {className:'desc', textContent:n.description}), akas.length ? el('p', {className:'aka', textContent:'Also called: ' + akas.join(', ')}) : null, el('div', {className:'acts'}, back, fb, pb)].filter(Boolean));
  box.append(el('details', {className:'inEps', open:n.appearances.length <= 3}, el('summary', {textContent:`Season ${seasons.join(', ')}: ${n.appearances.length} episode${n.appearances.length === 1 ? '' : 's'}`}), eps));
  const groups = d3.groups(n.links, l => l.cat).sort((a, b) => b[1].length - a[1].length);
  for (const [cat, ls] of groups) {
    box.append(el('h3', {textContent:`${CATS[cat]} (${ls.length})`}));
    ls.sort((a, b) => (a.metadata.start_year ?? 9999) - (b.metadata.start_year ?? 9999));
    for (const l of ls) box.append(relation(l, n));
  }
  box.hidden = false; box.scrollTop = 0;
  if (was) resize();
  if (focus) { apply(); arrange(); }
  draw();
}
const leaveFocus = () => { if (focus) { focus = false; apply(); home(); } };
function setFocus(on) {
  if (on && !selected) return;
  focus = on; apply();
  const b = $('focusBtn'); if (b) b.textContent = on ? 'Show full graph' : 'Show only its links';
  if (on) { arranged = true; arrange(); } else { arranged = false; home(); }
}
/* open an entry from search or a link, relaxing filters that would hide it */
function reveal(n) {
  if (focus) { selected = n; focus = false; apply(); if (!n.on) loosen(n); focus = true; select(n); return; }
  if (!n.on) loosen(n);
  select(n);
  const k = Math.max(T.k, 1.3);
  go(d3.zoomIdentity.translate(W / 2 - k * n.x, viewH() / 2 - k * n.y).scale(k));
}
function loosen(n) { reset(); if (n.connections < 1) { f.deg = 0; } sync(); apply(); }

/* ---------- controls ---------- */
const count = d3.rollup(nodes, v => v.length, n => n.type), catCount = d3.rollup(links, v => v.length, l => l.cat);
const check = (set, value, text, n, icon) => { const i = el('input', {type:'checkbox', checked:true, onchange:() => { i.checked ? set.add(value) : set.delete(value); apply(); }}); i.dataset.v = value; return el('label', {className:'check'}, i, icon, el('span', {textContent:text}), el('span', {textContent:n.toLocaleString('en')})); };
for (const [t, l] of TYPES) $('types').append(check(f.types, t, l, count.get(t) || 0, glyph(t)));
for (const [c, l] of Object.entries(CATS)) if (catCount.get(c)) $('cats').append(check(f.cats, c, l, catCount.get(c)));
for (const s of g.metadata.seasons) {
  const grid = el('div', {className:'eps'});
  for (const e of s.episodes) { const k = s.season + ':' + e.episode; const b = el('button', {type:'button', textContent:epNo(e), title:epTitle(e), onclick:() => { f.eps.has(k) ? f.eps.delete(k) : f.eps.add(k); sync(); apply(); }}); b.dataset.k = k; b.setAttribute('aria-pressed', 'false'); b.setAttribute('aria-label', `Episode ${epNo(e)}: ${epTitle(e)}`); grid.append(b); }
  $('episodes').append(el('p', {className:'season', textContent:`Season ${s.season}: ${s.title}`}), grid);
}
function sync() {
  for (const i of document.querySelectorAll('#types input')) i.checked = f.types.has(i.dataset.v);
  for (const i of document.querySelectorAll('#cats input')) i.checked = f.cats.has(i.dataset.v);
  for (const b of document.querySelectorAll('.eps button')) b.setAttribute('aria-pressed', f.eps.has(b.dataset.k));
  $('epNote').textContent = f.eps.size === 0 ? 'All episodes shown. Select numbers to narrow.' : f.eps.size === 1 ? epTitle(episodes.get([...f.eps][0])) : `${f.eps.size} episodes selected`;
  $('y0').value = f.y0; $('y1').value = f.y1; $('undated').checked = f.undated; $('deg').value = f.deg; $('degOut').textContent = f.deg;
}
function reset() { f.types = replace(f.types, TYPES.map(t => t[0])); f.cats = replace(f.cats, Object.keys(CATS)); f.eps.clear(); f.y0 = Y0; f.y1 = Y1; f.undated = true; f.deg = 1; stopTime(); }
const replace = (set, vals) => { set.clear(); vals.forEach(v => set.add(v)); return set; };
$('reset').onclick = () => { reset(); sync(); if (focus) { focus = false; const b = $('focusBtn'); if (b) b.textContent = 'Show only its links'; } apply(); home(); };
for (const id of ['y0', 'y1']) { $(id).min = Y0; $(id).max = Y1; $(id).onchange = () => { const v = +$(id).value; f[id] = $(id).value === '' || Number.isNaN(v) ? (id === 'y0' ? Y0 : Y1) : Math.max(Y0, Math.min(Y1, v)); if (f.y0 > f.y1) f[id === 'y0' ? 'y1' : 'y0'] = f[id]; sync(); apply(); }; }
$('undated').onchange = e => { f.undated = e.target.checked; apply(); };
$('deg').oninput = e => { f.deg = +e.target.value; $('degOut').textContent = f.deg; apply(); };
$('zin').onclick = () => sel.transition().duration(200).call(zoom.scaleBy, 1.5);
$('zout').onclick = () => sel.transition().duration(200).call(zoom.scaleBy, 1 / 1.5);
$('fit').onclick = fit;
$('arrange').onclick = arrange;
const drawer = open => { $('filters').classList.toggle('open', open); $('openFilters').setAttribute('aria-expanded', open); (open ? $('closeFilters') : $('openFilters')).focus(); };
$('openFilters').onclick = () => drawer(true); $('closeFilters').onclick = () => drawer(false);

/* ---------- search ---------- */
function searchBox(q, hits, onPick) {
  let found = [], cur = -1;
  const name = hits.id + '-';
  const mark = () => { [...hits.children].forEach((li, i) => { li.setAttribute('aria-selected', i === cur); if (i === cur) li.scrollIntoView({block:'nearest'}); }); cur >= 0 ? q.setAttribute('aria-activedescendant', name + cur) : q.removeAttribute('aria-activedescendant'); };
  const shut = () => { hits.hidden = true; q.setAttribute('aria-expanded', 'false'); };
  const pick = i => { const n = found[i]; if (!n) return; q.value = n.label; shut(); q.blur(); onPick(n); };
  const search = () => {
    const words = fold(q.value.trim()).split(/\s+/).filter(Boolean);
    /* exact name first, then exact alias, whole words, parts of the name, parts of an alias */
    const full = words.join(' '), split = t => t.split(/[^a-z0-9]+/);
    const rank = n => n.fl === full ? 0 : n.key.split(' | ').includes(full) ? 1 : words.every(w => split(n.fl).includes(w)) ? 2 : words.every(w => n.fl.includes(w)) ? 3 : 4;
    found = !words.length ? [] : nodes.filter(n => words.every(w => n.key.includes(w))).map(n => [rank(n), n])
      .sort((a, b) => a[0] - b[0] || b[1].connections - a[1].connections).slice(0, 12).map(x => x[1]);
    cur = found.length ? 0 : -1;
    hits.replaceChildren(...found.map((n, i) => { const li = el('li', {id:name + i, onpointerdown:e => { e.preventDefault(); pick(i); }}, glyph(n.type), el('span', {textContent:n.label}), el('small', {textContent:n.dates.display || SINGULAR[n.type]})); li.setAttribute('role', 'option'); return li; }));
    if (words.length && !found.length) hits.append(el('li', {textContent:'No match. Try another spelling, e.g. Heinrich or Henry.'}));
    hits.hidden = !words.length; q.setAttribute('aria-expanded', !hits.hidden); mark();
  };
  q.oninput = search; q.onfocus = () => { if (q.value) { q.select(); search(); } }; q.onblur = shut;
  q.onkeydown = e => { if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); if (found.length) cur = (cur + (e.key === 'ArrowDown' ? 1 : -1) + found.length) % found.length; mark(); } else if (e.key === 'Enter') pick(cur); else if (e.key === 'Escape') { shut(); e.stopPropagation(); } };
}
const q = $('q');
q.placeholder = `Search a name, e.g. ${d3.greatest(nodes, n => n.connections).label}`;
searchBox(q, $('hits'), reveal);

/* ---------- shortest path ---------- */
/* Fewest steps over the links that pass the filters. Among equally short paths the one through the
   least-connected entries wins, because "both belong to the Holy Roman Empire" says little. */
function route(a, b, avoid) {
  const dist = new Map([[a, 0]]), prev = new Map(), done = new Set(), open = new Set([a]);
  while (open.size) {
    let n = null;
    for (const o of open) if (!n || dist.get(o) < dist.get(n)) n = o;
    if (n === b) { const out = [b]; while (out[0] !== a) out.unshift(prev.get(out[0])); return out; }
    open.delete(n); done.add(n);
    for (const l of n.links) {
      const m = l.s === n ? l.t : l.s;
      if (!l.on || done.has(m) || (avoid.has(m) && m !== b)) continue;
      const d = dist.get(n) + 1 + Math.log1p(m.connections) / 1000;
      if (d < (dist.get(m) ?? Infinity)) { dist.set(m, d); prev.set(m, n); open.add(m); }
    }
  }
  return null;
}
function openPath(from) {
  stopTime(); leaveFocus();
  path = {a:from || selected || null, b:null, avoid:new Set(), stops:null}; selected = null;
  apply(); showPath(true);
  const i = $(path.a ? 'pathB' : 'pathA'); i.focus();
}
function closePath() { path = lastPath = null; $('detail').hidden = true; resize(); }
function showPath(move) {
  const p = path, box = $('detail'), was = box.hidden, top = box.scrollTop;
  p.stops = p.a && p.b && p.a !== p.b ? route(p.a, p.b, p.avoid) : null;
  const end = (key, text) => {
    const i = el('input', {id:'path' + key.toUpperCase(), type:'search', autocomplete:'off', value:p[key] ? p[key].label : '', placeholder:'Type a name'}), u = el('ul', {id:'hits' + key.toUpperCase(), className:'hits', hidden:true});
    for (const [k, v] of [['role', 'combobox'], ['aria-expanded', 'false'], ['aria-controls', u.id], ['aria-autocomplete', 'list']]) i.setAttribute(k, v);
    u.setAttribute('role', 'listbox'); u.setAttribute('aria-label', text);
    searchBox(i, u, n => { p[key] = n; p.avoid.clear(); if (!n.on) loosen(n); showPath(true); if (key === 'a' && !p.b) $('pathB').focus(); });
    return el('div', {className:'pick'}, el('label', {htmlFor:i.id, textContent:text}), i, u);
  };
  box.replaceChildren(el('div', {className:'kind'}, 'Shortest path', el('button', {className:'btn', type:'button', textContent:'Close', onclick:closePath})),
    el('div', {className:'ends'}, end('a', 'From'), end('b', 'To')));
  if (p.a && p.b) {
    const n = p.stops && p.stops.length - 1;
    box.append(el('h2', {textContent:p.a === p.b ? 'Pick two different entries' : p.stops ? `${n} step${n === 1 ? '' : 's'}` : 'No path found'}));
    if (!p.stops && p.a !== p.b) box.append(el('p', {textContent:p.avoid.size ? 'Every remaining route runs through an entry you left out.' : 'No chain of links joins these two with the current filters.'}));
  } else box.append(el('p', {className:'note', textContent:'Pick two entries to see how the podcast links them. Only links that pass the filters count.'}));
  if (p.avoid.size) box.append(el('p', {className:'note'}, 'Left out: ' + [...p.avoid].map(n => n.label).join(', ') + '. ', el('button', {className:'link', type:'button', textContent:'Use them again', onclick:() => { p.avoid.clear(); showPath(true); }})));
  if (p.stops) {
    const list = el('ol', {className:'steps'});
    p.stops.forEach((n, i) => {
      const li = el('li', {}, el('div', {className:'stop'}, glyph(n.type), el('button', {className:'link', type:'button', textContent:n.label, onclick:() => reveal(n)}),
        i && i < p.stops.length - 1 ? el('button', {className:'link small', type:'button', textContent:'Leave out', ariaLabel:'Find a path without ' + n.label, onclick:() => { p.avoid.add(n); showPath(true); }}) : null));
      const m = p.stops[i + 1];
      if (m) li.append(el('div', {className:'hop'}, ...n.links.filter(l => l.on && (l.s === m || l.t === m)).sort((x, y) => (x.metadata.start_year ?? 9999) - (y.metadata.start_year ?? 9999)).map(l => relation(l, n, m))));
      list.append(li);
    });
    box.append(list);
  }
  box.hidden = false; box.scrollTop = move ? 0 : top;
  if (was) resize();
  if (move && p.stops) fit(p.stops);
  draw();
}
$('openPath').onclick = () => openPath();

/* ---------- timeline ---------- */
const slide = $('slide');
let timer = null;
/* default range: the shortest span that holds 85% of the dated events */
const SPAN = (() => {
  const ys = nodes.filter(n => n.type === 'EVENT' && n.lo != null).map(n => n.lo).sort(d3.ascending), k = Math.ceil(ys.length * .85) - 1;
  if (ys.length < 5) return [Y0, Y1];
  let best = [ys[0], ys[k]];
  for (let i = 0; i + k < ys.length; i++) if (ys[i + k] - ys[i] < best[1] - best[0]) best = [ys[i], ys[i + k]];
  return best[1] > best[0] ? best : [Y0, Y1];
})();
function setYear(y) {
  f.now = y; slide.value = y; $('now').textContent = y;
  apply();
  const ev = nodes.filter(n => fresh(n) && f.types.has('EVENT') && (!f.eps.size || [...f.eps].some(e => n.eps.has(e)))).sort((a, b) => (a.hi - a.lo) - (b.hi - b.lo) || b.connections - a.connections);
  $('news').textContent = ev.length ? ev.map(n => n.label.replace(/ \(\d{3,4}(–\d{2,4})?\)$/, '')).join(', ') : 'No dated event this year';
}
function pause() { clearInterval(timer); timer = null; $('play').textContent = 'Play'; }
function play() {
  if (+slide.value >= +slide.max) setYear(+slide.min);
  const tick = () => { if (+slide.value >= +slide.max) return pause(); setYear(+slide.value + 1); };
  clearInterval(timer); timer = setInterval(tick, +$('speed').value); $('play').textContent = 'Pause';
}
function startTime() {
  if (path) closePath();
  leaveFocus(); select(null);
  /* the year filter, when set, decides the range */
  slide.min = f.y0 > Y0 ? f.y0 : SPAN[0]; slide.max = f.y1 < Y1 ? f.y1 : SPAN[1];
  $('time').hidden = false; $('openTime').setAttribute('aria-pressed', 'true');
  setYear(+slide.max); fit(); setYear(+slide.min); play(); $('play').focus();
}
function stopTime() {
  if (f.now == null) return;
  pause(); f.now = null; $('time').hidden = true; $('openTime').setAttribute('aria-pressed', 'false');
}
$('openTime').onclick = () => { if (f.now == null) startTime(); else { stopTime(); apply(); fit(); } };
$('closeTime').onclick = () => { stopTime(); apply(); fit(); $('openTime').focus(); };
$('play').onclick = () => timer ? pause() : play();
slide.oninput = () => { pause(); setYear(+slide.value); };
$('speed').onchange = () => { if (timer) play(); };
addEventListener('keydown', e => { if (e.key === 'Escape' && document.activeElement !== q) { if ($('filters').classList.contains('open')) drawer(false); else if (path) closePath(); else if (focus) setFocus(false); else if (selected) select(null); else if (f.now != null) $('closeTime').click(); } });

function resize() {
  const b = canvas.parentElement.getBoundingClientRect(), dpr = devicePixelRatio || 1;
  W = b.width; H = b.height; canvas.width = W * dpr; canvas.height = H * dpr; zoom.extent([[0, 0], [W, H]]); draw();
}
let last = 0;
new ResizeObserver(() => { const first = !last; last = 1; resize(); if (first) fit(); }).observe(canvas.parentElement);
for (const n of nodes) { n.x = n.x0; n.y = n.y0; }
sync(); apply();
document.fonts.ready.then(() => { for (const n of nodes) { delete n.w14; delete n.w16; } draw(); });
window.hotg = {nodes, links, state:() => ({visible:vis.length, links:visLinks.length, selected:selected && selected.label, focus, year:f.now, path:path && path.stops ? path.stops.map(n => n.label) : null}), reveal, at:l => { const n = nodes.find(n => n.label === l); return n && [n.px, n.py]; }};
})();
