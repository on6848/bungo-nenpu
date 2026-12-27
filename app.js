// 1 枚目（日本）の範囲は動かさない。2 枚目は、読んでいる項目の移動が入るいちばん狭い範囲（東京・岩手・札幌など）に替える
const D = JSON.parse(document.getElementById('d').textContent), now = document.querySelector('.now');
const maps = [...document.querySelectorAll('.map')].map(el => {
  let b = D.m[+el.dataset.m][1]; const near = D.m[+el.dataset.m][2] === 'l', m = L.map(el, {zoomSnap: .25, scrollWheelZoom: false, attributionControl: false, zoomControl: false});
  L.control.zoom({position: 'bottomright'}).addTo(m);
  L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png', {minZoom: 0, minNativeZoom: 2, maxZoom: 18}).addTo(m);
  m.setView([(b[0] + b[2]) / 2, (b[1] + b[3]) / 2], 5);
  const fit = () => el.offsetWidth && m.fitBounds([[b[0], b[1]], [b[2], b[3]]], {paddingTopLeft: [26, 60], paddingBottomRight: [26, 18], maxZoom: D.m[+el.dataset.m][2].length > 1 ? 5 : 14, animate: false}); fit(); new ResizeObserver(() => { m.invalidateSize(); fit(); }).observe(el);
  L.polyline(D.p.filter(p => p.n).map(p => p.g), {color: '#4a5561', weight: 1.2, opacity: .55, interactive: false}).addTo(m);
  const mk = {};
  for (const p of D.p) { if (p.m != null) { mk[p.i] = mk[p.m]; continue; } const s = p.q ? 30 : p.n ? 20 : 13, h = s * (p.q ? .5 : 1.2);   // 町まで分からない場所は、点線の丸で「このあたり」を示す
    mk[p.i] = L.marker(p.g, {icon: L.divIcon({className: 'pt' + (p.n ? '' : ' t') + (p.q ? ' q' : ''), html: p.n || '', iconSize: [s, s], iconAnchor: [s / 2, h], tooltipAnchor: [0, -h]}), title: p.t + '（' + p.y + '）', alt: p.t}).addTo(m).on('click', () => { const t = document.querySelector(`[data-s="${p.i}"]`); if (t) scrollBy({top: t.getBoundingClientRect().top - line() + 20}); }); }
  return {m, mk, fit, near, pref: prefLines(m), w: L.layerGroup().addTo(m), v: L.layerGroup().addTo(m), at: -1, tk: D.m[+el.dataset.m][0] === '東京',
    to(k) { if (k == null || k === this.at) return; this.at = k; b = D.l[k][1]; this.tk = D.l[k][0] === '東京'; el.previousSibling.textContent = D.l[k][0]; fit(); }};
});
// 移動の矢印。その項目を初めて読んだときだけ、前の住まいから今の場所まで飛ぶ。最後まで見せた項目では、次から止まった矢印を出す
const seen = new Set(), calm = matchMedia('(prefers-reduced-motion:reduce)'), HEAD = 'M1 2 17 9 1 16 5 9z';
const head_ = (r, s = '') => `<i style="${s}"><svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true" style="rotate:${r}rad"><path d="${HEAD}"/></svg></i>`;
const mark = (v, g, html) => L.marker(g, {interactive: false, keyboard: false, zIndexOffset: 5000, icon: L.divIcon({className: 'ah', iconSize: [0, 0], html})}).addTo(v).getElement();
// 移動手段が分かる移動では、線の上を乗り物が進み、着いた後は矢印の途中に残る。絵は右向きで、左へ進むときは左右を反転する
const wheel = (x, y, r) => `<g class="wh" style="transform-origin:${x}px ${y}px"><circle cx="${x}" cy="${y}" r="${r}"/><path class="o" d="M${x - r} ${y}h${2 * r}M${x} ${y - r}v${2 * r}"/></g>`, man = (x, y) => `<circle cx="${x}" cy="${y}" r="3"/><path class="l" d="M${x} ${y + 3}v8"/>`;
const RIDE = {
  船: '<g class="bob"><path d="M4 18h32l-5 9H9z"/><path d="M11 12h16v6H11z"/><path d="M15 4h5v8h-5z"/></g><path class="bow l" d="M37 21q4 0 5 5M39 17q6 1 7 7"/><path class="sea l" d="M-14 29q3-4 6 0t6 0 6 0 6 0 6 0 6 0 6 0 6 0 6 0 6 0"/>',
  飛行機: '<path d="M39 15q0-2.4-5-2.4h-9L16 1h-4l5 11.6H9L6 8H3l2 7-2 7h3l3-4.6h8L12 29h4l9-11.6h9q5 0 5-2.4z"/>',
  鉄道: '<path d="M3 9h12v14H3zM15 13h20v10H15zM29 6h4v7h-4zM1 6h16v3H1zM35 19l5 6h-5z"/>' + wheel(9, 25, 3.5) + wheel(20, 25, 3.5) + wheel(30, 25, 3.5),
  車: '<path d="M3 15h6l4-8h13l5 8h6v9H3z"/><path class="o" d="M12 14l2.5-5H19v5zM21 9h4l3 5h-7z"/>' + wheel(11, 24, 4) + wheel(30, 24, 4),
  人力車: '<path d="M3 14q0-10 11-11v11h3v6H5z"/><path class="l" d="M16 17h17"/>' + wheel(10, 22, 6) + man(33, 5) + '<path class="l" d="M33 16l-4 10M33 16l5 9"/>',
  馬車: '<path d="M2 6h15v14H2z"/><path class="l" d="M17 17h5"/>' + wheel(6, 24, 4) + wheel(14, 24, 4) + '<path d="M22 14h10l4-8 4 4-4 4v6H22z"/><path class="l" d="M24 19v9M34 19v9"/>',
  徒歩: man(20, 5) + '<path class="l" d="M20 9l-6 5M20 9l6 5"/><g class="sw" style="transform-origin:20px 16px"><path class="l" d="M20 16l-5 12"/></g><g class="ws" style="transform-origin:20px 16px"><path class="l" d="M20 16l5 12"/></g>',
  馬: man(18, 3) + '<path d="M6 13h20l5-8 6 4-5 5v8H6z"/><path class="l" d="M8 20v9M14 20v9M25 20v9M31 20v9M6 14l-4 7"/>'};
