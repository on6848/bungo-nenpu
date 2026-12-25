// 表示の検査と撮影。実行: NODE_PATH=... node shot.js <出力先> [slug...]
const {chromium} = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
(async () => {
  const s = http.createServer((q, r) => { const f = path.join(__dirname, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, {'content-type': {'.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.jpg': 'image/jpeg'}[path.extname(f)] || 'application/octet-stream'}); r.end(d); }); }).listen(0);
  const base = `http://localhost:${s.address().port}/`, out = process.argv[2], b = await chromium.launch(); let slugs = process.argv.slice(3);
  for (const [nm, w, h] of [['pc', 1360, 900], ['sp', 390, 844]]) {
    const p = await b.newPage({viewport: {width: w, height: h}}); const err = []; p.on('pageerror', e => err.push(e.message)); p.on('response', r => { if (r.status() >= 400) err.push(r.status() + ' ' + r.url().slice(-40)); });
    for (const g of ['index', ...slugs]) {
      await p.goto(base + (g === 'index' ? 'index.html' : `p/${g}.html`)); await p.waitForTimeout(1300);
      const ov = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
      console.log(nm, g, '横のはみ出し', ov, '高さ', await p.evaluate(() => document.body.scrollHeight), [...new Set(err)].slice(0, 3)); err.length = 0;
      await p.screenshot({path: `${out}/${nm}-${g}-0.png`});
      if (g !== 'index') { await p.evaluate(() => { const i = document.querySelectorAll('.yr'); i[Math.floor(i.length * .45)].scrollIntoView(); }); await p.waitForTimeout(1500); }
      else { await p.evaluate(() => document.querySelectorAll('.town')[0].scrollIntoView()); await p.waitForTimeout(500); }
      await p.screenshot({path: `${out}/${nm}-${g}-1.png`});
    } }
  await b.close(); s.close();
})();
