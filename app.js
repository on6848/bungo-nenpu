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
  for (const p of D.p) { const s = p.n ? 20 : 13;
    mk[p.i] = L.marker(p.g, {icon: L.divIcon({className: 'pt' + (p.n ? '' : ' t'), html: p.n || '', iconSize: [s, s], iconAnchor: [s / 2, s * 1.2], tooltipAnchor: [0, -s * 1.2]}), title: p.t + '（' + p.y + '）', alt: p.t}).addTo(m).on('click', () => document.querySelector(`[data-s="${p.i}"]`)?.scrollIntoView({block: 'center'})); }
  return {m, mk, w: L.layerGroup().addTo(m), v: L.layerGroup().addTo(m), tk: D.m[+el.dataset.m][0] === '東京'};
});
// 1 つ前の住まいのピンを薄く塗り、そこから今の場所までを濃い線で結ぶ
let pv = null;
function before(i) {
  const k = D.p.findIndex(p => p.i === i), b = D.p.slice(0, k).filter(p => p.n).pop();
  for (const {mk, v} of maps) { if (pv) mk[pv.i].getElement()?.classList.remove('pv'); v.clearLayers(); if (!b) continue;
    mk[b.i].getElement()?.classList.add('pv'); L.polyline([b.g, D.p[k].g], {color: '#1f4e79', weight: 3, interactive: false}).addTo(v); }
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
  before(+el.dataset.s); ward(D.p.find(p => p.i == el.dataset.s).w);
  // 海外の項目では、日本と東京の地図を、世界とその地域の地図に替える
  const r = D.p.find(p => p.i == el.dataset.s).r, W = D.m.some(m => m[2] === 'w'), box = document.querySelectorAll('.mp');
  box[0].parentNode.classList.toggle('ab', !!r); D.m.forEach((m, i) => { box[i].hidden = m[2] === 'w' ? false : r && W ? m[2] !== r : m[2] !== 'd'; });
  cur = el;
}
// 読んでいる年と年齢、その年までに撮られた写真を見出しの帯に出す
const here = document.querySelector('.here'), yrs = [...document.querySelectorAll('.yr')];
here.innerHTML = `<img alt="" width="34" height="42"><b>${D.n}</b><span></span>`;
function head() { let s; for (const x of yrs) { if (!x.offsetParent) continue; if (x.getBoundingClientRect().top <= innerHeight * .4) s = x; else break; }
  const v = document.body.dataset.v; here.hidden = v === 'life'; if (v === 'life') return; if (!s) s = yrs.find(x => x.offsetParent) || yrs[0]; const y = +s.id.slice(1), p = D.a.filter(a => a[0] <= y).pop(), src = '../img/' + (p ? p[2] : D.f), img = here.firstChild;
  if (img.getAttribute('src') !== src) img.src = src; here.lastChild.textContent = y + '年' + (y <= D.e ? `・${y - D.y}歳` : ''); }
document.querySelector('.ctx input')?.addEventListener('change', e => document.body.classList.toggle('noctx', !e.target.checked));
let q = false; function tick() { q = false; head(); const y = innerHeight * (innerWidth <= 860 ? .55 : .4); let a = items.find(i => i.offsetParent); if (!a) return; for (const i of items) { if (!i.offsetParent) continue; if (i.getBoundingClientRect().top <= y) a = i; else break; } if (a) show(a); }
addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(tick); } }, {passive: true}); addEventListener('resize', tick); addEventListener('view', tick); tick();
// 畳んだ作品は、初めて開いたときに組み立てる（数百件ある人のページを速く開くため）
for (const d of document.querySelectorAll('.more details')) d.addEventListener('toggle', () => { const s = d.querySelector('script'); if (s) { const o = document.createElement('ol'); o.innerHTML = s.textContent; s.replaceWith(o); } });
