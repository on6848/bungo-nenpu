// 潮流を押すと、その期間を縦の帯で示し、出典が名を挙げる文豪と時期の根拠を開く
const PP = document.querySelector('.ppl'), S = document.querySelector('.shade'), B = [...document.querySelectorAll('.trend button')];
for (const b of B) b.addEventListener('click', () => {
  const on = b.getAttribute('aria-pressed') !== 'true', [x, d] = b.dataset.x.split(',');
  for (const c of B) { c.setAttribute('aria-pressed', c === b && on); c.nextElementSibling.hidden = !(c === b && on); }
  S.hidden = !on; Object.assign(S.firstChild.style, {left: x + '%', width: d + '%'});
});
// 町の地図：地図は画面に固定し、読んでいる町（か、ポインターを置いた町）のピンを塗って名前を出す
for (const T of document.querySelectorAll('.town')) {
  const li = [...T.querySelectorAll('li')], G = li.map(l => l.dataset.g.split(',').map(Number)), pin = [], sp = matchMedia('(max-width:860px)'); let cur = -1;
  const m = L.map(T.querySelector('.map'), {zoomSnap: .1, zoomControl: false, attributionControl: false, dragging: false, scrollWheelZoom: false, doubleClickZoom: false, touchZoom: false, boxZoom: false, keyboard: false}).setView(G[0], 10);
  L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png', {maxZoom: 18}).addTo(m);
  function on(i) { if (i === cur) return; for (const [k, v] of [[cur, false], [i, true]]) if (k >= 0) { li[k].classList.toggle('on', v); pin[k].getElement()?.classList.toggle('on', v); if (v) pin[k].bindTooltip(li[k].querySelector('h3').firstChild.data, {permanent: true, direction: 'top', offset: [0, -2], className: 'cur'}); else pin[k].unbindTooltip(); } cur = i; }
  function read() { if (!T.offsetWidth) return; const y = innerHeight * (sp.matches ? .62 : .3); let k = 0; li.forEach((l, i) => { if (l.getBoundingClientRect().top <= y) k = i; }); on(k); }
  function draw() { if (!T.offsetWidth) return; m.invalidateSize({animate: false}); m.fitBounds(L.latLngBounds(G), {paddingTopLeft: [26, 60], paddingBottomRight: [26, 18], animate: false}); read(); }   // ほかの画面を見ている間は大きさが 0 なので、表示されたときに描く
  G.forEach((g, i) => { const s = Math.sqrt(li[i].dataset.c) * 10 + 8; pin[i] = L.marker(g, {icon: L.divIcon({className: 'pt', html: li[i].dataset.c, iconSize: [s, s], iconAnchor: [s / 2, s * 1.2], tooltipAnchor: [0, -s * 1.2]}), alt: li[i].querySelector('h3').textContent}).addTo(m).on('mouseover', () => on(i)).on('click', () => { li[i].scrollIntoView({block: sp.matches ? 'center' : 'start'}); on(i); }); li[i].addEventListener('mouseenter', () => on(i)); li[i].addEventListener('focusin', () => on(i)); });
  new ResizeObserver(draw).observe(T.querySelector('.map')); addEventListener('scroll', read, {passive: true});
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
