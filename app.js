// 地図の範囲は動かさない。読んでいる項目の土地だけを塗って示す（前の位置を覚えなくてよいように）
const D = JSON.parse(document.getElementById('d').textContent), now = document.querySelector('.now');
const maps = [...document.querySelectorAll('.map')].map(el => {
  const b = D.m[+el.dataset.m][1], m = L.map(el, {zoomSnap: .25, scrollWheelZoom: false, attributionControl: false, zoomControl: false});
  L.control.zoom({position: 'bottomright'}).addTo(m);
  L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png', {minZoom: 0, minNativeZoom: 2, maxZoom: 18}).addTo(m);
  m.setView([(b[0] + b[2]) / 2, (b[1] + b[3]) / 2], 5);
  const fit = () => el.offsetWidth && m.fitBounds([[b[0], b[1]], [b[2], b[3]]], {paddingTopLeft: [26, 60], paddingBottomRight: [26, 18], maxZoom: D.m[+el.dataset.m][2].length > 1 ? 5 : 14, animate: false}); fit(); new ResizeObserver(() => { m.invalidateSize(); fit(); }).observe(el);
  L.polyline(D.p.filter(p => p.n).map(p => p.g), {color: '#4a5561', weight: 1.2, opacity: .55, interactive: false}).addTo(m);
  const mk = {};
  for (const p of D.p) { const s = p.q ? 30 : p.n ? 20 : 13, h = s * (p.q ? .5 : 1.2);   // 町まで分からない場所は、点線の丸で「このあたり」を示す
    mk[p.i] = L.marker(p.g, {icon: L.divIcon({className: 'pt' + (p.n ? '' : ' t') + (p.q ? ' q' : ''), html: p.n || '', iconSize: [s, s], iconAnchor: [s / 2, h], tooltipAnchor: [0, -h]}), title: p.t + '（' + p.y + '）', alt: p.t}).addTo(m).on('click', () => { const t = document.querySelector(`[data-s="${p.i}"]`); if (t) scrollBy({top: t.getBoundingClientRect().top - line() + 20}); }); }
  return {m, mk, fit, w: L.layerGroup().addTo(m), v: L.layerGroup().addTo(m), tk: D.m[+el.dataset.m][0] === '東京'};
});
// 移動の矢印。その項目を初めて表示したときだけ、前の住まいから今の場所まで伸びる。最後まで見せた項目では、次から止まった矢印を出す
const seen = new Set(), calm = matchMedia('(prefers-reduced-motion:reduce)');
function arrow(m, v, a, b, i) {
  const l = L.polyline([a, b], {color: '#1f4e79', weight: 3, interactive: false}).addTo(v), p = m.latLngToLayerPoint(a), q = m.latLngToLayerPoint(b), x = p.x - q.x, y = p.y - q.y;
  if (!m.getContainer().offsetWidth || Math.hypot(x, y) < 14) return false;
  const h = L.marker(b, {interactive: false, keyboard: false, zIndexOffset: 5000, icon: L.divIcon({className: 'ah', iconSize: [0, 0], html: `<i><svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true" style="rotate:${Math.atan2(-y, -x)}rad"><path d="M1 2 17 9 1 16 5 9z"/></svg></i>`})}).addTo(v);
  if (seen.has(i) || calm.matches) return true;
  const o = {duration: 1100, easing: 'ease-in-out'}, e = l.getElement(), n = e.getTotalLength(); if (!n) return true;
  e.animate([{strokeDasharray: `${n} ${n}`, strokeDashoffset: n}, {strokeDasharray: `${n} ${n}`, strokeDashoffset: 0}], o);
  h.getElement().firstChild.animate([{translate: `${x}px ${y}px`}, {translate: '0 0'}], o).onfinish = () => seen.add(i);
  return true;
}
// 近すぎて矢印を描けない移動では、今の場所から輪を 1 回広げて、移ったことを示す
function ring(v, g, i) {
  if (seen.has(i) || calm.matches) return;
  const h = L.marker(g, {interactive: false, keyboard: false, zIndexOffset: -500, icon: L.divIcon({className: 'rp', iconSize: [0, 0], html: '<i></i>'})}).addTo(v);
  h.getElement().firstChild.animate([{scale: .3, opacity: 1}, {scale: 1, opacity: 0}], {duration: 1100, easing: 'ease-out'}).onfinish = () => { seen.add(i); h.remove(); };
}
// 1 つ前の住まいのピンを薄く塗り、そこから今の場所までを濃い線で結ぶ
let pv = null;
function before(i) {
  const k = D.p.findIndex(p => p.i === i), b = D.p.slice(0, k).filter(p => p.n).pop();
  let far = false, near;
  for (const {m, mk, v} of maps) { if (pv) mk[pv.i].getElement()?.classList.remove('pv'); v.clearLayers(); if (!b) continue;
    mk[b.i].getElement()?.classList.add('pv'); const on = arrow(m, v, b.g, D.p[k].g, i); if (!m.getContainer().offsetWidth || !m.getBounds().contains(D.p[k].g)) continue;   // 移った先が見えている地図だけで判定する
    if (on) far = true; else near = v; }
  if (!far && near) ring(near, D.p[k].g, i);
  pv = b;
}
// 当時の区（実線）と今の区（破線）を東京の地図に重ね、名前を下に書く
function ward(w) {
  for (const x of maps) { x.w.clearLayers(); if (!w || !x.tk) continue;
    if (w[0]) L.polygon(WARDS[w[0]], {color: '#1f4e79', weight: 2.5, fillOpacity: .1, interactive: false}).addTo(x.w);
    L.polygon(WARDS[w[2]], {color: '#1f2328', weight: 2, dashArray: '5 5', fill: false, interactive: false}).addTo(x.w); }
  if (!w) return; const s = document.createElement('span'), k = c => `<svg width="22" height="8" aria-hidden="true"><path d="M0 4H22" class="${c}"/></svg>`;
  s.className = 'wd'; s.innerHTML = (w[1] ? `<span>${k('wo')}当時 ${w[1]}</span>` : '') + `<span>${k('wn')}今 ${w[3]}</span>`; now.append(s);
}
let cur = null; const items = [...document.querySelectorAll('.it[data-s]')];
function show(el) {
  if (el === cur) return; cur?.classList.remove('on'); el.classList.add('on');
  for (const {mk} of maps) { if (cur) { const o = mk[cur.dataset.s]; o.getElement()?.classList.remove('on'); o.unbindTooltip(); }
    const k = mk[el.dataset.s], p = D.p.find(p => p.i == el.dataset.s); k.getElement()?.classList.add('on'); k.bindTooltip(p.t, {permanent: true, direction: 'top', offset: [0, -2], className: 'cur'}); now.textContent = p.t + '　' + p.y; }
  ward(D.p.find(p => p.i == el.dataset.s).w);
  // 海外の項目では、日本と東京の地図を、世界とその地域の地図に替える
  const r = D.p.find(p => p.i == el.dataset.s).r, W = D.m.some(m => m[2] === 'w'), box = document.querySelectorAll('.mp');
  box[0].parentNode.classList.toggle('ab', !!r); D.m.forEach((m, i) => { box[i].hidden = m[2] === 'w' ? false : r && W ? m[2] !== r : m[2] !== 'd'; });
  for (const x of maps) if (x.m.getContainer().offsetWidth && x.m.getSize().x !== x.m.getContainer().offsetWidth) { x.m.invalidateSize({animate: false}); x.fit(); }   // 隠れていた地図は、表示した時点で大きさを合わせてから矢印を引く
  before(+el.dataset.s); cur = el;
}
// 読んでいる年と年齢、その年までに撮られた写真を見出しの帯に出す
const hero = document.querySelector('.hero'), here = document.querySelector('.here'), yrs = [...document.querySelectorAll('.yr')];
here.innerHTML = `<img alt="" width="34" height="42"><b>${D.n}</b><span></span>`;
// 項目が切り替わる高さ。画面の中央で読んでいる項目が地図に出るように、中央より少し下に置く
const line = () => innerHeight * (innerWidth <= 860 ? .7 : .56);
function head() { let s; for (const x of yrs) { if (!x.offsetParent) continue; if (x.getBoundingClientRect().top <= line()) s = x; else break; }
  here.hidden = hero.getBoundingClientRect().bottom > 54; if (here.hidden) return; if (!s) s = yrs.find(x => x.offsetParent) || yrs[0]; const y = +s.id.slice(1), p = D.a.filter(a => a[0] <= y).pop(), src = '../img/' + (p ? p[2] : D.f), img = here.firstChild;
  if (img.getAttribute('src') !== src) img.src = src; here.lastChild.textContent = y + '年' + (y <= D.e ? `・${y - D.y}歳` : ''); }
