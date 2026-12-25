"""文豪の年譜サイトを作る。データは ~/bungo-relations-data（公開リポジトリ）を読む。実行: python3 build.py（自己検査は python3 build.py test）"""
import json, os, re, sys, math, glob, collections, html
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.expanduser(os.environ.get('BUNGO_DATA', '~/bungo-relations-data'))
J = lambda f: json.load(open(f'{D}/{f}', encoding='utf-8')); e = lambda s: html.escape(str(s or ''))
SLUG = dict(zip('坪内逍遥 森鷗外 夏目漱石 正岡子規 尾崎紅葉 国木田独歩 田山花袋 島崎藤村 樋口一葉 永井荷風 金田一京助 志賀直哉 北原白秋 石川啄木 萩原朔太郎 菊池寛 室生犀星 芥川龍之介 宮沢賢治 小林多喜二 太宰治 三島由紀夫'.split(),
    'shoyo ogai soseki shiki koyo doppo katai toson ichiyo kafu kyosuke naoya hakushu takuboku sakutaro kan saisei ryunosuke kenji takiji dazai mishima'.split()))
KANA = dict(zip(SLUG, 'つぼうち しょうよう,もり おうがい,なつめ そうせき,まさおか しき,おざき こうよう,くにきだ どっぽ,たやま かたい,しまざき とうそん,ひぐち いちよう,ながい かふう,きんだいち きょうすけ,しが なおや,きたはら はくしゅう,いしかわ たくぼく,はぎわら さくたろう,きくち かん,むろう さいせい,あくたがわ りゅうのすけ,みやざわ けんじ,こばやし たきじ,だざい おさむ,みしま ゆきお'.split(',')))
R = J('bungo-residences-v2.json'); P = {p['name']: [s for s in p['stays'] if s['start'] is not None] for p in R['people']}; NAMES = list(P)
A, B, C, DD, E_, HH = (J(f'relations/{k}.json') for k in 'ABCDEH')
W = [w for f in sorted(glob.glob(f'{D}/relations/F-*.json')) for w in json.load(open(f, encoding='utf-8'))['works']]
PHOTO = json.load(open(f'{H}/photos.json', encoding='utf-8')) if os.path.exists(f'{H}/photos.json') else {}
ERA = [(1926, '昭和'), (1912, '大正'), (1868, '明治'), (1865, '慶応'), (1864, '元治'), (1861, '文久'), (1860, '万延'), (1854, '安政')]
def wareki(y): a, n = next((a, n) for a, n in ERA if y >= a); return n + ('元' if y == a else str(y - a + 1)) + '年'
def ym(s):   # '1905-01-15' → (1905, '1月15日')
    p = str(s).split('-'); return int(p[0]), (f'{int(p[1])}月' if len(p) > 1 else '') + (f'{int(p[2])}日' if len(p) > 2 else '')
def fy(s): return float(p[0]) + ((int(p[1]) - 1) / 12 if len(p) > 1 else .5) + (int(p[2]) / 366 if len(p) > 2 else 0) if (p := str(s).split('-')) else 0
def span(a, b): return f'{int(a)}年' if int(a) == int(b) else f'{int(a)}〜{int(b)}年'
def stay_date(s):
    p = s.get('start_precision'); y = int(s['start']); m = int((s['start'] - y) * 12 + 1.02)
    return f'{m}月' if p in ('月', '日') else ('頃' if p in ('頃', '季節') else '')
GENERIC = ('東京外', '東京（町名不明）')
def place(s): return s['area'] if s.get('area') and s['area'] not in GENERIC else (s.get('place_name') or (s.get('pref') if s.get('country') in (None, '日本') else s.get('country')) or s.get('area') or '')
def km(a, b): return math.hypot((a[0] - b[0]) * 111, (a[1] - b[1]) * 91)
def geo(s): return (s['town_lat'], s['town_lon']) if s.get('town_lat') else None
def same_town(n, s):
    if s['kind'] != '居住' or not geo(s): return []
    o = {}
    for m, T in P.items():
        if m == n: continue
        for t in T:
            if t['kind'] != '居住' or not geo(t): continue
            if (s['area'] == t['area']) if s['area'] not in GENERIC else (t['area'] in GENERIC and km(geo(s), geo(t)) < 1.2):
                ov = min(s['end'] or s['start'], t['end'] or t['start']) - max(s['start'], t['start']); q = o.get(m)
                if q is None or ov > q[0]: o[m] = (ov, t)
    return sorted(((m, t, ov > 0) for m, (ov, t) in o.items()), key=lambda x: (not x[2], x[1]['start']))
