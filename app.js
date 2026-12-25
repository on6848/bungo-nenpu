// 地図は動かさない。読んでいる項目の土地だけを塗って示す（前の位置を覚えなくてよいように）
const D = JSON.parse(document.getElementById('d').textContent), now = document.querySelector('.now');
const maps = [...document.querySelectorAll('.map')].map(el => {
  const b = D.m[+el.dataset.m][1], m = L.map(el, {zoomSnap: .25, scrollWheelZoom: false, attributionControl: false, zoomControl: false});
  L.control.zoom({position: 'bottomright'}).addTo(m);
  L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png', {minZoom: 0, maxZoom: 18}).addTo(m);
  const fit = () => m.fitBounds([[b[0], b[1]], [b[2], b[3]]], {paddingTopLeft: [26, 60], paddingBottomRight: [26, 18], maxZoom: 14, animate: false}); fit(); new ResizeObserver(() => { m.invalidateSize(); fit(); }).observe(el);
  L.polyline(D.p.filter(p => p.n).map(p => p.g), {color: '#4a5561', weight: 1.2, opacity: .55, interactive: false}).addTo(m);
  const mk = {};
  for (const p of D.p) { const s = p.n ? 20 : 13;
    mk[p.i] = L.marker(p.g, {icon: L.divIcon({className: 'pt' + (p.n ? '' : ' t'), html: p.n || '', iconSize: [s, s], iconAnchor: [s / 2, s * 1.2], tooltipAnchor: [0, -s * 1.2]}), title: p.t + '（' + p.y + '）', alt: p.t}).addTo(m).on('click', () => document.querySelector(`[data-s="${p.i}"]`)?.scrollIntoView({block: 'center'})); }
  return {m, mk};
});
let cur = null; const items = [...document.querySelectorAll('.it[data-s]')];
function show(el) {
  if (el === cur) return; cur?.classList.remove('on'); el.classList.add('on');
  for (const {mk} of maps) { if (cur) { const o = mk[cur.dataset.s]; o.getElement()?.classList.remove('on'); o.unbindTooltip(); }
    const k = mk[el.dataset.s], p = D.p.find(p => p.i == el.dataset.s); k.getElement()?.classList.add('on'); k.bindTooltip(p.t, {permanent: true, direction: 'top', offset: [0, -2], className: 'cur'}); now.textContent = p.t + '　' + p.y; }
  cur = el;
}
let q = false; function tick() { q = false; const y = innerHeight * (innerWidth <= 860 ? .55 : .4); let a = items[0]; for (const i of items) { if (i.getBoundingClientRect().top <= y) a = i; else break; } if (a) show(a); }
addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(tick); } }, {passive: true}); addEventListener('resize', tick); tick();
