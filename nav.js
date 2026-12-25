// 下のメニュー：1 つのページを画面に分け、アドレスの # で切り替える（戻るボタンと、年を指すリンク #y1905 も使える）
// <body> の直後で読み込み、最初の表示の前に画面を決める。スクリプトが動かない環境では全部が 1 ページに並ぶ
const VIEWS = document.body.dataset.views.split(' '), POS = {};
const viewOf = () => { const h = location.hash.slice(1); return VIEWS.includes(h) ? h : /^y\d+$/.test(h) && VIEWS.includes('nenpu') ? 'nenpu' : VIEWS[0]; };
document.body.dataset.v = viewOf();
if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
addEventListener('DOMContentLoaded', () => {
  const A = [...document.querySelectorAll('.tabs a')], mark = v => A.forEach(a => a.hash === '#' + v ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  function go() {
    const v = viewOf(), old = document.body.dataset.v; document.body.dataset.v = v; mark(v);
    const y = /^#y\d+$/.test(location.hash) && document.getElementById(location.hash.slice(1));
    if (y) y.scrollIntoView(); else if (v !== old) scrollTo(0, POS[v] || 0);
    dispatchEvent(new Event('view'));
  }
  addEventListener('scroll', () => { POS[document.body.dataset.v] = scrollY; }, {passive: true});
  addEventListener('hashchange', go); mark(viewOf());
  // 見ている画面のメニューを押したら、その画面の先頭へ戻る
  for (const a of A) a.addEventListener('click', e => { if (a.hash === '#' + document.body.dataset.v) { e.preventDefault(); scrollTo(0, 0); } });
  addEventListener('load', () => { if (/^#y\d+$/.test(location.hash)) go(); });
});