ICON = {'住': '<path d="M3 11 12 4l9 7M5 10v10h14V10M10 20v-6h4v6"/>', '旅': '<path d="M4 8h16v11H4zM9 8V5h6v3M4 13h16"/>', '学': '<path d="M2 9l10-5 10 5-10 5zM6 11v5c3 3 9 3 12 0v-5"/>', '会': '<circle cx="8" cy="8" r="3"/><circle cx="16" cy="8" r="3"/><path d="M2 20c0-5 3-7 6-7s4 1 4 3c0-2 1-3 4-3s6 2 6 7"/>',
        '作': '<path d="M12 6c-3-2-6-2-9-1v14c3-1 6-1 9 1 3-2 6-2 9-1V5c-3-1-6-1-9 1zM12 6v14"/>', '交': '<path d="M3 5h12v8H8l-4 3v-3H3zM17 9h4v8h-1v3l-4-3h-5v-2"/>', '師': '<path d="M4 20h16M6 20V6l6-3 6 3v14M10 10h4M10 14h4"/>', '生': '<circle cx="12" cy="12" r="8"/>', '没': '<circle cx="12" cy="12" r="8"/><path d="M12 7v10M8 11h8"/>'}
ico = lambda k: f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{ICON[k]}</svg>'
def link(n): return f'<a class="who" href="{SLUG[n]}.html"><img src="../img/{SLUG[n]}.jpg" alt="" width="28" height="28" loading="lazy">{e(n)}</a>' if n in SLUG else e(n)
def src(x):
    t = x.get('source_title') or x.get('source') or ''; u = x.get('url') or ''
    if not t and not u: return ''
    body = f'<a href="{e(u)}" target="_blank" rel="noopener">{e(t or u)}</a>' if u.startswith('http') else re.sub(r'(https?://[^\s／、）]+)', r'<a href="\1" target="_blank" rel="noopener">\1</a>', e(t))
    return f'<details class="src"><summary>出典</summary>{body}</details>'