const turn = (k, x, y) => k === '飛行機' ? `rotate(${Math.atan2(y, x)}rad)` : x < 0 ? 'scaleX(-1)' : 'none';
const ride_ = (k, x, y, s = '') => `<i class="ride" style="${s}"><svg width="40" height="30" viewBox="0 0 40 30" aria-hidden="true" style="transform:${turn(k, x, y)}">${RIDE[k]}</svg></i>`;
// 進んでいる間だけ、船は波を切って揺れ、車輪は回り、人は足を動かす
function run(e, t) {
  const go = (q, f, d, x) => e.querySelectorAll(q).forEach(p => p.animate(f, {duration: d, iterations: Math.ceil(t / d), ...x}));
  go('.sea', [{transform: 'none'}, {transform: 'translateX(-12px)'}], 500); go('.bow', [{opacity: 0, transform: 'translate(-3px,2px)'}, {opacity: 1, offset: .4}, {opacity: 0, transform: 'translate(-12px,5px)'}], 500);
  go('.bob', [{transform: 'rotate(-3deg)'}, {transform: 'rotate(3deg)'}, {transform: 'rotate(-3deg)'}], 1000); go('.wh', [{transform: 'rotate(0)'}, {transform: 'rotate(360deg)'}], 700);
  go('.sw', [{transform: 'rotate(0)'}, {transform: 'rotate(-45deg)'}, {transform: 'rotate(0)'}], 600); go('.ws', [{transform: 'rotate(0)'}, {transform: 'rotate(45deg)'}, {transform: 'rotate(0)'}], 600);
}
function arrow(m, v, a, b, i, last, two, k) {
  let A = m.latLngToContainerPoint(a), B = m.latLngToContainerPoint(b); const z = m.getSize(), u = A.distanceTo(B);
  if (two && u) { const s = L.point(B.y - A.y, A.x - B.x).multiplyBy(9 / u); A = A.add(s); B = B.add(s); }   // 往復では、行きと帰りが重ならないように、それぞれ進む向きの左へずらして 2 本並べる
  const l = L.polyline([A, B].map(p => m.containerPointToLatLng(p)), {color: '#1f4e79', weight: 3, interactive: false}).addTo(v);
  const c = z.x && L.LineUtil.clipSegment(A, B, L.bounds([0, 0], z)); if (!c) return false;   // 地図の外から来るときは、地図の端から飛ばす
  const [p, q] = c, x = p.x - q.x, y = p.y - q.y, d = Math.hypot(x, y); if (d < 14) return false;
  const h = mark(v, m.containerPointToLatLng(q), head_(Math.atan2(-y, -x))); if (d < (k ? 70 : 40)) return false;
  const at = two ? .4 : .5, c2 = k && mark(v, m.containerPointToLatLng(L.point(q.x + x * at, q.y + y * at)), ride_(k, -x, -y));   // 着いた後の乗り物の位置。往復では、行きと帰りの乗り物が重ならないようにずらす
  if (seen.has(i) || calm.matches) return true;
  const o = {duration: k ? 2200 : 1100, easing: 'ease-in-out'}, e = l.getElement(), n = e.getTotalLength();
  if (c2) { c2.firstChild.animate([{translate: `${x * (1 - at)}px ${y * (1 - at)}px`}, {translate: '0 0'}], o); run(c2, o.duration); }
  if (n) e.animate([{strokeDasharray: `${n} ${n}`, strokeDashoffset: n}, {strokeDasharray: `${n} ${n}`, strokeDashoffset: 0}], o);
  h.firstChild.animate([{translate: `${x}px ${y}px`}, {translate: '0 0'}], o).onfinish = () => last && seen.add(i);
  return true;
}
// 近い移動では、まっすぐだと短くて見えないので、前の住まいから弧を描いて飛ばす。飛び終えたら消す
function hop(m, v, a, b, i, last, k) {
  if (seen.has(i) || calm.matches) return;
  const p = m.latLngToContainerPoint(a), q = m.latLngToContainerPoint(b), x = p.x - q.x, y = p.y - q.y, up = q.y > 90 ? -1 : 1, d = `M${x} ${y}C${x - 60} ${y + up * 85} 60 ${up * 85} 0 0`;
  const h = mark(v, b, `<svg class="hop" width="1" height="1" aria-hidden="true"><path d="${d}" pathLength="1"/></svg>` + (k ? ride_(k, k === '飛行機' ? 1 : -x, 0, `left:0;top:0;offset-path:path('${d}');offset-anchor:center;offset-rotate:${k === '飛行機' ? 'auto' : '0deg'}`) : head_(0, `left:0;top:0;offset-path:path('${d}');offset-anchor:center`))), o = {duration: k ? 2200 : 1100, easing: 'ease-in-out'}; if (k) run(h, o.duration);
  h.firstChild.firstChild.animate([{strokeDasharray: '1 1', strokeDashoffset: 1}, {strokeDasharray: '1 1', strokeDashoffset: 0}], o);
  h.lastChild.animate([{offsetDistance: '0%'}, {offsetDistance: '100%'}], o).onfinish = () => { if (last) seen.add(i); h.remove(); };
}
// 1 区間を、見えている全ての地図に描く
function leg(a, b, i, last, two, k) {
  const w = b[1] - a[1]; if (Math.abs(w) > 180) a = [a[0], a[1] + Math.sign(w) * 360];   // 地球の近い側を通るように、地図の端から入れる
  let far = false, near; for (const {m, v} of maps) { if (!m.getContainer().offsetWidth) continue; const on = arrow(m, v, a, b, i, last, two, k); if (!m.getBounds().contains(b)) continue; if (on) far = true; else near = [m, v]; }   // 移った先が見えている地図だけで判定する
  if (!far && near) hop(...near, a, b, i, last, k);
}
// 来た元（p.f）のピンを薄く塗り、今の場所まで矢印を飛ばす。帰りがある旅（p.b）では、続けて帰りの矢印を飛ばす。通り過ぎただけの項目で飛び終わらないよう、少し留まってから始める
let pv = null, wait;
function before(i) {
  const at = j => D.p.find(p => p.i === j), c = at(i), a = at(c.f), z = at(c.b), still = seen.has(i) || calm.matches;
  for (const {mk, v} of maps) { if (pv) mk[pv.i].getElement()?.classList.remove('pv'); v.clearLayers(); if (a) mk[a.i].getElement()?.classList.add('pv'); }
  pv = a; clearTimeout(wait); const two = !!(a && z) && String(a.g) === String(z.g);
  const back = () => z && leg(c.g, z.g, i, true, two, c.k), go = () => { if (a) leg(a.g, c.g, i, !z, two, c.h); if (still) back(); else if (z) wait = setTimeout(back, a ? (c.h ? 2600 : 1500) : 0); };
  if (still) go(); else wait = setTimeout(go, 300);
}
// 当時の区（実線）と今の区（破線）を東京の地図に重ね、名前を下に書く
function ward(w) {
  for (const x of maps) { x.w.clearLayers(); if (!w || !x.near && !x.tk) continue;
    if (w[0] != null) L.polygon(D.b[w[0]], {color: '#1f4e79', weight: 2.5, fillOpacity: .1, interactive: false}).addTo(x.w);
    L.polygon(D.b[w[2]], {color: '#1f2328', weight: 2, dashArray: '5 5', fill: false, interactive: false}).addTo(x.w); }
  if (!w) return; const s = document.createElement('span'), k = c => `<svg width="22" height="8" aria-hidden="true"><path d="M0 4H22" class="${c}"/></svg>`;
  s.className = 'wd'; s.innerHTML = (w[1] ? `<span>${k('wo')}${w[1]}</span>` : '') + `<span>${k('wn')}今 ${w[3]}</span>`; now.append(s);
}
let cur = null; const items = [...document.querySelectorAll('.it[data-s]')];
function show(el) {
  if (el === cur) return; cur?.classList.remove('on'); el.classList.add('on');
  for (const {mk} of maps) { if (cur) { const o = mk[cur.dataset.s]; o.getElement()?.classList.remove('on'); o.unbindTooltip(); }
    const k = mk[el.dataset.s], p = D.p.find(p => p.i == el.dataset.s); k.getElement()?.classList.add('on'); k.bindTooltip(p.t, {permanent: true, direction: 'top', offset: [0, -2], className: 'cur'}); now.textContent = p.t + '　' + p.y; }
  // 海外の項目では、日本と東京の地図を、世界とその地域の地図に替える
  const P = D.p.find(p => p.i == el.dataset.s), r = P.r, W = D.m.some(m => m[2] === 'w'), box = document.querySelectorAll('.mp');
  box[0].parentNode.classList.toggle('ab', !!r); D.m.forEach((m, i) => { box[i].hidden = m[2] === 'w' ? false : r && W ? m[2] !== r : m[2] !== 'd' && m[2] !== 'l'; });
  for (const x of maps) if (x.near && !r) x.to(P.l);
  for (const x of maps) if (x.m.getContainer().offsetWidth && x.m.getSize().x !== x.m.getContainer().offsetWidth) { x.m.invalidateSize({animate: false}); x.fit(); }   // 隠れていた地図は、表示した時点で大きさを合わせてから矢印を引く
  ward(P.w);
  // 今いる場所の都道府県を塗り、どこまでがその都道府県かを示す
  const pf = maps.map(x => x.pref(!r && P.g)).find(Boolean), k = (c, w) => `<svg width="22" height="8" aria-hidden="true"><path d="M0 4H22" fill="none" stroke="${c}" stroke-width="${w}" stroke-dasharray="9 3 2 3"/></svg>`;
  if (!r) now.insertAdjacentHTML('beforeend', `<span class="wd">${pf ? `<span>${k('#1f2328', 2.4)}今の${pf}</span>` : ''}<span>${k('#4b5563', 1.6)}県境</span></span>`);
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
