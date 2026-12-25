// 入口の下のメニュー：1 つのページを画面に分け、アドレスの # で切り替える（戻るボタンも使える）。「places-o」は、場所の画面の「東京以外」
// <body> の直後で読み込み、最初の表示の前に画面を決める。スクリプトが動かない環境では全部が 1 ページに並ぶ
const VIEWS = document.body.dataset.views.split(' '), POS = {}, BD = document.body.dataset;
const set = () => { const [v, s = ''] = location.hash.slice(1).split('-'); BD.v = VIEWS.includes(v) ? v : VIEWS[0]; BD.sub = s; return '#' + BD.v + (s && '-' + s); };
let at = set();
if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
addEventListener('DOMContentLoaded', () => {
  const A = [...document.querySelectorAll('.tabs a, .seg a')], mark = () => A.forEach(a => (a.parentNode.className === 'seg' ? a.hash === at : a.hash === '#' + BD.v) ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  addEventListener('scroll', () => { POS[at] = scrollY; }, {passive: true});
  addEventListener('hashchange', () => { const old = at; at = set(); mark(); if (at !== old) scrollTo(0, POS[at] || 0); dispatchEvent(new Event('view')); });
  // 見ている画面のメニューを押したら、その画面の先頭へ戻る
  for (const a of A) a.addEventListener('click', e => { if (a.hash === at) { e.preventDefault(); scrollTo(0, 0); } });
  mark();
});
