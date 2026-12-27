"""地図に重ねる今の都道府県の境界 pref.js を作る: python3 pref.py <bounds.py が取得したファイルのフォルダー>
出典は bounds.py と同じ（『歴史的行政区域データセットβ版』CODH作成、CC BY 4.0）"""
import sys, json, os
from bounds import load, rings, thin, PREF, NOW
import bounds
bounds.C = sys.argv[1]; out = []
for code, name in enumerate(PREF, 1):
    load(NOW, code); j = json.load(open(os.path.join(bounds.C, f'{NOW}/{code:02}/{code:02}_city.{"i" if code == 13 else "l"}.topojson'.replace('/', '_')), encoding='utf-8'))
    T = j.get('transform'); arcs = []
    for a in j['arcs']:
        x = y = 0; o = []
        for p in a:
            if T: x += p[0]; y += p[1]; o.append((y * T['scale'][1] + T['translate'][1], x * T['scale'][0] + T['translate'][0]))
            else: o.append((p[1], p[0]))
        arcs.append(o)
    R = rings(next(iter(j['objects'].values()))['geometries'], arcs)
    size = lambda r: max(max(p[k] for p in r) - min(p[k] for p in r) for k in (0, 1))
    out.append([name, [q for q in (thin(r, .0012) for r in R if size(r) > .03) if len(q) > 3]])
assert len(out) == 47 and all(r for _, r in out)
js = """// 今の都道府県の境界。pref.py が作る
const PREFS = DATA;
// 地図に県境を一点鎖線で重ねる（日本全体の地図では省く）。返す関数に場所 g を渡すと、その都道府県の外側を灰色にして名前を返す。
// 拡大した地図では境界が画面の外になるので、右上の小さな図に、都道府県の形・見ている範囲（枠）・今の場所（点）を示す
function prefLines(m) {
  const lines = L.layerGroup(), st = {color: '#4b5563', weight: 1.6, dashArray: '9 3 2 3', fill: false, interactive: false};
  for (const [, rs] of PREFS) for (const r of rs) L.polyline(r, st).addTo(lines);
  const on = L.layerGroup().addTo(m), inside = (g, r) => r.reduce((c, a, i) => { const b = r[(i + 1) % r.length]; return (a[1] > g[1]) !== (b[1] > g[1]) && g[0] < (b[0] - a[0]) * (g[1] - a[1]) / (b[1] - a[1]) + a[0] ? !c : c; }, false);
  const box = L.control({position: 'topright'}); box.onAdd = () => L.DomUtil.create('div', 'loc'); box.addTo(m);
  let cur = null, at = null;
  function draw() {
    const z = m.getZoom(); on.clearLayers();
    if (cur) L.polygon(z < 8 ? cur[1] : [[[-85, -180], [85, -180], [85, 540], [-85, 540]], ...cur[1]], {color: '#1f2328', weight: z < 8 ? 1.4 : 2.4, dashArray: '9 3 2 3', fillColor: '#374151', fillOpacity: z < 8 ? .22 : .14, interactive: false}).addTo(on);
    z >= 6.5 ? lines.addTo(m) : lines.remove();
    const el = box.getContainer(); el.hidden = !cur || z < 8; if (el.hidden) return;
    const size = r => (Math.max(...r.map(p => p[0])) - Math.min(...r.map(p => p[0]))) * (Math.max(...r.map(p => p[1])) - Math.min(...r.map(p => p[1])));
    const main = cur[1].reduce((a, b) => size(a) > size(b) ? a : b), ys = main.map(p => p[0]), xs = main.map(p => p[1]), k = Math.cos(ys[0] * Math.PI / 180);
    const y0 = Math.min(...ys), y1 = Math.max(...ys), x0 = Math.min(...xs), x1 = Math.max(...xs), s = Math.min(112 / ((x1 - x0) * k), 80 / (y1 - y0));
    const X = v => ((v - x0) * k * s + 3).toFixed(1), Y = v => ((y1 - v) * s + 3).toFixed(1), b = m.getBounds(), w = (x1 - x0) * k * s + 6, h = (y1 - y0) * s + 6;
    const rings = cur[1].map(r => 'M' + r.map(p => X(p[1]) + ' ' + Y(p[0])).join('L') + 'Z').join('');
    el.innerHTML = `<b>${cur[0]}</b><svg width="${w}" height="${h}" role="img" aria-label="${cur[0]}の形と地図の範囲"><path d="${rings}" fill="#fff" stroke="#374151"/><rect x="${X(b.getWest())}" y="${Y(b.getNorth())}" width="${((b.getEast() - b.getWest()) * k * s).toFixed(1)}" height="${((b.getNorth() - b.getSouth()) * s).toFixed(1)}" fill="none" stroke="#1f4e79" stroke-width="1.5"/>${at ? `<circle cx="${X(at[1])}" cy="${Y(at[0])}" r="3" fill="#1f4e79"/>` : ''}</svg>`;
  }
  m.on('moveend zoomend', draw);
  return g => {
    at = g; cur = g && PREFS.find(([, rs]) => rs.filter(r => inside(g, r)).length % 2) || null;
    if (m._loaded) draw(); return cur && cur[0];
  };
}
""".replace('DATA', json.dumps(out, ensure_ascii=False, separators=(',', ':')))
open(f'{os.path.dirname(os.path.abspath(__file__))}/pref.js', 'w', encoding='utf-8').write(js)
print(len(js) // 1024, 'KB')