def events(n):
    """年譜の 1 項目 = (時刻, 種類, 見出し, 本文 HTML, 出典 HTML, 滞在の番号)"""
    ev = []
    for i, s in enumerate(P[n]):
        t = same_town(n, s); x = ''
        if t: x = '<p class="same"><b>この町に住んだ文豪</b>' + ''.join(f'<span>{link(m)}<small>{span(u["start"], u["end"] or u["start"])}{"・同じ時期" if ov else ""}</small></span>' for m, u, ov in t) + '</p>'
        flag = '<span class="flag">出典未確認</span>' if '利用者提供' in (s.get('confidence') or '') else ''
        ev.append((s['start'], '住' if s['kind'] == '居住' else '旅', place(s), f'<p>{e(s.get("detail"))}{flag}</p>{x}', src(s) if not flag else '', i, stay_date(s)))
    def mem(g, key, k, verb):
        for o in g:
            for m in o['members']:
                if m['name'] == n and not m.get('unverified') and m.get('from'):
                    y, d = ym(m['from']); to = f'{ym(m["to"])[0]}年まで' if m.get('to') and ym(m['to'])[0] != y else ''
                    mates = {q['name']: q for q in reversed(o['members']) if q['name'] in SLUG and q['name'] != n and not q.get('unverified') and q.get('from')}; mates = sorted(mates.items(), key=lambda z: str(z[1]['from']))
                    x = f'<p>{e("・".join(filter(None, [m.get("role"), to])))}</p>' + (f'<p class="same"><b>{verb}</b>' + ''.join(f'<span>{link(z)}<small>{span(ym(q["from"])[0], ym(q["to"])[0]) if q.get("to") else str(ym(q["from"])[0]) + "年〜"}</small></span>' for z, q in mates) + '</p>' if mates else '')
                    ev.append((fy(m['from']), k, o[key], x, src(m), None, ('頃' if m.get('period_assumed') else d)))
    mem(DD['orgs'], 'org', '学', '同じところにいた文豪'); mem(A['groups'], 'group', '会', '同じ会・雑誌の文豪'); mem(HH['orgs'], 'org', '会', '同じ団体の文豪')
    for b in B['edges']:
        if n in (b['master'], b['disciple']) and not b.get('unverified') and b.get('from'):
            o = b['disciple'] if b['master'] == n else b['master']; ev.append((fy(b['from']), '師', f'{o}{"を指導" if b["master"] == n else "に師事"}', f'<p>{e(b.get("what"))}</p>' + (f'<p class="same">{link(o)}</p>' if o in SLUG else ''), src(b), None, ym(b['from'])[1]))
    for c in C['events']:
        if n in c['people'] and not c.get('unverified') and c.get('from'):
            o = [m for m in c['people'] if m != n]
            if o: ev.append((fy(c['from']), '交', '・'.join(o) + {'書簡（期間）': 'との書簡', '書簡': 'との書簡', '誌上': 'と誌上で', '葬儀': '、葬儀の場で', '同居': 'と同居', '旅行': 'と旅行', '訪問': 'と会う', '会合': 'と同席'}.get(c['kind'], 'との交流'), f'<p>{e(c["detail"])}</p><p class="same">{"".join(link(m) for m in o)}</p>', src(c), None, ym(c['from'])[1]))
    works = [w for w in W if w['author'] == n and not w.get('unverified') and w.get('from')]; seen = set(); minor = collections.Counter()
    for w in sorted(works, key=lambda w: str(w['from'])):
        if w.get('major') and w['title'] not in seen:
            seen.add(w['title']); v = f'『{e(w["venue"])}』' if w.get('venue') and w.get('venue_kind') != '単行本' else ('単行本' if w.get('venue_kind') == '単行本' else '')
            z = ym(w['to'])[0] if w.get('to') else None; v += f'（{z}年まで連載）' if z and z > ym(w['from'])[0] and v.startswith('『') else ''
            ev.append((fy(w['from']), '作', w['title'], f'<p>{v}</p>', src(w), None, ym(w['from'])[1]))
        elif not w.get('major'): minor[ym(w['from'])[0]] += 1
    return sorted(ev, key=lambda x: x[0]), minor
