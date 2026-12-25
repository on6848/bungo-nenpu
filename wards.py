"""東京の昔の区・町村と今の区市の境界 wards.json を作る。要 shapely・pyshp。実行: python3 wards.py <国土数値情報 N03 の 1920 年版と 2024 年版を展開したフォルダー>
出典: 国土交通省 国土数値情報「行政区域」1920 年版・2024 年版（東京）"""
import sys, json, os, collections, shapefile
from shapely.geometry import shape, Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import coverage_simplify, set_precision
D = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__))
NOW = dict(zip(range(13101, 13124), '千代田 中央 港 新宿 文京 台東 墨田 江東 品川 目黒 大田 世田谷 渋谷 中野 杉並 豊島 北 荒川 板橋 練馬 足立 葛飾 江戸川'.split()))
def w35(gun, name, code):   # 1932 年 10 月に東京市へ入った町村が、どの区になったか
    if gun == '東京市': return name
    n = name[:-1]
    s = {13109: '荏原' if n == '荏原' or n == '平塚' else '品川', 13111: '蒲田' if n in ('蒲田', '矢口', '六郷', '羽田') else '大森', 13117: '滝野川' if n[1:] == '野川' else '王子', 13104: '淀橋', 13107: '向島', 13108: '城東', 13120: '板橋'}
    return s.get(code, NOW[code]) + '区'
r = shapefile.Reader(f'{D}/N03-200101_13_GML/N03-200101_13-g_AdministrativeBoundary', encoding='cp932'); G = collections.defaultdict(list); M = {}
for s in r.iterShapeRecords():
    _, _, gun, name, a, z, code = s.record; g = shape(s.shape.__geo_interface__).buffer(0)
    if not gun and name != '八王子市' or g.centroid.y < 35.4: continue
    k = name if gun == '東京市' or not gun else gun + name; G[k].append(g); M[k] = (gun, name, str(a)[:10], str(z)[:10], int(code))
U = {k: unary_union(v) for k, v in G.items()}; ks = list(U)
simp = lambda gs, t: list(coverage_simplify(gs, t))
U = dict(zip(ks, simp([U[k] for k in ks], .0004)))
def rings(g): return [[[round(y, 5), round(x, 5)] for x, y in p.exterior.coords] for p in sorted(g.geoms if isinstance(g, MultiPolygon) else [g], key=lambda p: -p.area) if isinstance(p, Polygon) and p.area > 2e-6]
join = lambda f: {t: unary_union([U[k].buffer(1e-6) for k in ks if f(k) == t]) for t in dict.fromkeys(map(f, ks)) if t}
city = lambda k: M[k][4] in NOW   # 今の 23 区に入る区・町村
o35 = join(lambda k: w35(M[k][0], M[k][1], M[k][4]) if city(k) else None); o23 = join(lambda k: NOW[M[k][4]] + '区' if city(k) else None)
now = collections.defaultdict(list)
for f in json.load(open(f'{D}/N03-20240101_13_GML/N03-20240101_13.geojson'))['features']:
    p = f['properties']; g = shape(f['geometry']).buffer(0); n = p.get('N03_004') or ''
    if g.centroid.y > 35.4 and n and n != '所属未定地': now[n].append(g)
nk = list(now); now = dict(zip(nk, simp([unary_union(now[k]) for k in nk], .0004)))
lab = lambda g: [round(v, 5) for v in (lambda p: (p.y, p.x))(max(g.geoms, key=lambda p: p.area).representative_point() if isinstance(g, MultiPolygon) else g.representative_point())]
out = {'old': {k: {'a': M[k][2], 'z': M[k][3], 'g': rings(U[k])} for k in ks},
       'w35': {k: {'now': sorted({NOW[M[q][4]] + '区' for q in ks if city(q) and w35(M[q][0], M[q][1], M[q][4]) == k}), 'c': lab(g), 'g': rings(g)} for k, g in o35.items()},
       'w23': {k: {'c': lab(g), 'g': rings(g)} for k, g in o23.items()}, 'now': {k: {'g': rings(g)} for k, g in now.items()}}
assert len(o35) == 35 and len(o23) == 23, (len(o35), sorted(o35), len(o23))
json.dump(out, open(f'{H}/wards.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print({k: len(v) for k, v in out.items()}, os.path.getsize(f'{H}/wards.json') // 1024, 'KB')
c = collections.defaultdict(list)
for k, v in out['w35'].items():
    for n in v['now']: c[n].append(k)
print(dict(c)); print([k for k in ks if city(k) and M[k][0] != '東京市' and M[k][4] in (13109, 13111, 13117, 13107, 13108)])
print(sum(city(k) and M[k][0] != '東京市' for k in ks))
