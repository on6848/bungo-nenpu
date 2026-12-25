// 共有用の画像 og.png（1200×630）を作る。実行: NODE_PATH=... node og.js
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
(async () => { const im = fs.readFileSync('build.py', 'utf8').match(/'(shoyo [^']+)'/)[1].split(' ').map(s => `<img src="data:image/jpeg;base64,${fs.readFileSync(`img/${s}.jpg`).toString('base64')}">`).join('');
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1200, height: 630}});
  await p.setContent(`<link href="https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@700&display=swap" rel="stylesheet"><style>body{margin:0;background:#fff;font-family:"Shippori Mincho",serif;color:#1f2328}h1{font-size:112px;letter-spacing:.1em;margin:44px 0 40px 40px;line-height:1.2}div{display:grid;grid-template-columns:repeat(11,1fr);gap:6px;padding:0 40px}img{width:100%;aspect-ratio:11/14;object-fit:cover;filter:grayscale(1)}p{font-size:30px;margin:26px 40px}</style><h1>日本近現代文豪年譜</h1><div>${im}</div><p>${im.split('<img').length - 1}人の一生を、地図と写真でたどる</p>`, {waitUntil: 'networkidle'});
  await p.evaluate(() => document.fonts.ready); await p.screenshot({path: 'og.png'}); await b.close(); })();
