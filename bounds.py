"""年譜の地図に重ねる、当時と今の市区町村の境界 bounds.json を作る。人物や住まいを足したら実行する: python3 bounds.py <取得したファイルを置くフォルダー>
出典: 『歴史的行政区域データセットβ版』（CODH作成） doi:10.20676/00000447 CC BY 4.0（国土数値情報「行政区域データ」、筑波大学「行政界変遷データベース」を利用）
年の選び方: 1920〜1968年は毎年末の境界。それより前は、全国のデータがある最も古い 1920年1月1日の境界"""
import sys, os, json, urllib.request, collections, time
import build as B
C = sys.argv[1] if len(sys.argv) > 1 else '.'; U = 'https://geoshape.ex.nii.ac.jp/city/topojson/'; NOW = B.NOW
PREF = '北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split()
def rings(gs, arcs):
    """区町村の図形の列を、1つの境界の輪の列にする。隣り合う区で共有する線は 2 回現れるので除く。飛び地と穴は区別しない（内外は輪の重なりの偶奇で決める）"""
    q = [r for o in gs if o.get('type') in ('Polygon', 'MultiPolygon') for p in ([o['arcs']] if o['type'] == 'Polygon' else o['arcs']) for r in p]
    if len(gs) == 1: return [[pt for i, a in enumerate(r) for pt in (arcs[a] if a >= 0 else arcs[~a][::-1])[i > 0:]] for r in q]
    n = collections.Counter(a if a >= 0 else ~a for r in q for a in r); L = [arcs[a] if a >= 0 else arcs[~a][::-1] for r in q for a in r if n[a if a >= 0 else ~a] == 1]; out = []
    while L:
        r = list(L.pop())
        while r[0] != r[-1] and (k := next((k for k, l in enumerate(L) if l[0] == r[-1]), None)) is not None: r += L.pop(k)[1:]
        out.append(r)
    return out
MEM = {}
def load(d, code):
    k = f'{d}/{code:02}/{code:02}_city.{"i" if code == 13 else "l"}.topojson'
    if k in MEM: return MEM[k]
    f = os.path.join(C, k.replace('/', '_'))
    if not os.path.exists(f):
        b = urllib.request.urlopen(urllib.request.Request(U + k, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read(); json.loads(b); open(f, 'wb').write(b); time.sleep(.2)
    j = json.load(open(f, encoding='utf-8')); T = j.get('transform'); arcs = []
    for a in j['arcs']:
        x = y = 0; o = []
        for p in a:
            if T: x += p[0]; y += p[1]; o.append((y * T['scale'][1] + T['translate'][1], x * T['scale'][0] + T['translate'][0]))
            else: o.append((p[1], p[0]))
        arcs.append(o)
    G = collections.defaultdict(list)
    for q in next(iter(j['objects'].values()))['geometries']:   # 名前: 東京は区まで、ほかは市まで（ほかの土地の座標は町や市の代表点で、区までは決まらない）
        gun, name = ((q['properties'].get(x) or '') for x in ('N03_003', 'N03_004'))
        if '未定' not in name and gun + name: G[name if gun in ('東京市', '東京都') and name else gun if gun.endswith('市') else gun + name].append(q)
    MEM[k] = G = {n: rings(gs, arcs) for n, gs in G.items()}; return G
def inside(g, r):
    c = False
    for (a, b), (y, z) in zip(r, r[1:] + r[:1]):
        if (b > g[1]) != (z > g[1]) and g[0] < (y - a) * (g[1] - b) / (z - b) + a: c = not c
    return c
def thin(r, e):   # Douglas-Peucker
    keep = {0, len(r) - 1}; st = [(0, len(r) - 1)]
    if r[0] == r[-1]: m = max(range(len(r)), key=lambda i: (r[i][0] - r[0][0]) ** 2 + (r[i][1] - r[0][1]) ** 2); keep.add(m); st = [(0, m), (m, len(r) - 1)]
    while st:
        a, b = st.pop(); (p, q), (u, v) = r[a], r[b]; L = ((u - p) ** 2 + (v - q) ** 2) ** .5 or 1e-12; w = 0; k = None
        for i in range(a + 1, b):
            h = abs((u - p) * (r[i][1] - q) - (v - q) * (r[i][0] - p)) / L
            if h > w: w, k = h, i
        if w > e: keep.add(k); st += [(a, k), (k, b)]
    return [[round(x, 4 if e > .0004 else 5) for x in r[i]] for i in sorted(keep)]
def find(g, d, code):
    for name, rs in load(d, code).items():
        if sum(inside(g, r) for r in rs) % 2:
            s = max(max(p[k] for p in r) - min(p[k] for p in r) for r in rs for k in (0, 1)); e = min(max(s / 250, .0002), .002)   # 大きい市ほど粗くする
            return name, [q for q in (thin(r, e) for r in rs if max(p[0] for p in r) - min(p[0] for p in r) > s / 25) if len(q) > 3]
if __name__ == '__main__':
    shape = {}; at = {}; ids = {}; miss = collections.Counter()
    def put(v):
        k = json.dumps(v[1])
        if k not in ids: ids[k] = len(ids); shape[ids[k]] = v[1]
        return [v[0], ids[k]]
    for n in B.NAMES:
        for s in B.P[n]:
            g = B.geo(s); code = 13 if B.TK(s) else PREF.index(s['pref']) + 1 if s.get('pref') in PREF else 0
            if not g or not code: continue
            t = s['start']; k = f'{g[0]},{g[1]}'
            for d in ({NOW} | ({B.snap(t, code)} if t >= 1889.25 or code == 13 and t >= 1878.84 else set())):
                if f'{k}|{d}' in at: continue
                v = find(g, d, code); miss[d == NOW] += not v
                if v: at[f'{k}|{d}'] = put(v)
        print(n, len(at), len(shape), flush=True)
    json.dump({'at': at, 'g': [shape[i] for i in range(len(shape))]}, open(f'{B.H}/bounds.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('見つからない', dict(miss), os.path.getsize(f'{B.H}/bounds.json') // 1024, 'KB')
    assert B.snap(1932.7, 13) == '19311231' and B.snap(1932.8, 13) == '19321231' and B.snap(1910, 3) == '19200101' and B.snap(1929.3, 3) == '19291231' and B.snap(1969.5, 3) == '19681231'
