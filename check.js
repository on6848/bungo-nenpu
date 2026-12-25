// 全ページのはみ出し・画像の欠け・スクリプトの誤りを調べる。node check.js（playwright が必要）
const {chromium} = require('playwright'), fs = require('fs');
(async () => {
  const b = await chromium.launch(), F = ['index.html', ...fs.readdirSync('p').map(f => 'p/' + f)], bad = [];
  const run = async (width, list) => { const p = await b.newPage({viewport: {width, height: 900}, reducedMotion: 'reduce'});  p.setDefaultTimeout(120000); await p.route(/cyberjapandata/, r => r.abort()); let at = ''; p.on('pageerror', e => bad.push([at, width, e.message]));
    for (const f of list) { at = f; await p.goto('file://' + __dirname + '/' + f, {timeout: 120000}); await p.evaluate(() => document.querySelectorAll('img').forEach(i => i.loading = 'eager')); await p.waitForLoadState('load', {timeout: 120000}); await p.waitForTimeout(150);
      const r = await p.evaluate(() => [document.documentElement.scrollWidth - innerWidth, [...document.querySelectorAll('img')].filter(i => /img\//.test(i.getAttribute('src')) && i.complete && !i.naturalWidth).length]); if (r[0] > 0 || r[1]) bad.push([f, width, r]); } };
  await Promise.all([1280, 390].flatMap(w => [0, 1, 2].map(k => run(w, F.filter((_, i) => i % 3 === k)))));   // 画面幅ごとに 3 つに分けて同時に調べる
  console.log('ページ', F.length, '不備', bad.length, bad.slice(0, 5)); await b.close(); process.exit(bad.length ? 1 : 0);
})();
