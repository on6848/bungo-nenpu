// 潮流を押すと、その期間を縦の帯で示し、出典が名を挙げる文豪を残す
const PP = document.querySelector('.ppl'), S = document.querySelector('.shade'), B = [...document.querySelectorAll('.trend button')];
for (const b of B) b.addEventListener('click', () => {
  const on = b.getAttribute('aria-pressed') !== 'true', w = b.dataset.w.split(' ').filter(Boolean), [x, d] = b.dataset.x.split(',');
  for (const c of B) { c.setAttribute('aria-pressed', c === b && on); c.nextElementSibling.hidden = !(c === b && on); }
  S.hidden = !on; Object.assign(S.firstChild.style, {left: x + '%', width: d + '%'});
  PP.classList.toggle('sel', on && w.length > 0); for (const l of PP.children) l.classList.toggle('hit', w.includes(l.dataset.n));
});
// 町の地図：左右（スマートフォンでは下）の一覧と、地図の位置を結ぶ
for (const T of document.querySelectorAll('.town')) {
  const li = [...T.querySelectorAll('li')], G = li.map(l => l.dataset.g.split(',').map(Number)), svg = T.querySelector('svg'), sp = matchMedia('(max-width:860px)');
  if (sp.matches) T.prepend(T.querySelector('.tmap'));
  const m = mk(T.querySelector('.map')), pin = [], line = []; let cur = -1;
  function mk(el) { const m = L.map(el, {zoomSnap: .1, zoomControl: false, attributionControl: false, dragging: false, scrollWheelZoom: false, doubleClickZoom: false, touchZoom: false, boxZoom: false, keyboard: false}); L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png', {maxZoom: 18}).addTo(m); return m; }
  function on(i) { if (i === cur) return; for (const [k, v] of [[cur, false], [i, true]]) if (k >= 0) { li[k].classList.toggle('on', v); line[k]?.classList.toggle('on', v); pin[k].getElement()?.classList.toggle('on', v); if (v) pin[k].bindTooltip(li[k].querySelector('h3').firstChild.data, {permanent: true, direction: 'top', offset: [0, -2], className: 'cur'}); else pin[k].unbindTooltip(); } cur = i; }
  // ピンは下の先端が場所を指すので、引き出し線はピンの頭の中心に付ける
  function head(i) { const p = m.latLngToContainerPoint(G[i]); return {x: p.x, y: p.y - (Math.sqrt(li[i].dataset.c) * 10 + 8) * .707}; }
  function draw() {
    m.invalidateSize({animate: false}); m.fitBounds(L.latLngBounds(G), {paddingTopLeft: sp.matches ? [22, 48] : [46, 68], paddingBottomRight: sp.matches ? [22, 18] : [46, 24], animate: false});
    if (sp.matches) return; untangle(); const o = T.getBoundingClientRect(), q = T.querySelector('.tmap').getBoundingClientRect(); svg.replaceChildren(); line.length = 0;
    const el = (t, a) => { const x = document.createElementNS('http://www.w3.org/2000/svg', t); for (const k in a) x.setAttribute(k, a[k]); return x; }, id = 'm' + svg.parentNode.previousElementSibling.textContent;
    const mask = el('mask', {id, maskUnits: 'userSpaceOnUse', x: 0, y: 0, width: o.width, height: o.height}), g = el('g', {mask: `url(#${id})`}); mask.append(el('rect', {width: o.width, height: o.height, fill: '#fff'}));
    G.forEach((v, i) => { const p = head(i); mask.append(el('circle', {cx: p.x + q.left - o.left, cy: p.y + q.top - o.top, r: Math.sqrt(li[i].dataset.c) * 5 + 6, fill: '#000'})); }); svg.append(mask, g);
    li.forEach((l, i) => { const r = l.getBoundingClientRect(), p = head(i), left = r.left < q.left, x = (left ? r.right : r.left) - o.left, y = r.top - o.top + 17, e = document.createElementNS('http://www.w3.org/2000/svg', 'path'), k = Math.sqrt(l.dataset.c) * 5 + 4, X = p.x + q.left - o.left, Y = p.y + q.top - o.top, z = (left ? q.left : q.right) - o.left, a = Math.atan2(Y - y, X - z);
      e.setAttribute('d', `M${x} ${y}H${z}L${X - Math.cos(a) * k} ${Y - Math.sin(a) * k}`); g.append(e); line[i] = e; if (i === cur) e.classList.add('on'); });
  }
  // 線の交差が最も少なくなるように、町の一覧の場所を 2 つずつ入れ替える
  function untangle() {
    // 一覧の枠の位置を先に測り、並びは計算だけで決めて、最後に 1 回だけ画面へ反映する（入れ替えるたびに測ると、画面の準備に 20 秒以上かかる）
    const q = T.querySelector('.tmap').getBoundingClientRect(), S = li.map((l, i) => { const r = l.getBoundingClientRect(), p = head(i); return {x: r.left < q.left ? 0 : q.width, y: r.top - q.top + 17, px: p.x, py: p.y}; });
    const side = (ax, ay, bx, by, x, y) => Math.sign((bx - ax) * (y - ay) - (by - ay) * (x - ax)), at = li.map((_, i) => i), n = li.length;   // at[i] = 町 i を置く枠
    const cross = (i, j) => { const a = S[at[i]], b = S[at[j]], u = S[i], v = S[j]; return side(a.x, a.y, u.px, u.py, b.x, b.y) !== side(a.x, a.y, u.px, u.py, v.px, v.py) && side(b.x, b.y, v.px, v.py, a.x, a.y) !== side(b.x, b.y, v.px, v.py, u.px, u.py); };
    const part = (i, j) => { let c = cross(i, j) ? 1e6 : 0; for (const k of [i, j]) { c += Math.hypot(S[k].px - S[at[k]].x, S[k].py - S[at[k]].y); for (let m = 0; m < n; m++) if (m !== i && m !== j && cross(k, m)) c += 1e6; } return c; };
    for (let t = 0, more = true; more && t < 8; t++) { more = false; for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { const a = part(i, j); [at[i], at[j]] = [at[j], at[i]]; if (part(i, j) < a - 1e-6) more = true; else [at[i], at[j]] = [at[j], at[i]]; } }
    const hole = li.map(l => { const x = document.createComment(''); l.replaceWith(x); return x; }); at.forEach((s, i) => hole[s].replaceWith(li[i]));
  }
  G.forEach((g, i) => { const s = Math.sqrt(li[i].dataset.c) * 10 + 8; m.setView(g, 10); pin[i] = L.marker(g, {icon: L.divIcon({className: 'pt', html: li[i].dataset.c, iconSize: [s, s], iconAnchor: [s / 2, s * 1.2], tooltipAnchor: [0, -s * 1.2]}), alt: li[i].querySelector('h3').textContent}).addTo(m).on('mouseover', () => on(i)).on('click', () => { on(i); if (sp.matches) li[i].scrollIntoView({block: 'center'}); }); li[i].addEventListener('mouseenter', () => on(i)); li[i].addEventListener('focusin', () => on(i)); });
  new ResizeObserver(draw).observe(T); draw();
  if (sp.matches) addEventListener('scroll', () => { const y = innerHeight * .62; let k = -1; li.forEach((l, i) => { if (l.getBoundingClientRect().top <= y) k = i; }); if (k >= 0) on(k); }, {passive: true});
}
// 名前かよみがなで一覧を絞り、選んだ順に並べる。潮流の区切りは、潮流の順で全員を出すときだけ示す
const F = document.querySelector('.find input'), strip = s => s.replace(/\s/g, ''), O = document.querySelector('.find select'), ALL = [...PP.children];
function list() {
  const w = strip(F.value), v = O.value, val = l => +l.dataset.k.split(',')[v], kana = l => l.querySelector('small').textContent; let g = null, n = 0;
  PP.append(...(v === '' ? ALL : [...ALL].sort((a, b) => a.classList.contains('gh') || b.classList.contains('gh') ? b.classList.contains('gh') - a.classList.contains('gh') : v === 'k' ? kana(a).localeCompare(kana(b), 'ja') : v < 2 ? val(a) - val(b) : val(b) - val(a))));
  for (const l of PP.children) {
    if (l.classList.contains('gh')) { g = l; l.hidden = !!w || v !== ''; continue; }
    const hit = !w || strip(l.querySelector('.nm').textContent).includes(w); l.hidden = !hit; l.querySelector('.sv').textContent = {2: '満' + val(l) + '歳', 3: '住まい ' + val(l) + 'か所', 4: '作品 ' + val(l) + '点'}[v] || '';
    if (hit) { n++; if (g && v === '') g.hidden = false; } }
  F.nextElementSibling.textContent = w ? n + '人' : '';
}
F.addEventListener('input', list); O.addEventListener('change', list); if (O.value || F.value) list();
// 押した人の肖像が、人物のページの肖像まで移動して見える
for (const a of document.querySelectorAll('.ppl a')) a.addEventListener('click', () => { for (const i of document.querySelectorAll('.ppl img')) i.style.viewTransitionName = ''; a.querySelector('img').style.viewTransitionName = 'face'; });