document.querySelector('.ctx input')?.addEventListener('change', e => document.body.classList.toggle('noctx', !e.target.checked));
let q = false; function tick() { q = false; head(); const y = line(); let a = items.find(i => i.offsetParent); if (!a) return; for (const i of items) { if (!i.offsetParent) continue; if (i.getBoundingClientRect().top <= y) a = i; else break; } if (a) show(a); }
addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(tick); } }, {passive: true}); addEventListener('resize', tick); tick();
// 畳んだ作品は、初めて開いたときに組み立てる（数百件ある人のページを速く開くため）
for (const d of document.querySelectorAll('.more details')) d.addEventListener('toggle', () => { const s = d.querySelector('script'); if (s) { const o = document.createElement('ol'); o.innerHTML = s.textContent; s.replaceWith(o); } });
// 一覧にいない人物の名前を押すと、説明を出す
const gp = document.createElement('div'); gp.className = 'gp'; gp.popover = 'auto'; document.body.append(gp);
addEventListener('click', e => { const b = e.target.closest('.gl'); if (!b || !gp.showPopover) return; const [t, s, u] = D.g[b.textContent];
  gp.innerHTML = '<b></b><p></p><a target="_blank" rel="noopener"></a>'; gp.children[0].textContent = b.textContent; gp.children[1].textContent = t; gp.children[2].textContent = s; gp.children[2].href = u;
  gp.showPopover(); const r = b.getBoundingClientRect(), h = gp.offsetHeight; gp.style.left = Math.max(8, Math.min(r.left, innerWidth - gp.offsetWidth - 8)) + 'px'; gp.style.top = (r.bottom + h + 8 < innerHeight - 62 ? r.bottom + 6 : r.top - h - 6) + 'px'; });
addEventListener('scroll', () => gp.matches(':popover-open') && gp.hidePopover(), {passive: true});
// 交流のネットワーク図：ポインターを置いた人の線だけを濃く残す
for (const a of document.querySelectorAll('.net a')) { const g = a.closest('svg'), s = a.dataset.n, on = f => () => { g.classList.toggle('dim', f); const near = new Set([s]); for (const l of g.querySelectorAll('line')) { const q = l.dataset.a.split(' '), h = f && q.includes(s); l.classList.toggle('h', h); if (h) q.forEach(x => near.add(x)); } for (const x of g.querySelectorAll('a')) x.classList.toggle('h', f && near.has(x.dataset.n)); };
  a.addEventListener('pointerenter', on(true)); a.addEventListener('focus', on(true)); a.addEventListener('pointerleave', on(false)); a.addEventListener('blur', on(false)); }