def life(n): S = P[n]; return min(s['start'] for s in S), max(s['end'] or s['start'] for s in S)
def schools(n): return list(dict.fromkeys(l['school'] for l in E_['labels'] if l['name'] == n and not l.get('unverified')))
def lifebar(n, ev):
    a, b = life(n); y0, y1 = int(a), int(b) + 1; X = lambda t: 92 + (t - y0) / (y1 - y0) * 1000; rows = []; o = ''; y = 34
    def lanes(items):
        L = []
        for t0, t1, lab, href in sorted(items):
            k = next((i for i, z in enumerate(L) if z <= t0 + .01), None)
            if k is None: L.append(0); k = len(L) - 1
            L[k] = max(t1, t0 + .35); yield k, t0, t1, lab, href
        rows.append(len(L))
    mk = lambda t, h: f'#y{int(t)}'
    st = [(s['start'], s['end'] or s['start'] + .3, place(s), '') for s in P[n] if s['kind'] == '居住']
    sc = [(fy(m['from']), fy(m['to']) if m.get('to') else fy(m['from']) + 1, x['org'], '') for x in DD['orgs'] for m in x['members'] if m['name'] == n and m.get('from') and not m.get('unverified')]
    gr = [(fy(m['from']), min(b, fy(m['to'])) if m.get('to') else fy(m['from']) + 1, x['group'], '') for x in A['groups'] for m in x['members'] if m['name'] == n and m.get('from') and not m.get('unverified')]
    for lab, it, cl in (('住まい', st, 'b1'), ('学校・仕事', sc, 'b2'), ('会・雑誌', gr, 'b3')):
        if not it: continue
        g = ''
        for k, t0, t1, tx, _ in lanes(it):
            w = max(3, X(t1) - X(t0) - 1.5); yy = y + k * 20; cut = int((w - 6) / 11.5); s = tx if len(tx) <= cut else (tx[:max(0, cut - 1)] + '…' if cut >= 3 else '')
            g += f'<a href="{mk(t0, 0)}"><title>{e(tx)}（{span(t0, t1)}）</title><rect class="{cl}" x="{X(t0):.1f}" y="{yy}" width="{w:.1f}" height="17" rx="2"/>' + (f'<text x="{X(t0) + 4:.1f}" y="{yy + 13}" class="in {cl}">{e(s)}</text>' if s else '') + '</a>'
        o += f'<text x="0" y="{y + 13}" class="rl">{lab}</text>{g}'; y += rows[-1] * 20 + 10
    for lab, k in (('作品', '作'), ('交流', '交')):
        it = [x for x in ev if x[1] == k]
        if not it: continue
        o += f'<text x="0" y="{y + 13}" class="rl">{lab}</text>' + ''.join(f'<a href="{mk(x[0], 0)}"><title>{e(x[2])}（{int(x[0])}年）</title><circle cx="{X(x[0]):.1f}" cy="{y + 9}" r="5" class="d{k}"/></a>' for x in it); y += 26
    ax = ''.join(f'<path d="M{X(t):.1f} 26V{y}" class="gr"/><text x="{X(t):.1f}" y="10" class="ax">{t}</text><text x="{X(t):.1f}" y="22" class="ag">{t - y0}歳</text>' for t in range((y0 + 9) // 10 * 10, y1 + 1, 10))
    return f'<svg class="life" viewBox="0 0 1110 {y + 4}" role="img" aria-label="{e(n)}の一生の一覧">{ax}{o}</svg>'
TOKYO = (35.52, 139.52, 35.84, 139.93); JP = (24, 128, 46, 146)
inb = lambda g, b: b[0] <= g[0] <= b[2] and b[1] <= g[1] <= b[3]
HEAD = '<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title><meta name="description" content="{d}"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:image" content="https://on6848.github.io/bungo-nenpu/og.png"><meta name="twitter:card" content="summary_large_image"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700&family=Shippori+Mincho:wght@500;700&display=swap" rel="stylesheet">{x}<link rel="stylesheet" href="{r}style.css"></head>'
def figure(p):
    lic = f'<a href="{e(p["licurl"])}" target="_blank" rel="noopener">{e(p["lic"])}</a>' if p['licurl'] else e(p['lic'])
    return f'<figure class="ph"><img src="../img/{e(p["file"])}" alt="{e(p["cap"])}" width="{p["w"]}" height="{p["h"]}" loading="lazy"><figcaption>{e(p["cap"])}<small>{e(p["by"])}{"／" if p["by"] else ""}{lic}／<a href="{e(p["page"])}" target="_blank" rel="noopener">Wikimedia Commons</a></small></figcaption></figure>'
def person(n):
    ev, minor = events(n); a, b = life(n); S = P[n]; y0 = int(a); ys = collections.defaultdict(list); ph = collections.defaultdict(list)
    for x in ev: ys[int(x[0])].append(x)
    for p in PHOTO.get(n, []): ph[p['year']].append(p)
    for y in set(ph) - set(ys): ys[y] = []
    ys.setdefault(int(b), []); tl = ''
    for y in sorted(ys):
        li = ''
        if y == y0: li += f'<li class="it k生">{ico("生")}<div><h3>誕生</h3><p>{e(S[0].get("start_note"))}</p></div></li>'
        for t, k, h, body, s, i, d in ys[y]: li += f'<li class="it k{k}"' + (f' data-s="{i}"' if i is not None and geo(S[i]) else '') + f'>{ico(k)}<div><h3>{e(f"『{h}』" if k == "作" else h)}' + (f'<time>{e(d)}</time>' if d else '') + f'</h3>{body}{s}</div></li>'
        if minor.get(y): li += f'<li class="it more">{ico("作")}<div><p>ほかに {minor[y]} 編を発表</p></div></li>'
        if y == int(b): li += f'<li class="it k没">{ico("没")}<div><h3>死去</h3><p>{e(re.sub("^同地で", "", max((s for s in S if s["end"]), key=lambda s: s["end"]).get("end_note") or ""))}</p></div></li>'
        tl += f'<section class="yr" id="y{y}"><h2><b>{y}</b><span>{wareki(y)}</span><span>{y - y0}歳</span></h2><ol>{li}</ol>{"".join(map(figure, ph.get(y, [])))}</section>'
    pts = []; no = 0
    for i, s in enumerate(S):
        if not geo(s): continue
        no += s['kind'] == '居住'; pts.append({'i': i, 'g': geo(s), 'n': no if s['kind'] == '居住' else 0, 't': place(s), 'y': span(s['start'], s['end'] or s['start'])})
    G = [p['g'] for p in pts]; tk = [g for g in G if inb(g, TOKYO)]; jp = [g for g in G if inb(g, JP)]; maps = []
    if len(jp) < len(G): maps.append(('東アジア' if all(90 < g[1] < 150 and g[0] > 15 for g in G) else '世界', G))
    if len(tk) < len(jp): maps.append(('日本', jp))
    if len(tk) > 1: maps.append(('東京', tk))
    met = collections.Counter(m for c in C['events'] if n in c['people'] and not c.get('unverified') for m in c['people'] if m != n and m in SLUG)
    i = NAMES.index(n); nav = lambda j, c, t: f'<a class="{c}" href="{SLUG[NAMES[j]]}.html"><small>{t}</small>{e(NAMES[j])}</a>' if 0 <= j < len(NAMES) else '<span></span>'
    data = json.dumps({'p': pts, 'm': [[t, [min(g[0] for g in q), min(g[1] for g in q), max(g[0] for g in q), max(g[1] for g in q)]] for t, q in maps]}, ensure_ascii=False)
    return (HEAD.format(t=f'{n}の年譜', d=f'{n}（{span(a, b)}）が、いつ、どこに住み、何を書き、誰と会ったかを、地図と写真でたどる年譜', x='<link rel="stylesheet" href="../vendor/leaflet.css">', r='../')
        + f'<body class="person"><header class="top"><a href="../index.html">文豪の年譜</a></header><main><div class="hero"><img class="face" src="../img/{SLUG[n]}.jpg" alt="{e(n)}の肖像" width="220" height="280"><div><p class="kana">{KANA[n]}</p><h1>{e(n)}</h1><p class="yrs">{span(a, b)}<span>{wareki(y0)}〜{wareki(int(b))}</span></p>'
        + (f'<p class="tags">{"".join(f"<span>{e(s)}</span>" for s in schools(n))}</p>' if schools(n) else '') + (f'<p class="met"><b>交流の記録がある文豪</b>{"".join(f"{link(m)}" for m, _ in met.most_common())}</p>' if met else '') + '</div></div>'
        + f'<div class="lifewrap">{lifebar(n, ev)}</div><div class="cols"><div class="tl">{tl}</div><aside class="maps n{len(maps)}">' + ''.join(f'<div class="mp"><b>{t}</b><div class="map" data-m="{k}"></div></div>' for k, (t, _) in enumerate(maps)) + '<p class="now" aria-live="polite"></p></aside></div>'
        + f'<nav class="pn">{nav(i - 1, "pv", "前の人")}{nav(i + 1, "nx", "次の人")}</nav></main>{FOOT}<script id="d" type="application/json">{data}</script><script src="../vendor/leaflet.js"></script><script src="../app.js"></script></body></html>')
FACE = {'永井荷風': 'https://commons.wikimedia.org/wiki/File:Kaf%C5%AB_Nagai_1927.jpg', '三島由紀夫': 'https://commons.wikimedia.org/wiki/File:Yukio_Mishima,_1955.jpg'}   # 肖像の出所が国会図書館でない人物
FOOT = '<footer><p>データ：<a href="https://github.com/on6848/bungo-relations-data">文豪22人の居住地と関係のデータ</a>（CC BY 4.0）。地図：<a href="https://maps.gsi.go.jp/development/ichiran.html">国土地理院タイル</a>。年齢は満年齢（その年の誕生日を迎えた後）。</p><p>肖像：<a href="https://www.ndl.go.jp/portrait/">国立国会図書館「近代日本人の肖像」</a>。' + '、'.join(f'<a href="{u}">{n}</a>' for n, u in FACE.items()) + 'は Wikimedia Commons（パブリックドメイン）。肖像は切り抜いて白黒に、年譜の写真は縮小して掲載。</p></footer>'
def index():
    lo, hi = 1855, 1975; X = lambda t: (t - lo) / (hi - lo) * 100; row = ''
    for n in NAMES:
        a, b = life(n); row += f'<li><a href="p/{SLUG[n]}.html"><img src="img/{SLUG[n]}.jpg" alt="" width="72" height="92" loading="lazy"><span class="nm"><b>{e(n)}</b><small>{KANA[n]}</small></span><span class="bar"><i style="left:{X(a):.2f}%;width:{X(b) - X(a):.2f}%"><em>{int(a)}</em><em>{int(b)}</em></i></span></a></li>'
    ax = ''.join(f'<span style="left:{X(t):.2f}%">{t}</span>' for t in range(1860, 1971, 10)); T = collections.defaultdict(dict)
    for n, S in P.items():
        for s in S:
            if s['kind'] == '居住' and place(s) and s['area'] not in GENERIC: T[s['area']].setdefault(n, s)
    town = ''.join(f'<li><h3>{e(t)}<small>{len(m)}人</small></h3><p>' + ''.join(f'<a href="p/{SLUG[n]}.html#y{int(s["start"])}"><img src="img/{SLUG[n]}.jpg" alt="" width="36" height="46" loading="lazy"><span>{e(n)}<small>{int(s["start"])}年</small></span></a>' for n, s in sorted(m.items(), key=lambda x: x[1]['start'])) + '</p></li>' for t, m in sorted(T.items(), key=lambda x: -len(x[1])) if len(m) >= 4)
    return HEAD.format(t='文豪の年譜', d='坪内逍遥から三島由紀夫まで22人が、いつ、どこに住み、何を書き、誰と会ったかを、地図と写真でたどる年譜', x='', r='') + f'<body class="home"><main><h1>文豪の年譜</h1><p class="lead">坪内逍遥から三島由紀夫まで、22人の一生を地図と写真でたどる。</p><div class="axis"><span class="sp"></span><div>{ax}</div></div><ol class="ppl">{row}</ol><h2>同じ町に住んだ文豪</h2><ul class="town">{town}</ul></main>{FOOT.replace("../", "")}</body></html>'
def test():
    assert wareki(1868) == '明治元年' and wareki(1905) == '明治38年' and wareki(1867) == '慶応3年' and wareki(1926) == '昭和元年'
    assert ym('1905-01-15') == (1905, '1月15日') and set(NAMES) == set(SLUG)
    for n in NAMES:
        ev, _ = events(n); a, b = life(n); assert ev and all(x[0] == x[0] for x in ev); bad = [x[:3] for x in ev if x[0] < int(a)]; assert not bad, (n, bad)
    print('合格', {n: len(events(n)[0]) for n in NAMES})
if __name__ == '__main__':
    if sys.argv[1:] == ['test']: test()
    else:
        for n in NAMES: open(f'{H}/p/{SLUG[n]}.html', 'w', encoding='utf-8').write(person(n))
        open(f'{H}/index.html', 'w', encoding='utf-8').write(index()); print(len(NAMES) + 1, 'ページ')
