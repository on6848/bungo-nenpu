"""日本近現代文豪年譜サイトを作る。データは ~/bungo-relations-data（公開リポジトリ）を読む。実行: python3 build.py（自己検査は python3 build.py test）"""
import datetime, json, os, re, sys, math, glob, collections, itertools, html, learn, net
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.expanduser(os.environ.get('BUNGO_DATA', '~/bungo-relations-data'))
J = lambda f: json.load(open(f'{D}/{f}', encoding='utf-8')); e = lambda s: html.escape(str(s or ''))
SLUG = dict(zip('坪内逍遥 森鷗外 夏目漱石 正岡子規 尾崎紅葉 国木田独歩 田山花袋 島崎藤村 樋口一葉 永井荷風 金田一京助 志賀直哉 北原白秋 石川啄木 萩原朔太郎 菊池寛 室生犀星 芥川龍之介 宮沢賢治 小林多喜二 太宰治 三島由紀夫 佐藤春夫 井伏鱒二 武者小路実篤 川端康成 谷崎潤一郎 正宗白鳥 徳富蘇峰 徳永直 坂口安吾 大岡昇平 安部公房 遠藤周作 大江健三郎 吉行淳之介 小林秀雄 久米正雄 井上靖 吉川英治 三好達治 幸田露伴 梶井基次郎 堀辰雄 中原中也 石川達三 泉鏡花 織田作之助 横光利一 斎藤茂吉 中島敦 高村光太郎 鈴木三重吉 里見弴 檀一雄 江戸川乱歩 若山牧水 与謝野鉄幹 高浜虚子 草野心平 小泉八雲 徳富蘆花 吉井勇 小川未明 松岡譲 新美南吉 有島武郎 山田美妙 葉山嘉樹 二葉亭四迷 三木露風 堀口大學 種田山頭火 徳田秋声 福沢諭吉 河東碧梧桐 仮名垣魯文 島村抱月 山村暮鳥 横溝正史 与謝野晶子 島木赤彦 立原道造 伊藤整 中村草田男 岸田國士 石川淳 開高健 直木三十五 森茉莉 筒井康隆 伊藤左千夫 田中英光 中野重治'.split(),
    'shoyo ogai soseki shiki koyo doppo katai toson ichiyo kafu kyosuke naoya hakushu takuboku sakutaro kan saisei ryunosuke kenji takiji dazai mishima sato ibuse saneatsu kawabata tanizaki hakucho soho tokunaga ango ooka abe endo oe yoshiyuki hideo kume inoue yoshikawa miyoshi rohan kajii hori chuya tatsuzo kyoka odasaku yokomitsu mokichi atsushi kotaro miekichi ton dan ranpo bokusui tekkan kyoshi shinpei yakumo roka isamu mimei matsuoka nankichi arishima bimyo hayama futabatei rofu daigaku santoka shusei yukichi hekigoto robun hogetsu bocho seishi akiko akahiko michizo sei kusatao kishida jun kaiko naoki mari yasutaka sachio hidemitsu nakano'.split()))
KANA = dict(zip(SLUG, 'つぼうち しょうよう,もり おうがい,なつめ そうせき,まさおか しき,おざき こうよう,くにきだ どっぽ,たやま かたい,しまざき とうそん,ひぐち いちよう,ながい かふう,きんだいち きょうすけ,しが なおや,きたはら はくしゅう,いしかわ たくぼく,はぎわら さくたろう,きくち かん,むろう さいせい,あくたがわ りゅうのすけ,みやざわ けんじ,こばやし たきじ,だざい おさむ,みしま ゆきお,さとう はるお,いぶせ ますじ,むしゃのこうじ さねあつ,かわばた やすなり,たにざき じゅんいちろう,まさむね はくちょう,とくとみ そほう,とくなが すなお,さかぐち あんご,おおおか しょうへい,あべ こうぼう,えんどう しゅうさく,おおえ けんざぶろう,よしゆき じゅんのすけ,こばやし ひでお,くめ まさお,いのうえ やすし,よしかわ えいじ,みよし たつじ,こうだ ろはん,かじい もとじろう,ほり たつお,なかはら ちゅうや,いしかわ たつぞう,いずみ きょうか,おだ さくのすけ,よこみつ りいち,さいとう もきち,なかじま あつし,たかむら こうたろう,すずき みえきち,さとみ とん,だん かずお,えどがわ らんぽ,わかやま ぼくすい,よさの てっかん,たかはま きょし,くさの しんぺい,こいずみ やくも,とくとみ ろか,よしい いさむ,おがわ みめい,まつおか ゆずる,にいみ なんきち,ありしまたけお,やまだ びみょう,はやま よしき,ふたばてい しめい,みき ろふう,ほりぐち だいがく,たねだ さんとうか,とくだ しゅうせい,ふくざわ ゆきち,かわひがし へきごとう,かながき ろぶん,しまむら ほうげつ,やまむら ぼちょう,よこみぞ せいし,よさの あきこ,しまき あかひこ,たちはら みちぞう,いとう せい,なかむら くさたお,きしだ くにお,いしかわ じゅん,かいこう たけし,なおき さんじゅうご,もり まり,つつい やすたか,いとう さちお,たなか ひでみつ,なかの しげはる'.split(',')))
R = J('bungo-residences-v2.json'); P = {p['name']: [s for s in p['stays'] if s['start'] is not None] for p in R['people']}; NAMES = list(P)
NAMES = [n for n in NAMES if n in SLUG]; P = {n: P[n] for n in NAMES}   # データにあっても、ページの材料がまだそろわない人は出さない
A, B, C, DD, E_, HH = (J(f'relations/{k}.json') for k in 'ABCDEH')
W = [w for f in sorted(glob.glob(f'{D}/relations/F-*.json')) for w in json.load(open(f, encoding='utf-8'))['works']]
PHOTO = json.load(open(f'{H}/photos.json', encoding='utf-8')) if os.path.exists(f'{H}/photos.json') else {}
ERA = [(2019, '令和'), (1989, '平成'), (1926, '昭和'), (1912, '大正'), (1868, '明治'), (1865, '慶応'), (1864, '元治'), (1861, '文久'), (1860, '万延'), (1854, '安政'), (1848, '嘉永'), (1844, '弘化'), (1830, '天保'), (1818, '文政')]
OLD = {'徳田秋声': '明治4年', '福沢諭吉': '天保5年', '尾崎紅葉': '慶応3年'}   # 旧暦の生年の元号。旧暦の年末の生まれは、西暦の年から求めた元号の年と1年ずれる
CHANGE = {1868: 1868.066, 1912: 1912.578, 1926: 1926.98, 1989: 1989.02, 2019: 2019.33}   # 改元の日（明治は、さかのぼって適用された慶応4年1月1日）
def wareki(y):
    """小数の時点（1926.24 など）は、改元の日の前後を分ける。整数の年は、その年に始まった元号"""
    a, n = next((a, n) for a, n in ERA if y >= (CHANGE.get(a, a) if isinstance(y, float) else a)); y = int(y); return n + ('元' if y == a else str(y - a + 1)) + '年'
def ym(s):   # '1905-01-15' → (1905, '1月15日')
    p = str(s).split('-'); return int(p[0]), (f'{int(p[1])}月' if len(p) > 1 else '') + (f'{int(p[2])}日' if len(p) > 2 else '')
def fy(s): return float(p[0]) + ((int(p[1]) - 1) / 12 if len(p) > 1 else .5) + (int(p[2]) / 366 if len(p) > 2 else 0) if (p := str(s).split('-')) else 0
def span(a, b): return f'{int(a)}年' if int(a) == int(b) else f'{int(a)}〜{int(b)}年'
GEN = {'明治': 1867, '大正': 1911, '昭和': 1925, '平成': 1988, '令和': 2018}
LETTER = '(?:書簡を出す|書簡の宛先|書簡の発信地|知らせる葉書|消印)$'   # 住まいが分かる最初の書簡の日付で、移った日ではない
BEFORE = {'渡仏送別会': (11, 7), '渡欧の送別会': (3, 7), '電報で横溝': (7, 1)}   # 本文の一部: その年の並び順の月日（出帆・上京の直前）
SEASON = {'春': 5, '夏': 8, '秋': 11, '冬': 12}
def frac(y, m, d=1): return y + (m - 1) / 12 + (d - 1) / 366
def stay_dt(s, k):
    """滞在の始め・終わり（小数）を、注記に書かれた月日と照合して (年, 月, 日, 表示) にする。月・日は分からなければ None"""
    v, p, t = s[k], s.get(k + '_precision'), s.get(k + '_note') or ''; y = int(v + 1e-6)
    if p == '年': return y, None, None, 'この年'
    if p == '季節':
        c = next((c for c in SEASON if c in t), None); return (y, SEASON[c], 32, c) if c else (y, None, None, 'この頃')
    c = []
    for q in re.finditer(r'(?:(\d{4})年|(明治|大正|昭和)(\d+|元)年)?(?:（[^）]*）)?(\d{1,2})月(?:(\d{1,2})日)?(上旬|初旬|中旬|中ば|下旬|初め|末|頃|ごろ)?', t):
        yy = int(q[1]) if q[1] else GEN[q[2]] + (1 if q[3] == '元' else int(q[3])) if q[2] else y; m, d = int(q[4]), int(q[5] or 0)
        if 1 <= m <= 12 and d < 32: c.append((abs(frac(yy, m, d or 1) - v), yy, m, d, q[6] or ''))
    lim = .012 if p == '日' else .09
    if c and min(c)[0] < lim: _, yy, m, d, x = min(c); return (yy, m, d or None, f'{m}月頃') if re.search(LETTER, t) else (yy, m, d or None, f'{m}月' + (f'{d}日' if d else '') + x.replace('ごろ', '頃'))
    if p in ('月', '日'): m = min(12, int((v - y) * 12 + 1.02)); return y, m, None, f'{m}月'
    if p == '頃' and (q := next((q for q in SEASON if q in t and abs((SEASON[q] - 1) / 12 - v + y) < .2), None)): return y, SEASON[q], 32, q
    return y, None, None, 'この頃' if p == '頃' else 'この年'
def iso_dt(s):
    p = [int(x) for x in str(s).split('-')]; return p[0], p[1] if len(p) > 1 else None, p[2] if len(p) > 2 else None, ym(s)[1] or 'この年'
def about(c):
    """時期がおおよその交流の日付。年の幅が 3 年を超えるものは、年譜に出さない（None）"""
    a, b = str(c['from']).split('-'), str(c.get('to') or c['from']).split('-')
    if int(b[0]) - int(a[0]) > 3: return None
    if a[0] != b[0]: t = f'{a[0]}〜{b[0]}年頃'
    elif len(a) < 2: t = f'{a[0]}年頃'
    else: t = f'{int(a[1])}月頃' if len(b) < 2 or a[1] == b[1] else f'{int(a[1])}〜{int(b[1])}月頃'
    return int(a[0]), int(a[1]) if len(a) > 1 else None, None, t
assert [about({'from': a, 'to': b}) and about({'from': a, 'to': b})[3] for a, b in (('1913', '1913'), ('1913', '1914'), ('1948-06', '1948-06'), ('1897-07', '1897-09'), ('1902', '1910'))] == ['1913年頃', '1913〜1914年頃', '6月頃', '7〜9月頃', None]
CODE = r'^(?:W|WP|KS|SJ|TK\d|MB|[A-Z]{1,2}\d{1,2}|[A-Z])(?![A-Za-z])'
DROP = r'記載|未照合|出典|Wikipedia|年譜|未確認|食い違|のみ$|補遺|貼り付け|利用者|事典|百科|ニッポニカ|ブリタニカ|マイペディア|精選版|年表|名簿|論文|監査|置い|置き値|座標|手がかり|推定|一致|確認|確かめ|代表点|ページ|旧版|解説|国立国会図書館|日本人の肖像|https?:|^終わりは|^始まりは|手塚|^[はとも][^（]{0,12}[\d]|\bto\b|\bfrom\b|with|と書[くき]|による$|要約|（[A-Z]\d?\b'
SAID = DROP.replace('|と書[くき]', '').replace('|解説', ''); assert len(SAID) < len(DROP) - 8   # 交流では「〜と書く」「解説を書く」も出来事
def clean(t, drop=DROP):
    """調査のための書き込み（資料の略号、「記載なし」など）を除き、出来事の記述だけにする"""
    t = re.split(r'[／ ]*(?:監査|【まとめ】|【旧版)', t or '')[0]; t = re.sub(r'【([^】]*)】', r'（\1）', t); t = re.sub(r'\[[A-Z][A-Za-z0-9]{0,3}\](?:本文|年譜|の要約では)?', '', t)
    def par(q):
        k = [x for x in re.split(r'[。、]', q[1]) if x.strip() and not re.search(drop, x) and not re.match(CODE, x.strip())]; return f'（{"、".join(k)}）' if k else ''
    t = re.sub(r'（([^（）]*)）', par, t); t = '。'.join(x for x in t.split('。') if not re.search(drop, x) and not re.match(CODE, x.strip()))
    if t.count('（') > t.count('）'): k = t.rindex('（'); t = t[:k] + '、' + t[k + 1:]
    return re.sub(r'（題は文字認識の欠けで未読）|^同：', '', re.sub(r'\s+', ' ', t).strip(' 　／、。'))
def extra(t):   # 注記から日付を除いて残る出来事（「1896年4月13日 熊本着」→「熊本着」）
    if re.search(LETTER, t or ''): return ''
    t = clean(t).split('／')[0]; x = re.sub(r'^(?:（?(?:\d{4}|(?:明治|大正|昭和|慶応|安政|文久)(?:\d+|元))年)?(?:（[^）]*）)?(?:（?\d{1,2}月(?:\d{1,2}日)?)?(?:上旬|初旬|中旬|中ば|下旬|初め|末|頃|ごろ)?(?:（[^）]*）)?[ 、]*', '', t)
    x = re.sub(r'^(?:（[^）]*）|同年|同日|同地で|から|まで|に|の|へ、|、| )+', '', x).strip(' 。、'); x = x[:x.rindex('（')].strip(' 。、') if x.count('（') > x.count('）') else x; x = x.strip('）') if x.count('）') > x.count('（') else x; return x if len(x) > 1 and not re.match(r'^[\d〜（]', x) else ''
PIN = '<svg class="pin" viewBox="0 0 24 24" role="img" aria-label="場所"><path d="M12 21c-5-6-7-9-7-12a7 7 0 0 1 14 0c0 3-2 6-7 12z"/><circle cx="12" cy="9" r="2.500"/></svg>'
GENERIC = ('東京外', '東京（町名不明）')
def place(s):   # 図のために地区をまとめた行（阿佐ヶ谷 → 天沼 など）は、まとめる前の町名で書く
    return {'駒込（上駒込）': '上駒込', '桜（世田谷）': '世田谷の桜'}.get(o, o) if (o := s.get('area_orig')) and o != '東京（宿不明）' else area(s)
def pref(s):   # 見出しに付ける都道府県名。東京の町は、出生のときだけ「東京の」を付ける（person）
    p = s.get('pref') or ''; q = place(s)
    if q == 'サン＝ピエール': return 'マルティニーク島の'
    if q == '京城': return '朝鮮の'
    if q in ('新京', '満州', '南満州'): return ''
    if (c := s.get('country')) not in (None, '日本'): return '' if re.search('[・、（]', c + q) or c in q or q in c else c + 'の'
    return p if s.get('country') in (None, '日本') and re.fullmatch('北海道|.{2,3}[府県]', p) and p != '東京府' and q[:2] != p[:2] and '・' not in q and p[:-1] not in q and not re.match('九州|南九州|信州|西日本|関西|関東|瀬戸内海|四国|中国地方|北陸', q) else ''
def area(s): return s['area'] if s.get('area') and s['area'] not in GENERIC else (s.get('place_name') or ((s.get('pref') or '').removesuffix('都') if s.get('country') in (None, '日本') else s.get('country')) or s.get('area') or '')
def km(a, b): return math.hypot((a[0] - b[0]) * 111, (a[1] - b[1]) * 91)
def geo(s): return (s['town_lat'], s['town_lon']) if s.get('town_lat') else None
CITY = {'東京': (35.6767, 139.7637), '東北': (38.2682, 140.8694), '北海道': (43.0621, 141.3544), '岩手': (39.7015, 141.1366), '宮城': (38.2682, 140.8694), '新潟': (37.9161, 139.0364), '山梨': (35.6622, 138.5683), '信州': (36.6486, 138.1948), '相模': (35.4437, 139.6380), '北陸': (36.5613, 136.6562),
    '関西': (34.6937, 135.5023), '西日本': (34.6937, 135.5023), '山陰': (35.4681, 133.0484), '岡山県': (34.6551, 133.9195), '三重県南部': (34.0711, 136.1910), '九州': (33.5902, 130.4017), '高知': (33.5589, 133.5311), '満州': (43.8171, 125.3235), '満洲': (43.8171, 125.3235), '南満州': (41.8057, 123.4315), '朝鮮': (37.5665, 126.9780), 'ヨーロッパ': (48.8566, 2.3522), '欧米': (48.8566, 2.3522), 'アメリカ': (40.7128, -74.0060), '米国': (40.7128, -74.0060), 'サント': (-23.5505, -46.6333), 'ストックホルム': (59.3293, 18.0686), 'プラハほか': (50.0755, 14.4378), 'ソビエト': (55.7558, 37.6173), 'ウクライナ': (50.4501, 30.5234), '韓国': (37.5665, 126.9780), '群山': (35.9677, 126.7366),
    '華北': (39.9042, 116.4074), '中国北部': (39.9042, 116.4074), '奉天南方': (41.8057, 123.4315), '柳樹屯': (38.9140, 121.6147), '樺太': (46.9591, 142.7380), '十弗': (42.8014, 143.5069), '坂手島': (34.4813, 136.8433), '甲州': (35.6622, 138.5683), '黒部': (36.8713, 137.4490)}   # 町まで分からないときに地図で示す、その土地の代表の都市
KNOWN = collections.defaultdict(list)
for _s in (s for p in R['people'] for s in p['stays']):
    if geo(_s) and _s.get('place_name'): KNOWN[_s['place_name']].append(geo(_s))
def spot(s):
    """地図で示す位置 (緯度, 経度) と、おおよそかどうか。町の座標がなければ、地区の代表点、同じ地名のほかの記録、その土地の代表の都市の順に使う。航海や移動の途中は None"""
    if geo(s): return geo(s), False
    if s.get('area') and s['area'] not in GENERIC: a = R['areas'].get(s['area']); return ((a['lat'], a['lon']), True) if a and a.get('lat') else None
    if s.get('area') == '東京（町名不明）': return CITY['東京'], True
    q = s.get('place_name') or ''
    if re.search('航海|への旅|への移動|鉄道|〜', q): return None
    for t in [q] + re.split('[・、（）]', q):
        t = re.sub('一周$|各地$', '', t); g = [CITY[t]] if t in CITY else sorted(KNOWN.get(t, []))
        if g: return g[len(g) // 2], True
def legs(S):
    """それぞれの滞在へどこから来て、どこへ帰ったか {番号: (来た元, 帰り先)}。旅先から次の土地へ続けて移ったときは、旅先を元にし、帰りを付けない"""
    O = sorted(range(len(S)), key=lambda i: (S[i]['start'], S[i]['kind'] != '居住')); T = [i for i in O if S[i]['kind'] != '居住']; at = {}; out = {}
    end = lambda i: S[i]['end'] or S[i]['start']
    def joined(j, i):   # j の終わりに i へ直接移ったか。日まで分かるときは 4 日以内、ほかは値が同じときだけ
        d = abs(S[i]['start'] - end(j)); p = {S[j].get('end_precision'), S[i].get('start_precision')}
        return S[j]['start'] < S[i]['start'] and d <= (.012 if p == {'日'} else .0005 if '年' not in p else -1)
    far = lambda s: s.get('country') not in (None, '日本')
    def around(j, i):   # j の滞在の間に i へ出かけたか。国内は 4 か月までの避暑など、海外は 1 年まで
        p = {S[j].get('start_precision'), S[j].get('end_precision')}
        return S[j]['start'] < S[i]['start'] and end(i) < end(j) < S[j]['start'] + (1 if far(S[j]) else .34) and ('年' not in p if far(S[j]) and far(S[i]) else p == {'日'})
    def onward(j, i):   # 日数が空いても、住まいに戻らずに次の土地へ移ったか
        if S[i].get('ride', {}).get('in') == '船' and 'out' not in S[j].get('ride', {}) and 0 <= S[i]['start'] - end(j) < (.06 if S[j].get('country') not in (None, '日本') else .02 if S[j].get('ride', {}).get('in') == '船' else 0) and not any(s['kind'] == '居住' and end(j) < s['start'] < S[i]['start'] for s in S): return True   # 寄港地から船で次の土地へ。航海の日数が空いても、住まいには戻っていない
        if not 0 <= S[i]['start'] - end(j) < .1: return False
        h = home(S[i]['start'], i)
        if h is not None and not far(S[h]) and far(S[j]) and far(S[i]) and S[i]['kind'] != '居住' and S[i]['start'] < 1955 and 'out' not in S[j].get('ride', {}) and S[h]['start'] <= S[j]['start']: return True   # 日本に住む人の、海外の土地から土地への移動
        return False
    def home(t, i): return next((k for k in reversed(O) if S[k]['kind'] == '居住' and k != i and S[k]['start'] <= t and spot(S[k])), None)
    for i in O:
        trip = S[i]['kind'] != '居住'; o = next((j for j in reversed(T) if j != i and joined(j, i)), None)
        base = next((j for j in reversed(T) if trip and j != i and spot(S[j]) and around(j, i)), None)   # 避暑地などに滞在している間の小旅行
        if base is None and (o is None or not spot(S[o])):   # 直前の行が航海だけのときは、その途中の最後の寄港地を探す
            k = next((j for j in reversed(T) if j != i and spot(S[j]) and (o is None or S[j]['start'] > S[o]['start']) and onward(j, i)), None)
            if k is not None: o = k; out[o] = (out[o][0], None)
        f = at.get(o) if o is not None else base if base is not None else home(S[i]['start'], i)
        at[i] = i if spot(S[i]) else f; back = None
        if trip and end(i) < max(map(end, O)) - .02 and not any(joined(i, k) for k in O if k != i): back = base if base is not None else home(end(i), i)
        out[i] = (f, back)
    return out
RET = 10000   # 旅行から戻る項目の番号は、その旅行の番号にこれを足す
def came(t, h):
    """滞在の終わりの注記 t が、住まい h へ戻った日を表しているか。日付だけのときは、旅の最後の日＝戻った日とみなす"""
    x = re.sub(r'（?W のみ）?|(?:\d{4}|(?:明治|大正|昭和|平成)(?:\d+|元))年|\d{1,2}月|\d{1,2}日|翌年|上旬|初旬|中旬|下旬|月?末|[に、。の夜朝夕方午前後ごろ頃 　（）()]', '', t or ''); q = place(h); tk = h['area'] != '東京外'
    if re.search('最後|記載|まで|いた日|一杯|手術|予定|絶つ|確認|推定|置|途中|乗船|見込み', t or ''): return False
    if not x or re.search('帰国|帰宅|帰朝|退院|羽田着|自宅へ|粕谷に帰|粕谷帰|渓鬼荘|上野着|上野着く|行脚より帰|^帰る', x): return True
    if '帰京' in x or '東京' in x or '羽田' in x: return tk and bool(re.search('帰|戻|着', x))
    return bool(re.search('帰|戻|着', x)) and (q[:2] in x or '家' in x or x in ('帰る', '戻る', '帰', '戻', '帰着', '帰途'))
def returns(n):
    """旅行から戻った日が月か日まで分かるものを、別の項目にする [(旅行の番号, 帰り先の番号, 日付, 見出し, 本文)]。日付が分からない・その日に戻ったと言えないものは、旅行の項目で帰りの矢印を出す"""
    o = []; L = legs(P[n])
    for i, s in enumerate(P[n]):
        h = L[i][1]; t = s.get('end_note') or ''
        if h is None or not s['end'] or s.get('end_precision') not in ('日', '月') or not came(t, P[n][h]): continue
        a, d = stay_dt(s, 'start'), stay_dt(s, 'end')
        if not d[1] or d[:2] == a[:2] and (not d[2] or not a[2] or d[2] <= a[2]): continue
        w = place(P[n][h]); x = f'{w}に戻る'
        if '退院' in t and '入院' in (s.get('detail') or ''): o.append((i, h, d, '退院', x))
        elif re.search('発つ|発$|途に|発）', t): o.append((i, h, d, f'{place(s)}を発つ', x))
        elif re.search('帰国|帰朝|羽田着', t): o.append((i, h, d, '帰国', x))
        else: o.append((i, h, d, x if w != place(s) else '自宅に戻る', ''))
    return [(i, h, d, t, FACTS.get(f'戻|{n}|{P[n][i]["start"]}', {}).get('text', x)) for i, h, d, t, x in o]   # facts.json で本文を差し替える
def years(U):
    """滞在の年を、続いている年はまとめて「1888〜1894年」の形にする"""
    o = []
    for a, b in sorted((int(u['start']), int(u['end'] or u['start'])) for u in U):
        if o and a <= o[-1][1] + 1: o[-1][1] = max(o[-1][1], b)
        else: o.append([a, b])
    return '、'.join(span(a, b) for a, b in o)
WHEN = ('同じ時期', 'それより前', 'それより後')
def same_town(n, s):
    """同じ場所に住んだほかの文豪を、本人の滞在 s を基準に 同じ時期・それより前・それより後 に分ける"""
    if s['kind'] != '居住' or not geo(s): return {}
    E = lambda t: t['end'] or t['start'] + 1 / 12; o = {k: [] for k in WHEN}
    for m, T in P.items():
        if m == n: continue
        g = {k: [] for k in WHEN}
        for t in T:
            if t['kind'] != '居住' or not geo(t): continue
            if (s['area'] == t['area']) if s['area'] not in GENERIC else (t['area'] in GENERIC and km(geo(s), geo(t)) < 1.2):
                g['それより前' if E(t) <= s['start'] + 1e-3 else 'それより後' if t['start'] >= E(s) - 1e-3 else '同じ時期'].append(t)
        for k in (WHEN[:1] if g['同じ時期'] else WHEN[1:]):
            if g[k]: o[k].append((m, g[k]))
    return {k: sorted(v, key=lambda x: min(t['start'] for t in x[1])) for k, v in o.items() if v}
ICON = {'写': '<path d="M3 7h4l2-3h6l2 3h4v13H3z"/><circle cx="12" cy="13" r="4"/>', '住': '<path d="M3 11 12 4l9 7M5 10v10h14V10M10 20v-6h4v6"/>', '旅': '<path d="M4 8h16v11H4zM9 8V5h6v3M4 13h16"/>', '学': '<path d="M2 9l10-5 10 5-10 5zM6 11v5c3 3 9 3 12 0v-5"/>', '会': '<circle cx="8" cy="8" r="3"/><circle cx="16" cy="8" r="3"/><path d="M2 20c0-5 3-7 6-7s4 1 4 3c0-2 1-3 4-3s6 2 6 7"/>',
        '作': '<path d="M12 6c-3-2-6-2-9-1v14c3-1 6-1 9 1 3-2 6-2 9-1V5c-3-1-6-1-9 1zM12 6v14"/>', '交': '<path d="M3 5h12v8H8l-4 3v-3H3zM17 9h4v8h-1v3l-4-3h-5v-2"/>', '師': '<path d="M4 20h16M6 20V6l6-3 6 3v14M10 10h4M10 14h4"/>', '生': '<circle cx="12" cy="12" r="8"/>', '没': '<circle cx="12" cy="12" r="8"/><path d="M12 7v10M8 11h8"/>'}
ico = lambda k: f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{ICON[k]}</svg>'
def thumb(n):
    """一覧・交流の欄の小さな肖像（最大 72px 幅、画面の密度 3 倍まで）。元の画像が新しいときだけ作り直す"""
    a, b = f'{H}/img/{SLUG[n]}.jpg', f'{H}/img/s/{SLUG[n]}.webp'
    if not os.path.exists(b) or os.path.getmtime(a) > os.path.getmtime(b):
        from PIL import Image
        os.makedirs(f'{H}/img/s', exist_ok=True); Image.open(a).resize((216, 275), Image.LANCZOS).save(b, quality=72)
    return f'img/s/{SLUG[n]}.webp'
def link(n): return f'<a class="who" href="{SLUG[n]}.html"><img src="../{thumb(n)}" alt="" width="28" height="28" loading="lazy">{e(n)}</a>' if n in SLUG else e(n)
def src(x):
    t = x.get('source_title') or x.get('source') or ''; u = x.get('url') or ''
    if not t and not u: return ''
    body = f'<a href="{e(u)}" target="_blank" rel="noopener">{e(t or u)}</a>' if u.startswith('http') else re.sub(r'(https?://[^\s／、）]+)', r'<a href="\1" target="_blank" rel="noopener">\1</a>', e(t))
    return f'<details class="src"><summary>出典</summary>{body}</details>'
def kind(t):   # 『』で始まる名前には、何の名前かを付ける
    t = re.sub(r'^(第\d+次)(『.*?』)', r'\2（\1）', t)
    return re.sub('^季刊『', '季刊誌『', '雑誌' + t if t.startswith('『') and '新聞』' not in t else t)
def join(g):   # 勤め先に入ったときの言い方（会社以外に「入社」を使わない）
    return 'に徴用される' if '徴用' in g else 'に入る' if re.match('(陸軍|海軍)（', g) else 'に勤める' if re.search('省$|局$|学校$|^海軍', re.sub('（.*?）', '', g)) else 'に入社'
GIVE = {'寄稿者': 'に寄稿する', '投稿者': 'に投稿する', '賛同者': 'の創刊に賛同する', '賛同作家': 'の創刊に賛同する'}   # 地位でない関わり方。常連とともに、終わりの項目を出さない
STAGE = {}
for w in json.load(open(f'{H}/settings.json', encoding='utf-8')): STAGE.setdefault((w['author'], w['title']), w['settings'])
TIE = {'当時の居住地': '発表した頃に住んでいた', '過去の居住地': '以前に住んだ', '滞在・旅行の記録あり': '訪れたことがある'}
def stage(n, t):
    o = []
    for s in STAGE.get((n, t), []):
        p = ' '.join(dict.fromkeys(filter(None, [None if s['country'] in (None, '日本') else s['country'], s['pref'], s['city'], clean(s['town'])]))); u = '県など' if s['pref'] and s['pref'] not in ('東京都', '北海道') else '都道府県'
        k = TIE.get(s['relation']); k = f'<small>{k}{"土地" if s["relation_level"] == "市区町村" else "国" if s["relation_level"] == "国" else "都道府県"}</small>' if k else ''
        o.append(f'<span>{e(p)}{"（モデル）" if s["place_type"] != "実在" and s["model"] else ""}{k}</span>')
    return f'<p class="stage"><b>舞台</b>{"".join(o)}</p>' if o else ''
PART = re.compile(r'「([^「」]+)」(?:[^「」\d]{0,20}、)?(\d{4})（[^）]*）年(?:(\d{1,2})月(?:(\d{1,2})日)?)?(?:号|刊)?(?:[（(][^）)]*[）)])?[、。]?')
def parts(note):   # 「初出欄」の収録作を (年, 月, 日, 掲載誌) ごとにまとめる
    t = re.sub(r'\s+', ' ', note.split('初出欄：', 1)[1]); at = 0; o = collections.defaultdict(list)
    for q in PART.finditer(t):
        ti = t[at:q.start()].strip(' 、。　／'); at = q.end()
        if ti: o[(int(q[2]), int(q[3] or 0) or None, int(q[4] or 0) or None, q[1])].append(ti)
    return o
key = lambda d: (d[0], d[1] or 13, d[2] or next((v for k, v in (('中', 11), ('下旬', 21), ('末', 28)) if k in d[3]), 0))   # 日が分からないときは「下旬」などの言葉で並べる
def mourn(c, n):
    """葬儀・弔問の見出し。亡くなった人が people に入っている記録は「同席」としない"""
    y = iso_dt(c['from'])
    def dead(m):
        l = max((s for s in P[m] if s['end']), key=lambda s: s['end']); d = stay_dt(l, 'end')
        return m not in ALIVE and d[0] in (y[0], y[0] - 1) and key(d)[:2 if y[1] and not y[2] else 3] <= key(y)[:2 if y[1] and not y[2] else 3]
    g = [m for m in c['people'] if m in P and dead(m)]
    if len(g) != 1: return ''
    v = 'を弔問' if '弔問' in c['detail'] or not re.search('葬儀|告別式|弔辞', c['detail']) else 'の葬儀に参列'
    return '・'.join(m for m in c['people'] if m != n) + v.replace('を', 'が').replace('の', 'が') if g[0] == n else g[0] + v
def events(n):
    """年譜の 1 項目 = (日付 (年, 月, 日, 表示), 種類, 見出し, 本文 HTML, 出典 HTML, 滞在の番号)"""
    ev = []; sch = []; end = life(n)[1]; told = {place(min(P[n], key=lambda s: s['start']))}; met_ = set()   # 都道府県名は、その土地が初めて出る項目にだけ付ける
    P_ = lambda t: f'<p>{e(t)}</p>' if t else ''
    back = returns(n); gone = {i for i, *_ in back} | {P[n].index(q[0]) for s in P[n] if (q := home_before(n, s, heading(n, s)))}   # 離れる項目がある滞在
    for i, s in enumerate(P[n]):
        t = same_town(n, s); x = ''; h_ = heading(n, s); q = place(s); h0 = h_; again = q in met_; met_.add(q)
        if q not in told and pref(s) and pref(s) not in h_: h_ = re.sub(re.escape(q) + '(?!.*' + re.escape(q) + ')', pref(s) + q, h_, count=1)
        h_ = re.sub(r'([一-龠]{2,3})の(\1[都府県])', r'\2', h_); told.add(q)   # 「静岡の静岡県熱海」→「静岡県熱海」
        if t: x = (f'<details class="when"><summary>{e(place(s))}で過ごした文豪</summary><dl>' if again else f'<div class="when"><b>{e(place(s))}で過ごした文豪</b><dl>') + ''.join(f'<div{" class=co" if k == WHEN[0] else ""}><dt>{e(n) + {WHEN[0]: "と同じ時期", WHEN[1]: "より前", WHEN[2]: "以降"}[k]}</dt><dd>' + ''.join(f'<span>{link(m)}<small>{years(U)}</small></span>' for m, U in v) + '</dd></div>' for k, v in ((k, t[k]) for k in WHEN if k in t)) + ('</dl></details>' if again else '</dl></div>')
        flag = '<span class="flag">出典未確認</span>' if re.search('利用者提供|^出典未確認|^個人サイトのみ', s.get('confidence') or '') else ''; d = stay_dt(s, 'start')
        a = extra(s.get('start_note')) if abs(s['start'] - life(n)[0]) > .003 else ''; det = clean(s.get('detail')); a = '' if a.endswith('まで') or re.match('は|に居|過ぎ|ごろ|または|書簡「|.*(?:の次|予定の日|とある|年末に転居)$', a) or len(a) < 3 or a in ('この春', 'この夏', 'この秋', 'この冬', '建てる', 'この年から') else a
        a = FACTS.get(f'住|{n}|{s["start"]}', {}).get('note', a)   # 始まりの注記を差し替える
        f = FACTS.get(f'住|{n}|{s["start"]}', {}).get('text')
        if s['kind'] != '居住': det = det if f is None else f
        else:
            q0 = home_before(n, s, h0); det = f or noschool(n, det)
            det = moved(n, s, h0, det)
            if q0: det = re.sub(re.escape(q0[1]) + '[村町区市]?から、?', '', det, count=1)   # どこからは「〜を離れる」の行に書いてある
            if re.search('入学|卒業|転校|編入|採用|退職', a) and '推薦' not in a and any(abs(fy(z) - s['start']) < .35 for _, m in member(n) for z in (m['from'], m.get('to')) if z): a = ''   # 学校・勤め先の項目に書いてある
        ev.append((d, '住' if s['kind'] == '居住' else '旅', h_, ('' if P[n].index(s) in gone else stayed(s)) + (left(*q0, h0, det) + f'{flag}</p>' if s['kind'] == '居住' and q0 else f'<p>{e(det)}{flag}</p>' if det or flag else '') + f'{P_(a) if a and a not in det and a not in ('この頃', 'この年', '頃', 'ころ', place(s) + '着', h_, h0) else ""}{x}', src(s) if not flag else '', i))
    for i, h, d, t, x in back: ev.append((d, '旅', t, left(P[n][i], place(P[n][i]), x or t, x) + '</p>', src(P[n][i]), RET + i))   # 旅行から戻った日
    def mem(g, gk, k, verb, close, lab):
        for o in g:
            for m in o['members']:
                if m['name'] == n and not m.get('unverified') and m.get('from'):
                    f = FACTS.get(f'{lab}|{o[gk]}|{n}|{m["from"]}', {}); d = iso_dt(m['from']); d = (d[0], None, None, 'この頃') if m.get('period_assumed') else d; z = m.get('to'); same = z and str(z) == str(m['from'])
                    dead = z and fy(z) >= end - .02
                    mates = {q['name']: q for q in reversed(o['members']) if q['name'] in SLUG and q['name'] != n and not q.get('unverified') and q.get('from')}; mates = sorted(mates.items(), key=lambda q: str(q[1]['from'])); role = f['role'] if 'role' in f else (m['roles'][0]['role'] if m.get('roles') and m['roles'][0]['from'] == m['from'] else m.get('role')) or ''   # 後から就いた役職は、分けた出来事の側に書く
                    pupil = '学生' in role or '生徒' in role; w = ending(m, f) if pupil else f.get('end', '辞める'); shut = close and z and not dead and f.get('end') is not False and (pupil or not same and not m.get('period_assumed') and w)   # 入学には必ず終わりの項目を付ける。 改称・休職など、辞めたと言えない終わりは facts.json の end を null にして出さない
                    x = P_('。'.join(filter(None, [re.search('（(.*?)）', role)[1] if '（' in role else '', f['text'] if 'text' in f else clean(m.get('note'))]))) + (f'<p class="same"><b>{("同じ章を受けた文豪" if re.search("勲章|褒章", o[gk]) else verb) or e(o[gk]) + "で過ごした文豪"}</b>' + ''.join(f'<span>{link(q)}<small>{span(ym(r["from"])[0], ym(r["to"])[0]) if r.get("to") else str(ym(r["from"])[0]) + "年〜"}</small></span>' for q, r in mates) + '</p>' if mates else ''); n0 = len(ev)
                    r_ = re.sub('（.*?）', '', role); g_ = kind(f.get('name') or re.sub('（(?:受章者|受賞者|[^）]*を含む|[0-9–]+)）' + ('|（[^）]*主宰）' if r_ == '主宰' else ''), '', o[gk]))
                    if f.get('start', 1): ev.append((d, k, g_.replace('徴用・', '') + ('を受章' if '勲章' in g_ or r_ == '受章者' else 'を受賞' if r_ == '受賞者' else 'で学ぶ' if pupil and not z else f['start_as'] if 'start_as' in f else 'に入学' if r_ in ('学生', '生徒') else join(g_) if r_ == '社員' else GIVE[r_] if r_ in GIVE else f'の{ {'編集': '編集者', '常連': '常連の寄稿者' if '雑誌『' in g_ else '常連'}.get(r_, r_)}になる' if r_ else 'に加わる' if k == '会' else 'に入る'), x, src(m), None))
                    for v in f.get('events', []): ev.append((iso_dt(v['date']), v.get('k', k), kind(v['title']), P_(v.get('text')), src({'source_title': v['src'], 'url': v['url']}), None))
                    if shut and r_ not in GIVE and r_ != '常連': ev.append((iso_dt(z) if not (pupil and m.get('period_assumed')) else (iso_dt(z)[0], None, None, 'この頃'), k, m['end_title'] if pupil and m.get('end_title') else g_ + (('から転校する' if w == '転校' else f'を{w}' if w else 'を離れる') if pupil else 'を返上' if '勲章' in g_ else ('を退社' if join(g_) == 'に入社' else 'を離れる' if join(g_) != 'に勤める' else 'を退職') if r_ == '社員' else 'を離れる' if r_ in ('同人', '発起人') else f'の{r_}を辞める' if r_ else 'を離れる'), '', src({'source_title': m['end_source'], 'url': m['end_url']} if m.get('end_source') else m), None))
                    if pupil and len(ev) > n0: sch.append((d, z and ((iso_dt(z)[0], None, None, '') if m.get('period_assumed') else iso_dt(z)), ev[n0] if f.get('start', 1) else None, ev[-1] if shut else None))
    mem(DD['orgs'], 'org', '学', '', True, 'D'); mem(A['groups'], 'group', '会', '同じ会・雑誌の文豪', True, 'A'); mem(HH['orgs'], 'org', '会', '同じ団体の文豪', True, 'H')
    for b in B['edges']:
        if n in (b['master'], b['disciple']) and not b.get('unverified') and b.get('from'):
            o = b['disciple'] if b['master'] == n else b['master']; ev.append((iso_dt(b['from']), '師', f'{o}{"を指導" if b["master"] == n else "に師事"}', P_(clean(b.get('what'))) + (f'<p class="same">{link(o)}</p>' if o in SLUG else ''), src(b), None))
    for c in C['events']:
        if n in c['people'] and not c.get('unverified') and c.get('from') and (d := about(c) if c.get('date_approx') else iso_dt(c['from'])):
            o = [m for m in c['people'] if m != n]; z = c.get('to'); q = [x if isinstance(x, str) else x.get('name', '') for x in c.get('others') or []]
            f = mourn(c, n) if c['kind'] == '葬儀' else ''
            if o: ev.append((d, '交', f or '・'.join(o) + {'書簡（期間）': 'との書簡', '書簡': 'との書簡', '誌上': 'と誌上で交流', '葬儀': 'と葬儀で同席', '同居': 'と同居', '絶交': 'と絶交', '旅行': 'と旅行', '訪問': 'と会う', '会合': 'と同席'}.get(c['kind'], 'との交流'), P_(clean(c['detail'], SAID)) + (f'<p class="stage"><b>{"掲載" if c["kind"] == "誌上" else PIN}</b><span>{e(clean(c["place"]))}</span></p>' if c.get('place') and clean(c['place']) else '') + (f'<p class="stage"><b>{"ほかに" if c["kind"] in ("書簡", "書簡（期間）", "誌上") else "同席"}</b><span>{e("、".join(q))}</span></p>' if any(q) else '') + f'<p class="same">{"".join(link(m) for m in o)}</p>', src(c), ('kind', '書簡') if '書簡' in c['kind'] else None))
    seen = {p['page'] for p in PHOTO.get(n, [])}   # 年譜の写真と同じ原画の切り抜きは載せない
    for p in AGES.get(n, []):
        if p['page'] not in seen: ev.append((iso_dt(p.get('date') or p['year']), '写', f'{p["age"]}歳{"頃" if p.get("year_approx") else ""}の{n}', f'<img src="../img/{e(p["file"])}" alt="{p["age"]}歳の{e(n)}" width="{p["w"]}" height="{p["h"]}" loading="lazy">' + (f'<p>{e(p["cap"])}</p>' if n not in p['cap'] else ''), f'<small class="lic"><a href="{e(p["page"])}" target="_blank" rel="noopener">{e(p.get("by") or "作者不詳")}／{e(p["lic"])}</a></small>', None))
    for x in LIKES.get(n, []):   # 好物・趣味・人柄は、出典で分かる時期の項目として載せる
        if x.get('year') and x['kind'] in ICON:
            ev.append(((int(x['year']), None, None, 'この頃'), '好', x['title'], f'<p>{e(x["text"])}</p>', f'<details class="src"><summary>出典</summary><a href="{e(x["url"])}" target="_blank" rel="noopener">{e(x["src"])}</a>{f'<p>時期の根拠：{e(x["year_basis"])}</p>' if x.get("year_basis") else ""}</details>', ('kind', '酒' if x['kind'] == '飲み物' and re.search('お酒|晩酌|ワイン', x['title']) and '代わり' not in x['title'] else x['kind'])))
    for x in LECTURES.get(n, []):   # 話した講演と聴いた講演
        o = ''.join(link(m) for m in x.get('others') or [] if m in SLUG and m != n)
        ev.append((iso_dt(x['date']), '講', x['head'], f'<p>{e(x["text"])}' + ('<span class="flag">出典未確認</span>' if x.get('weak') else '') + '</p>' + (f'<p class="same">{o}</p>' if o else ''), src({'source_title': x['src'], 'url': x['url']}), None))
    for x in SHOPS.get(n, []):   # 通った店
        ev.append((iso_dt(x['date']) if x['date'] else (int(x['year']), None, None, 'この頃'), '店', shop(x), f'<p>{e(x["text"])}</p><p class="stage"><b>{PIN}</b><span>{e(x["place"])}</span></p>' + ''.join(f'<p class="stage"><b>{t}</b>' + ''.join(f'<span>{e(q["item"])}{"　" + e(q["price"]) if q["price"] else ""}<small>{q["year"]}年</small></span>' for q in v) + '</p>' for t, v in (('当時の品書き', x['menu']), ('現在の品書き', x['menu_now'])) if v)
            + (f'<p class="stage"><a href="{e(x["site"])}" target="_blank" rel="noopener">店の公式サイト</a></p>' if x['site'] else '') + ''.join(map(figure, x['photo'])), f'<details class="src"><summary>出典</summary><a href="{e(x["url"])}" target="_blank" rel="noopener">{e(x["src"])}</a><p>根拠：{e(x["basis"])}</p><p>時期の根拠：{e(x["year_basis"])}</p></details>', None))
    done = set(); st = set()
    for w in sorted((w for w in W if w['author'] == n and not w.get('unverified') and w.get('from')), key=lambda w: str(w['from'])):
        t, no = w['title'], w.get('note') or ''; g = ''
        if t not in st:
            g = stage(n, t); st.add(t); y = WORKS.get(f'{n}|{t}')
            if y and y['text'] not in st: st.add(y['text']); g = f'<p class="plot"><svg viewBox="0 0 24 24" role="img" aria-label="あらすじ"><use href="#pen"/></svg>{e(y["text"])}<small><a href="{e(y["url"])}" target="_blank" rel="noopener">{e(y["src"])}</a></small></p>' + g
        if '初出欄：' in no and '収録作' in no and (o := parts(no)):
            first = t not in done; done.add(t)
            for (y, m, d, v), ti in sorted(o.items(), key=lambda q: key(q[0])):
                ti = [x for x in ti if (t, y, m, d, v, x) not in done]; done |= {(t, y, m, d, v, x) for x in ti}   # 掲載誌ごとの記録に、同じ初出の一覧が入っていることがある
                if not ti: continue
                ev.append(((y, m, d, (f'{m}月' if m else '') + (f'{d}日' if d else '') or 'この年'), '作' if first and w.get('major') else '小', f'『{v.split(" ")[0]}』に' + ''.join(f'『{x}』' for x in ti) + 'を発表', f'<p>{e(" ".join(v.split(" ")[1:]))}<small>『{e(re.sub("（.*", "", t))}』の収録作</small></p>' + (g if first else ''), src(w), None)); first = False
            continue
        h, v = work(w); v = e(v); u = (w.get('venue'), bool(w.get('major')))
        if u not in told and h.startswith('『') and w.get('venue') and w.get('venue_kind') in ('雑誌', '新聞') and not re.match('『[^』]*(?:新聞|雑誌)', h): h = {'週刊朝日': '週刊誌', 'サンデー毎日': '週刊誌', '朝日評論': '雑誌'}.get(re.match('『(.*?)』', h)[1], w['venue_kind']) + h   # 雑誌か新聞かは、初めて出る項目にだけ付ける
        told.add(u)
        if f'{n}|{t}' in AOZORA: READ[f'{n}|{h}'] = AOZORA[f'{n}|{t}']
        q = re.search(r'掲載号：([^\s（:：]+)', no); v = f'{v} {e(q[1])}'.strip() if q else v; z = w.get('to')
        ev.append((iso_dt(w['from']), '作' if w.get('major') else '小', h, (f'<p>{v}</p>' if v else '') + g, src(w), None))
    at = {}; nx = None   # 月の分からない住まいは年の終わりに並ぶので、同じ年に次の住まいの日付があれば、その直前に置く
    for x in sorted((x for x in ev if x[1] == '住'), key=lambda x: -P[n][x[5]]['start']):
        k = key(x[0])
        if nx and nx[0] == k[0] and nx[1] < 13 and k > nx: k = (nx[0], nx[1], nx[2] - .5)   # 季節しか分からない住まいも同じ
        if not x[0][1] and (P[n][x[5]]['start'] % 1 > .001 or P[n][x[5]].get('start_precision') == '頃'):   # 月は分からなくても、同じ年の旅行との前後が分かる住まいは、その旅行の前に置く
            k = min([k] + [(q[0], q[1], q[2] - .5) for y in ev if y[1] == '旅' and y[0][0] == x[0][0] and y[0][1] and y[5] < RET and P[n][y[5]]['start'] >= (P[n][x[5]]['start'] if P[n][x[5]].get('start_precision') == '頃' else P[n][x[5]]['end'] - .01) for q in [key(y[0])]])
        at[x[5]] = nx = k
    for x in ev:   # 始まりの月が分からず終わりの月が分かる旅行は、その後の住まいの直前に置く
        if x[1] == '旅' and not x[0][1] and x[5] is not None and P[n][x[5]].get('end') and stay_dt(P[n][x[5]], 'end')[1]:
            u = [at[i] for i in at if P[n][i]['kind'] == '居住' and int(P[n][i]['start']) == x[0][0] and P[n][i]['start'] >= P[n][x[5]]['end'] - .01]
            if u and min(u)[1] < 13: at[x[5]] = (min(u)[0], min(u)[1], min(u)[2] - .3)
    pos = {}   # 月の分からない在学の始まりは、同じ年に終わりの月があればその前。月の分からない終わりは、同じ年の進学の前
    for a, z, x, y in sch:
        if x and not a[1] and z and z[0] == a[0]: k = key(z); pos[id(x)] = (*k[:2], k[2] - .4) if z[1] else (a[0], 13, -.7)
        if y and z[1] and a != z: k = key(z); pos[id(y)] = (*k[:2], -.2 if any(b[:2] == z[:2] and not b[2] for b, *_ in sch if b != a) else k[2] - .2)   # 終わりは、同じ日付の進学より前
        if y and not z[1]: pos[id(y)] = min([(z[0], 13, -1)] + [(q[0], q[1], q[2] - .5) for q in (key(b) for b, *_ in sch if b[0] == z[0] and b[1])]) if a[0] < z[0] else (z[0], 13, .5)
    return sorted(ev, key=lambda x: pos[id(x)] if id(x) in pos else (x[0][0], *next(d for w, d in BEFORE.items() if w in x[3])) if not x[0][1] and any(w in x[3] for w in BEFORE) else at[x[5]] if x[1] in '住旅' and x[5] in at else key(x[0]))   # 月の分からない出来事のうち、後に起きたことの日付が分かるものは BEFORE の位置に置く
def shop(x):   # 店の項目の題：食べた品か飲んだ品があれば、それを書く
    a = [t for t in x['ate'] if not re.search('酒|ビール|ウイスキー|アブサン|シャンパン', t)]
    k = {'洋食': '洋食店', '菓子': '菓子店', 'うなぎ': 'うなぎ店', 'そば': 'そば店', '喫茶': '喫茶店', 'その他': ''}.get(x['kind'], x['kind']); s = f'{k}「{x["shop"]}」' if k else x['shop']
    return x.get('title') or f'{s}で{re.sub("（.*?）", "", (a or x["ate"])[0])}を{"食べる" if a else "飲む"}' if x['ate'] or x.get('title') else s + ('に通う' if x['year_to'] else 'に行く')
def work(w):
    """作品の見出し（どこに何を発表したか）と、見出しに入れない補足"""
    q = lambda x: '『' + x.replace('『', '「').replace('』', '」') + ('」' if x.count('「') > x.count('」') else '') + '』'
    t = q(re.sub('（[^（）]*）$', '', w['title']) if w.get('author') == '三好達治' else w['title']); v = (w.get('venue') or '').strip('」 　'); k = w.get('venue_kind'); long = w.get('to') and w['to'] != w['from'] and '作品集・連作' not in (w.get('note') or '')
    if k == '上演': return f'{t}が上演される', v
    if k == '単行本':
        m = re.search('『(.+)』', v); z = lambda a: re.sub(r'[\s「」『』]|（.*?）', '', a); same = lambda a, b: len(z(a)) == len(z(b)) and sum(x == y for x, y in zip(z(a), z(b))) > len(z(a)) * .7   # 新旧の字体の違いは同じ題とみなす
        return (f'{t}を刊行', clean(v)) if not m or same(m[1], w['title']) else (f'{q(m[1])}に{t}を収録', re.sub('^（(.*)）$', r'\1', clean(v.replace(m[0], '').strip('・ 　'))))
    if not v: return f'{t}を発表', ''
    if w.get('venue_kind') == '雑誌' and w['venue'] == w['title'] and '個人誌' in (w.get('note') or ''): return f'雑誌『{w["title"]}』を創刊', ''   # 個人誌
    a, _, b = v.partition('（'); a = a.strip(); p = a.split('・'); p = p if all(x.endswith('新聞') for x in p) else [a]
    return ''.join(map(q, p)) + f'に{t}を' + ('連載' if long else '発表'), b[:-1] if b.endswith('）') else b
BIRTH = {'筒井康隆': '大阪市', '直木三十五': '大阪の安堂寺町', '開高健': '大阪の天王寺', '福沢諭吉': '大坂', '仮名垣魯文': '江戸の京橋', '小泉八雲': 'レフカダ島（現・ギリシャ）', '二葉亭四迷': '江戸の市ヶ谷'}
BORN = {'北原白秋': '生地は熊本県玉名郡関外目村（現・南関町）とする出典もある'}   # 出典で生地が食い違う人
# 旅先の見出し。説明文の語で判定し、上から順に当てはめる
STAY = (('勾留|収監|検挙|警察署', '{}で勾留される'), ('勤労動員', '{}に勤労動員'), ('入営', '{}で入営'), ('従軍|出征|軍艦', '{}に従軍'), ('入院', '{}で入院'), ('静養', '{}で静養'), ('療養(?!中の|先)|養生|保養', '{}で療養'),
        ('疎開', '{}に疎開'), ('調査', '{}で調査'), ('帰省|帰郷|養母.*戻る', '{}に帰省'), ('旅行|の旅|外遊|周遊|渡米|渡英|渡航|招待|招き|見学', '{}へ旅行'), ('講演|演説', '{}で講演'), ('訪ね|訪問', '{}を訪ねる'))
# 住まいのうち、自分の家を構えていない住み方。所在を述べる最初の文だけで判定する（後の文は次の住まいや前の住まいを述べることがある）
LODGE = (('仮寓|仮住', '{}に仮住まい'), ('居候|同宿|寄寓|身を寄せ|下宿に落ち着|(?:家|宅|方)に[^。、]{0,4}同居', '{}に身を寄せる'), ('(?<!学)寮|寄宿舎(?!向き)', '{}の寮に入る'), ('寄宿', '{}に寄宿'), ('下宿', '{}に下宿'), ('療養|静養', '{}で療養'), ('旅館(?![^。、]{0,4}(?:わき|裏|主人))|ホテル|滞在', '{}に滞在'))
def lodge(s):
    t = re.sub('（.*?）', '', clean(s.get('detail')).split('。')[0]) if '寄宿舎向き' in (s.get('detail') or '') else clean(s.get('detail')).split('。')[0]; a = s.get('end') and s['end'] - s['start']
    f = next((f for k, f in LODGE if re.search(k, t)), None)
    if not f and re.search(r'約\d+日', t + (s.get('start_note') or '') + (s.get('end_note') or '')): f = '{}に滞在'
    if not f and a and a < .17: f = '{}に住む'   # 2 か月以内で住み方が分からない住まいは、移住とも滞在とも決めない
    return '{}に居候' if f and '居候' in t else f
def addr(s): return re.sub('（.*?）', '', clean(s.get('detail'))).split('。')[0].strip()
def town_name(s):   # 説明文の最初の文に書かれた町の名前（「熊本 北千反畑町78」→「北千反畑町」）。読み取れなければ空
    t = re.sub(r'^.*(?:[都道府県]|[^町村]市(?!谷)|[^町村]区|郡)\s*(?=\S)', '', addr(s))
    m = re.search(r'([^\s\d、・「」『』/→ぁ-ん]{1,8}?(?:町|村))(?![谷役長立内]|に近)', t); q = re.sub('^(?:本郷|牛込|神田|赤坂|浅草|本所|下谷|小石川|芝|麻布|日本橋|四谷)(?=..)', '', m[1]) if m else ''; return '' if q in ('町', '村') else q
def heading(n, s):
    """住まいは、直前の住まいとの関係で転居・移住・戻るを分ける。旅先は滞在の目的で分ける"""
    if f := FACTS.get(f'題|{n}|{s["start"]}'): return f['text']   # 規則で正しい見出しにならない項目
    p = re.sub('^.*から(.+)への旅$', r'\1', place(s)); t = clean(s.get('detail'))
    if s['kind'] == '季節の滞在': return f'{p}で避暑'
    if p == '航海': return '船で移動する'
    if q := re.match('航海（(.+?)→(.+?)）', p): return f'{q[1]}から{q[2]}へ航海'
    if s['kind'] != '居住':
        for k, f in STAY:
            if re.search(k, t): return f.format(p)
        return f'{p}に立ち寄る' if s.get('end') and s['end'] - s['start'] < .006 else f'{p}に滞在'
    before = [u for u in P[n] if u['kind'] == '居住' and u['start'] < s['start']]
    if s.get('country') != '日本' and '留学' in t: return f'{p}に留学'
    if '疎開' in t: return f'{p}に疎開'
    if (f := lodge(s)) and (not before or place(max(before, key=lambda u: u['start'])) != p): return f.format(p)
    if not before: return f'{p}に住む'
    prev = max(before, key=lambda u: u['start']); area = lambda u: (u.get('country'), (u.get('pref') or '')[:2])
    near = prev.get('end') and s['start'] - prev['end'] < .2   # 前の住まいから続けて移ったときだけ「どこから」を書く
    if not p: return '転居'
    if s['area'] == '東京（町名不明）' and prev.get('pref') == '東京都': return '東京内で転居'
    if place(prev) == p:
        now = lambda u: re.findall('現・([^）]*)', clean(u.get('detail')).split('。')[0])   # 住所の文が同じでも、現在の町名が違えば別の家
        if addr(prev) == addr(s) and not (now(prev) and now(s) and now(prev) != now(s)): return f'{p}の住まいに戻る'
        a, b = town_name(prev), town_name(s); return f'{p}の{b}へ転居' if near and a and b and a != b else f'{p}内で転居'
    if any(place(u) == p for u in before): return f'{p}に戻る'
    return f'{p}へ移住' if area(prev) != area(s) else f'{p}へ転居'
NOUN = lambda t: bool(t) and not re.search('[ぁ-ん]$|、|→|(?:同居|帰国|疎開|独居|転入|居候|店員|住み込み|と下宿|再び下宿|在学|同宿|寄寓|自炊|誕生|生活|滞在|奉公|入学|通学|帰郷|転居|上京|移転|に下宿|に仮寓|に寄宿|に止宿)$', t)   # 場所の名前だけの文か
def stay_len(s):
    """そこにいた期間の (表示, 年数)。出典の日付の細かさより細かくは書かない。分からないときは None"""
    p, q = s.get('start_precision'), s.get('end_precision')
    if not s.get('end') or q == '記載なし': return None
    y = s['end'] - s['start']; a, b = stay_dt(s, 'start'), stay_dt(s, 'end')
    if p == q == '日' and a[2] and b[2] and a[1] and b[1]:
        d = (datetime.date(b[0], b[1], b[2]) - datetime.date(a[0], a[1], a[2])).days + 1
        if d < 1: return None
        if d <= 60: return f'{d}日間', d / 365.25
        y = d / 365.25
    rough = not {p, q} <= {'日', '月'}
    if y <= 0 or y < 1 and {p, q} & {'年', '季節'}: return None
    m = round(y * 12)
    if {p, q} & {'年', '季節'}: t = f'{max(1, round(y))}年'
    elif m < 1: return None
    else: t = (f'{m // 12}年' if m >= 12 else '') + (f'{m % 12}か月' if m % 12 else '')
    return ('約' if rough else '') + t, y
def bar(v):   # 期間の長さの棒。10 年で最大の長さになる
    return f'<i style="width:{max(3, min(v[1], 10) * 12):.0f}px"></i><b>{v[0]}</b>'
def stayed(s):   # 離れる項目がない滞在は、着いた項目に期間を出す
    return f'<p class="len">ここに滞在 {bar(v)}</p>' if (v := stay_len(s)) else ''
def left(s, fr, h, t):
    """移る項目の本文。「（期間）いた（場所）を離れ、（移った先）へ転居。」の1文で始める"""
    a, _, b = t.partition('。'); v = re.search('(?:へ|に)?(?:転居|移住|戻る)$', h); v = v[0] if v and v[0][0] in 'へに' else 'へ転居'
    bare = lambda x: re.sub('（(?:[^（）]|（[^（）]*）)*）', '', x).strip()
    if a in ('転居', '移住', '戻る'): a, _, b = b.partition('。')   # 「転居。（住所）。」の書き方
    a = re.sub('(^|、)' + re.escape(bare(fr)) + '[村町区市]?から、?', r'\1', re.sub('^[^。、（）]{1,30}から、?(?=.*(?:移|転居))', '', a))
    if a in ('転居', '移住', '戻る'): a, _, b = b.partition('。')
    if not re.search('(?:[へに](?:転居|移住|移り|移る|戻り|戻る|帰り|帰る)|上京|帰郷|帰国|帰京)', a):
        if NOUN(bare(a)) and re.search('(?:[0-9０-９]|丁目|番地|[町村区市方宅荘館寮]|借家|貸家|付近)$', bare(a)): a += v
        else: a, b = h, '。'.join(x for x in (a, b) if x)
    a = re.sub('^' + re.escape(bare(fr)) + '[村町区市]?から(?=転居$|移住$)', '', a)
    a = re.sub('(教師|書生)へ(?:転居|移住)$', r'\1になる', re.sub('(学校|予備校)へ(?:転居|移住)$', r'\1へ移る', a))
    k = stay_len(s); bar_ = f'<i class="bar" style="width:{max(3, min(k[1], 10) * 12):.0f}px"></i><b>{k[0]}</b>いた' if k else ''
    return f'<p>{bar_}{e(fr)}を離れ、{e(a.rstrip("。"))}。{e(b)}'
def home_before(n, s, h):
    """この住まいへ移る直前の住まいと、その呼び名。続けて移ったと言えないときは None"""
    if s['kind'] != '居住': return None
    u = [u for u in P[n] if u['kind'] == '居住' and u['start'] < s['start']]
    if not u: return None
    u = max(u, key=lambda u: u['start']); p = place(s)
    if u['area'] == '東京（町名不明）' or not (h.endswith('内で転居') or u.get('end') and s['start'] - u['end'] < .2): return None
    fr = place(u) if place(u) != p else town_name(u) if not h.endswith('内で転居') and town_name(u) else addr(u)
    return (u, fr) if fr != p and NOUN(fr) else None
def moved(n, s, h, t):
    """転居の説明文。最初の文を「（前の住まい）から（移った先）へ転居」にする"""
    v = re.search('(へ|に)(転居|移住|戻る)$', h) or re.search('()(転居)$', h); u = [u for u in P[n] if u['kind'] == '居住' and u['start'] < s['start']]
    if not v or not u or not t or h.endswith('住まいに戻る'): return t
    u = max(u, key=lambda u: u['start']); p = place(s)
    if u['area'] == '東京（町名不明）': return t   # 前の住所が分からない
    if not (h.endswith('内で転居') or u.get('end') and s['start'] - u['end'] < .2): return t   # 前の住まいから続けて移ったときだけ「どこから」を書く
    fr = place(u) if place(u) != p else town_name(u) if not h.endswith('内で転居') and town_name(u) else addr(u)
    if not NOUN(fr) or re.search(re.escape(fr) + '[村町区市]?から', t) or re.match('[^。、]{1,20}から、', t): return t
    a, _, b = t.partition('。'); w = v[1] or 'へ'
    if re.search('から.+へ(?:転居|移住)$', re.sub('（[^（）]*）', '', a)): return t   # 元の文に移る前の場所が書いてある
    if a.endswith('に戻る') and '、' not in a: return f'{fr}から{t}'
    q = re.search('（(?!.*現・)[^（）0-9]*）$', a) if '現・' not in a else None; q = q[0] if q else ''; a = a.removesuffix(q); q = re.sub('(?:転居|移住)）$', '）', q)   # 住所でない注記は、文の後に置く
    return (f'{fr}から{a}{w}{v[2]}{q}' if NOUN(re.sub('（[^（）]*(?:（[^（）]*）[^（）]*)*）', '', a).strip()) else f'{fr}から{v[2]}。{a}{q}') + ('。' + b if b else '')
def member(n): return [(o['org'], m) for o in DD['orgs'] for m in o['members'] if m['name'] == n and not m.get('unverified') and m.get('from')]
def noschool(n, t):
    """学校の項目に書いてある通学・入学・卒業だけの文を、住まいの説明文から除く"""
    O = [re.sub('（.*?）|高等|尋常|[（(].*', '', o) for o, _ in member(n)]
    def dup(x):
        if not re.search('(?:通う|通学|入学|卒業|進学|在学|編入学?|転校)(?:（[^）]*）)?$', x) or re.search('下宿|寄寓|寄宿|同居|住[むみ]|上京|宅|家|戻る|働き', x): return False
        k = re.findall('[一-龥々ァ-ヶー]+?(?:小学校|中学校?|大学|高等学校|学院|予科|高校)', re.sub('（.*?）|高等|尋常', '', x)); return bool(k) and all(any(q.removesuffix('校') in o or o in q for o in O) for q in k)
    q = t.split('。'); return '。'.join(q[:1] + [x for x in q[1:] if not dup(x)])
ALIVE = {'筒井康隆'}   # 存命の人。没年と「死去」の項目を出さない（最後の住まいの終わりは、住んでいることを確かめた時点）
def life(n): S = P[n]; return min(s['start'] for s in S), max(s['end'] or s['start'] for s in S)
def schools(n): return list(dict.fromkeys(l['school'] for l in E_['labels'] if l['name'] == n and not l.get('unverified')))
# 潮流の名前を読むための戦争の期間と出来事。(短い名前, 開始, 終了, 説明)
WARS = (('日清戦争', 1894.58, 1895.3, '1894年8月〜1895年4月'), ('日露戦争', 1904.1, 1905.68, '1904年2月〜1905年9月'), ('第一次大戦', 1914.57, 1918.87, '1914年7月〜1918年11月。日本は1914年8月に参戦'),
        ('日中・太平洋戦争', 1937.52, 1945.62, '日中戦争は1937年7月から、太平洋戦争は1941年12月から。1945年8月に終戦'))
MARKS = (('明治維新', 1868.0, 1868.0, '1868年'), ('関東大震災', 1923.67, 1923.67, '1923年9月1日'), ('占領期', 1945.67, 1952.32, '連合国軍の占領。1945年9月〜1952年4月'))
def lifebar(n, ev):
    T = lambda d: frac(d[0], d[1] or 7, min(d[2] or 1, 28)); a, b = life(n); y0, y1 = int(a), int(b) + 1; X = lambda t: 92 + (t - y0) / (y1 - y0) * 1000; rows = []; o = ''; y = 34
    def lanes(items):
        L = []
        for t0, t1, lab, href in sorted(items):
            k = next((i for i, z in enumerate(L) if z <= t0 + .01), None)
            if k is None: L.append(0); k = len(L) - 1
            L[k] = max(t1, t0 + .1); yield k, t0, t1, lab, href
        rows.append(len(L))
    mk = lambda t, h: f'#y{int(t)}'
    st = [(s['start'], s['end'] or s['start'] + .3, place(s), '') for s in P[n] if s['kind'] == '居住']
    t = a; free = []   # 住まいの記録がない期間には、従軍・洋行・帰省などの滞在先を白い帯で入れる
    for x0, x1, *_ in sorted(st):
        if x0 - t > .05: free.append((t, x0))
        t = max(t, x1)
    if b - t > .05: free.append((t, b))
    for f0, f1 in free:
        c = f0
        for s in sorted((s for s in P[n] if s['kind'] != '居住' and s['start'] < f1 and (s['end'] or s['start'] + .1) > f0), key=lambda s: s['start']):
            x0, x1 = max(c, s['start']), min(f1, s['end'] or s['start'] + .1)
            if x1 - x0 > .02: st.append((x0, x1, place(s), 'b0')); c = x1
    t = a; q = []   # それでも 3 か月以上残る期間は、住所不明と示す
    for x0, x1, *_ in sorted(st):
        if x0 - t >= .25: q.append((t, x0, '住所不明', 'bq'))
        t = max(t, x1)
    st += q
    sc = [(fy(m['from']), fy(m['to']) if m.get('to') else fy(m['from']) + 1, x['org'], '') for x in DD['orgs'] for m in x['members'] if m['name'] == n and m.get('from') and not m.get('unverified')]
    gr = [(fy(m['from']), min(b, fy(m['to'])) if m.get('to') else fy(m['from']) + 1, x['group'], '') for x in A['groups'] for m in x['members'] if m['name'] == n and m.get('from') and not m.get('unverified')]
    for lab, it, cl in (('住まい', st, 'b1'), ('学校・仕事', sc, 'b2'), ('会・雑誌', gr, 'b3')):
        if not it: continue
        g = ''
        for k, t0, t1, tx, c_ in lanes(it):
            w = max(3, X(t1) - X(t0) - 1.5); yy = y + k * 20; cut = int((w - 6) / 11.5); s = tx if len(tx) <= cut else (tx[:max(0, cut - 1)] + '…' if cut >= 3 else '')
            g += f'<a href="{mk(t0, 0)}"><title>{e(tx)}（{span(t0, t1)}）</title><rect class="{c_ or cl}" x="{X(t0):.1f}" y="{yy}" width="{w:.1f}" height="17" rx="2"/>' + (f'<text x="{X(t0) + 4:.1f}" y="{yy + 13}" class="in {c_ or cl}">{e(s)}</text>' if s else '') + '</a>'
        o += f'<text x="0" y="{y + 13}" class="rl">{lab}</text>{g}'; y += rows[-1] * 20 + 10
    for lab, k in (('作品', '作'), ('交流', '交')):
        it = [x for x in ev if x[1] == k]
        if not it: continue
        o += f'<text x="0" y="{y + 13}" class="rl">{lab}</text>' + ''.join(f'<a href="{mk(x[0][0], 0)}"><title>{e(x[2])}（{x[0][0]}年{x[0][3] if x[0][1] else ""}）</title><circle style="--d:{X(T(x[0])) / 1110:.2f}s" cx="{X(T(x[0])):.1f}" cy="{y + 9}" r="5" class="d{k}"/></a>' for x in it); y += 26
    war = ''.join(f'<g><title>{w}（{d}）</title><rect class="war" x="{X(max(a_, y0)):.1f}" y="26" width="{X(min(b_, y1)) - X(max(a_, y0)):.1f}" height="{y - 26}"/><text x="{min((X(max(a_, y0)) + X(min(b_, y1))) / 2, 1108 - len(w) * 5):.1f}" y="{y + 12}" class="wt">{w}</text></g>' for w, a_, b_, d in WARS if b_ > y0 and a_ < y1); y += 16
    ax = war + ''.join(f'<path d="M{X(t):.1f} 26V{y - 16}" class="gr"/><text x="{X(t):.1f}" y="10" class="ax">{t}</text><text x="{X(t):.1f}" y="22" class="ag">{t - y0}歳</text>' for t in range((y0 + 9) // 10 * 10, y1 + 1, 10))
    return f'<svg class="life" viewBox="0 0 1110 {y + 4}" role="img" aria-label="{e(n)}の一生の一覧">{ax}{o}</svg>'
TOKYO = (35.52, 139.52, 35.84, 139.93); JP = (24, 128, 46, 146)
inb = lambda g, b: b[0] <= g[0] <= b[2] and b[1] <= g[1] <= b[3]
def inside(g, R):   # 点が多角形の中にあるか
    c = False
    for q in R:
        for (a, b), (y, z) in zip(q, q[1:]):
            if (b > g[1]) != (z > g[1]) and g[0] < (y - a) * (g[1] - b) / (z - b) + a: c = not c
    return c
WARDS = json.load(open(f'{H}/wards.json', encoding='utf-8')) if os.path.exists(f'{H}/wards.json') else {}
BD = json.load(open(f'{H}/bounds.json', encoding='utf-8')) if os.path.exists(f'{H}/bounds.json') else {'at': {}, 'g': []}; NOW = '20230101'
LATE = '19701001 19751001 19801001 19851001 19951001 20001001 20050101 20100329 20150101 20200101 20230101'.split()
def snap(t, code):
    """時点 t（年の小数）に使う境界の日付。市町村の変更は 4 月 1 日が多いので、3 月までは前の年末、4 月からはその年末の境界にする。東京市が 35 区になったのは 1932 年 10 月 1 日"""
    y = int(t)
    if t < 1920.25: return '19200101'
    if t < 1970.75: y -= t - y < (.75 if code == 13 and y == 1932 else .25); return f'{min(y, 1968)}1231'
    return [d for d in LATE if int(d[:4]) + (int(d[4:6]) - 1) / 12 <= t][-1]
TK = lambda s: bool(geo(s)) and inb(geo(s), TOKYO) and s.get('pref') not in ('千葉県', '埼玉県', '神奈川県')
VAGUE = re.compile('・|航海|^(九州|南九州|信州|伊豆|北海道|関東|関西|飛騨|四国|京阪神|水郷|瀬戸内海|薩摩半島|小笠原|富士山|富士の裾野|赤城山|榛名山|駒ヶ岳|布良|由良|東山温泉|黒川発電所|黒髪村|川岸村|千倉|御坂峠|西灘|東海道|当別|九十九里|助川|湊町|芦原温泉)')   # 広い範囲を指す地名と、代表点が当時の村の境界の外にある地名。境界を出さない
def ward(s):
    """当時どの市区町村にあり、今どこにあるか。境界は bounds.py が作る。年ごとの境界がない時期は「当時」と書かず、使った境界の年を書く"""
    g = geo(s); at = lambda d: BD['at'].get(f'{g[0]},{g[1]}|{d}'); now = g and at(NOW)
    if not now or not TK(s) and VAGUE.search(place(s)) or re.search('・|ほか', s.get('pref') or ''): return None
    t = s['start']; tk = TK(s); d = snap(t, 13 if tk else 0); old = at(d) if t >= 1889.25 or tk and t >= 1878.84 else None
    if old and not tk:   # 市の代表点は、当時の市街の外にあることがある。地名が今の市の名と同じで、当時の町村名が本文にもないときは、当時の名前を出さない
        c, m = (re.sub('[市町村区]$', '', x[0].split('郡')[-1]) for x in (old, now)); q = place(s)
        if q == '花巻' and t < 1929.27 or c != m and q.startswith(m) and c not in f"{q}{s.get('detail')}{s.get('note')}": old = None   # 花巻町と花巻川口町の境は、データと生家の記録が合わない
    if not old: return [None, '', now[1], now[0]]
    same = 1920 <= t < 1969 or tk and re.fullmatch('..?.?区', old[0]) and t < 1920   # 東京の 15 区の境界は 1920 年まで大きく変わらない
    return [old[1], f"{'当時' if same else d[:4] + '年'} {old[0]}", now[1], now[0]]
def region(g): return '' if inb(g, JP) else 'アメリカ' if g[1] < -30 else 'ヨーロッパ' if g[0] > 34 and g[1] < 45 else '中東' if g[1] < 60 else 'アジア'   # 海外の地域。国内は空
HEAD = '<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title><meta name="description" content="{d}"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:image" content="https://on6848.github.io/bungo-nenpu/og.jpg?v={v}"><meta name="twitter:card" content="summary_large_image">{x}<link rel="stylesheet" href="{r}style.css"></head>'.replace('{v}', __import__('hashlib').md5(open(f'{H}/og.jpg', 'rb').read()).hexdigest()[:6])   # カバー画像を変えたら URL も変え、共有先に残る古い画像を使わせない
def extra_json(f):
    """調査で足すデータ。ファイルがなければ、その欄を出さない"""
    return json.load(open(f'{H}/{f}', encoding='utf-8')) if os.path.exists(f'{H}/{f}') else {}
CTX, LIKES, AGES = extra_json('context.json'), extra_json('likes.json'), extra_json('ages.json')
SHOPS = extra_json('shops.json'); LECTURES = extra_json('lectures.json'); AOZORA = extra_json('aozora.json'); MODE = extra_json('modes.json'); [s.update(ride=MODE[f'{n}|{s["start"]}']) for n in P for s in P[n] if f'{n}|{s["start"]}' in MODE]; READ = {}   # 「著者|題」→ 青空文庫の本文。READ は「著者|見出し」→ 本文
WORKS = {k: v for f in sorted(os.listdir(H)) if re.fullmatch(r'works-.*\.json', f) for k, v in extra_json(f).items()}   # 「著者|題」→ どんな作品かの 1 文
FACTS = extra_json('facts.json')   # 「定義|集まり|人物|始まり」→ 表示用の説明文 text、在学の終わり方 end、説明文から分けた出来事 events
def ending(m, f):   # 在学の終わり方。記録から分からないときは None（年譜では「離れる」）。facts.json の false は、終わりを events に書いてあることを表す
    if f.get('end'): return f['end']
    if 'end' in m: return m['end']   # 学校の調査で確かめた終わり方（卒業・中退・修了・転校、不明は None）
    t = m.get('note') or ''; g, q = '卒業' in t, bool(re.search('中退|退学|除籍', t))
    return '卒業' if g and not q else '中退' if q and not g else None
ICON.update({'講': '<path d="M12 3a3 3 0 0 1 3 3v5a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3zM6 11a6 6 0 0 0 12 0M12 17v4M8 21h8"/>'})
ICON.update({'店': '<path d="M4 10v10h16V10M3 10l2-6h14l2 6zM9 20v-6h6v6"/>', '酒': '<path d="M8 3h5v4c0 2 3 3 3 7v6H5v-6c0-4 3-5 3-7zM18 16h4l-1 4h-2z"/>', '書簡': '<path d="M3 6h18v13H3zM3 7l9 7 9-7"/>', '国': '<path d="M3 21h18M5 21V10M10 21V10M14 21V10M19 21V10M2 10l10-7 10 7z"/>', '街': '<path d="M3 21h18M5 21V4h8v17M13 21V9h6v12M8 8h2M8 12h2M8 16h2"/>',
    '食べ物': '<path d="M3 11h18a9 9 0 0 1-18 0zM9 7c-1-2 1-3 0-5M14 7c-1-2 1-3 0-5"/>', '飲み物': '<path d="M5 8h12v7a6 6 0 0 1-12 0zM17 10h2a2.5 2.5 0 0 1 0 5h-2M9 2v3M13 2v3"/>',
    '好きなもの': '<path d="M12 20s-8-5-8-11a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 9c0 6-8 11-8 11z"/>', '趣味': '<path d="M12 3l2.7 5.6 6.1.8-4.5 4.2 1.2 6L12 16.7 6.5 19.6l1.2-6L3.2 9.4l6.1-.8z"/>',
    '苦手': '<circle cx="12" cy="12" r="9"/><path d="M8 16c2-2 6-2 8 0M9 9h.01M15 9h.01"/>', '習慣': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 3"/>',
    '人柄': '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-5 4-7 8-7s7 2 8 7"/>', '身なり': '<path d="M8 3h8l6 3v8h-5v7H7v-7H2V6zM8 3l6 9M16 3l-7 11M7 14h10"/>',
    '動物': '<path d="M5 9V4l4 3h6l4-3v5c2 6-2 11-7 11S3 15 5 9zM9 12h.01M15 12h.01M11 16h2"/>', '口ぐせ・筆名': '<path d="M4 20l1-5L16 4l4 4L9 19zM14 6l4 4"/>'})
def era(n, y, has):
    """その年の日本の出来事と、本人がそのとき住んでいた土地の出来事。本人の出来事とは別の囲みにする"""
    a, b = life(n)
    if not int(a) <= y <= int(b): return ''
    ymd = lambda d: [int(v) for v in d.split('-')] + [0, 0]
    def lived(x):
        v = ymd(x['date']); t = frac(v[0], v[1] or 7, v[2] or 1)
        return any(s['kind'] == '居住' and s['start'] <= t <= (s['end'] or s['start'] + .3) and (s.get('area') in x.get('areas', []) or s.get('place_name') in x.get('place_names', []) or s.get('pref') in x.get('prefs', []) or s.get('country') in x.get('countries', [])) for s in P[n])
    o = ''
    for k, lab, q in (('街', '住んでいた土地', [x for x in CTX.get('place', []) if ymd(x['date'])[0] == y and lived(x)]), ('国', '日本', [x for x in CTX.get('japan', []) if ymd(x['date'])[0] == y and (x.get('rank') == 1 or has)])):
        if not q: continue
        li = []
        for x in sorted(q, key=lambda x: ymd(x['date'])):
            v = ymd(x['date']); d = (f'{v[1]}月' if v[1] else '') + (f'{v[2]}日' if v[2] else '')
            li.append((x.get('rank') == 1, f'<li><time>{d}</time><p><b>{e(x["title"])}</b>{e(x["text"])}<a href="{e(x["url"])}" target="_blank" rel="noopener" title="{e(x["src"])}">出典</a></p></li>'))
        # 件数が多い年は畳む。開戦・終戦などの重要な出来事（rank 1）は畳まない。重要度がない土地の出来事は先頭の 5 件を残す
        keep = [m or (k == '街' and j < 5) for j, (m, _) in enumerate(li)] if len(li) > 6 else [True] * len(li)
        rest = [h for f, (_, h) in zip(keep, li) if not f]
        more = f'<details><summary>ほかの出来事 {len(rest)} 件</summary><ul>{"".join(rest)}</ul></details>' if rest else ''
        o += f'<div class="eg"><p>{ico(k)}{lab}の出来事</p><ul>{"".join(h for f, (_, h) in zip(keep, li) if f)}</ul>{more}</div>'
    return f'<aside class="era-box">{o}</aside>' if o else ''
def read(n, h):   # 青空文庫で読める作品に付ける、本と雲のアイコンのリンク
    u = READ.get(f'{n}|{h}')
    return f'<a class="ao" href="{e(u)}" target="_blank" rel="noopener" title="青空文庫で読む" aria-label="{e(h)}：青空文庫で読む"><svg viewBox="0 0 28 24" aria-hidden="true"><use href="#ao"/></svg></a>' if u else ''
def figure(p):
    lic = f'<a href="{e(p["licurl"])}" target="_blank" rel="noopener">{e(p["lic"])}</a>' if p['licurl'] else e(p['lic'])
    return f'<figure class="ph"><img src="../img/{e(p["file"])}" alt="{e(p["cap"])}" width="{p["w"]}" height="{p["h"]}" loading="lazy"><figcaption>{e(p["cap"])}<small>{e(p["by"])}{"／" if p["by"] else ""}{lic}／<a href="{e(p["page"])}" target="_blank" rel="noopener">Wikimedia Commons</a></small></figcaption></figure>'
def kuten(h):
    """句点を使った段落は、最後の文にも句点を付ける"""
    def f(m):
        i = re.search(r'(?:<span class="flag">[^<]*</span>|<a [^>]*>出典</a>|</?small>|</span>)*$', m[2]).start(); t = html.unescape(re.sub('<[^>]+>', '', m[2][:i])).strip()
        return m[0] if 'plot' in m[1] or '。' not in t or t[-1] in '。！？' else m[1] + m[2][:i] + '。' + m[2][i:] + '</p>'
    return re.sub(r'(<p(?: [^>]*)?>)((?:(?!</p>).)*)</p>', f, h, flags=re.S)
TAB = {'文豪': ICON['会'], '潮流': '<path d="M3 6h9M7 12h10M12 18h9" stroke-width="3.500"/>', '場所': '<path d="M12 21c-5-6-7-9-7-12a7 7 0 0 1 14 0c0 3-2 6-7 12z"/><circle cx="12" cy="9" r="2.500"/>', '豆知識': '<path d="M9 18h6M10 21h4M8.500 14.500a6 6 0 1 1 7 0c-.6.5-1 1.200-1 2v1.500h-5V16.500c0-.8-.4-1.500-1-2z"/>'}
def tabs(r=''):   # どのページでも同じ 4 つを画面の下に固定するメニュー。r は人物のページから入口への道
    return '<nav class="tabs" aria-label="画面の切り替え">' + ''.join(f'<a href="{r}#{i}"{" aria-current=true" if r and i == "people" else ""}><svg viewBox="0 0 24 24" aria-hidden="true">{TAB[t]}</svg>{t}</a>' for i, t in (('people', '文豪'), ('trend', '潮流'), ('places', '場所'), ('wards', '豆知識'))) + '</nav>'
NOTE = {k: v for k, v in extra_json('notes-people.json').items() if k not in SLUG}   # 一覧にいない人物の説明 {名前: {text, src, url}}
NOTE_RE = re.compile('|'.join(map(re.escape, sorted(NOTE, key=len, reverse=True))) or '(?!)')
def gloss(h):
    """年譜の 1 項目ごとに、説明のある人物の最初の名前を、押すと説明が出るボタンにする"""
    used = set(); seen = set(); off = 0; o = []
    for t in re.split(r'(<[^>]+>)', h):
        if t.startswith('<'):
            if re.match(r'<li class="it|<li><time', t): seen = set()
            if re.match(r'<(a|script|summary|button|h2)[ >]', t): off += 1
            elif re.match(r'</(a|script|summary|button|h2)>', t): off -= 1
        elif not off: t = NOTE_RE.sub(lambda m: m[0] if m[0] in seen or seen.add(m[0]) or used.add(m[0]) else f'<button type="button" class="gl">{m[0]}</button>', t)
        o.append(t)
    return ''.join(o), used
PAIR = collections.Counter(p for c in C['events'] if not c.get('unverified') for p in itertools.combinations(sorted({m for m in c['people'] if m in SLUG}), 2))   # 2 人の組ごとの交流の記録の件数
def local(pts, S):
    """2 枚目の地図の範囲 [[題, [南, 西, 北, 東]]]。各地点の l に番号を入れる。移動の出発地と到着地が両方入る、いちばん狭い範囲（市・町 → 都道府県）を選ぶ。東京は区部を 1 つの範囲とする"""
    at = {p['i']: p for p in pts}; row = lambda p: S[p.get('m', p['i'])]; tokyo = lambda p: inb(p['g'], TOKYO); G = collections.defaultdict(list)
    dom = [p for p in pts if inb(p['g'], JP) and not p['r']]; pre = lambda p: '東京' if tokyo(p) else row(p)['pref'] if re.fullmatch('北海道|[^県府都・]+[県府]|京都府', row(p).get('pref') or '') else place(row(p))   # 県をまたぐ旅と、東京の区部の外では、土地の名を題にする
    twn = lambda p: (pre(p), place(row(p)))
    for p in dom:
        G[pre(p)].append(p)
        if not tokyo(p): G[twn(p)].append(p)
    def box(q, w):   # 狭すぎると周りの地名が読めないので、幅を w 度以上にする
        a = [min(p['g'][0] for p in q), min(p['g'][1] for p in q), max(p['g'][0] for p in q), max(p['g'][1] for p in q)]; y, x = max(0, w - a[2] + a[0]) / 2, max(0, w - a[3] + a[1]) / 2; return [round(v, 5) for v in (a[0] - y, a[1] - x, a[2] + y, a[3] + x)]
    size = lambda q: max(max(p['g'][k] for p in q) - min(p['g'][k] for p in q) for k in (0, 1)); B = {}
    for k, q in G.items():
        if k == '東京': B[k] = ['東京', box(q, .03)]
        elif isinstance(k, str): B[k] = [k if any(c[1] == re.sub('[県府]$', '', k) for c in G if isinstance(c, tuple)) and size(q) > 3 * size(G.get((k, k[:-1]), q)) > .009 else re.sub('[県府]$', '', k), box(q, .6 if all(p.get('q') for p in q) else .15)] if k and k != '—' else None   # 場所がおおよそしか分からない県は広めに取る
        else: B[k] = [k[1], box(q, .03)] if size(q) > .003 and size(G[k[0]]) > 3 * size(q) else None
    ks = []; last = None
    def use(p):
        f = at.get(p.get('f')); same = f and f in dom; c = [twn(p)] if not same or twn(f) == twn(p) else []
        k = next((k for k in ([*c, pre(p)] if same and pre(f) == pre(p) else [pre(p), *c]) if B.get(k)), None) if p in dom else None
        return k or (f.get('k') if f else None) or last
    for p in pts: p['k'] = last = use(p)
    first = next((p['k'] for p in pts if p['k']), None)
    for p in pts:
        k = p.pop('k') or first
        if k: ks.append(k) if k not in ks else None; p['l'] = ks.index(k)
    return [B[k] for k in ks]
def person(n):
    ev = events(n); a, b = life(n); S = P[n]; y0 = int(a); ys = collections.defaultdict(list); ph = collections.defaultdict(list)
    f = min(S, key=lambda s: s['start']); l = max((s for s in S if s['end']), key=lambda s: s['end']); q = extra(l.get('end_note'))
    dd = stay_dt(l, 'end'); bi = S.index(f); home = next(x for x in ev if x[5] == bi); born = (home[0], '生', f'{BIRTH.get(n) or ("東京の" if inb(geo(f), TOKYO) else pref(f)) + place(f)}に生まれる', (f'<p class="to">{BORN[n]}</p>' if n in BORN else '') + home[3], home[4], bi); ev = [x for x in ev if x is not home]; died = (dd, '没', '死去', f'<p>{e(q)}</p>' if q and q not in ('没', '死去', '自宅で没') else '', '', None)
    late = lambda x: x[2].endswith(('が弔問', 'が葬儀に参列')) or key(x[0]) > key(dd) and not (x[0][0] == dd[0] and not x[0][1])
    ev = [born] + [x for x in ev if not late(x)] + [died] * (n not in ALIVE) + [x for x in ev if late(x)]
    for x in ev: ys[x[0][0]].append(x)
    for p in PHOTO.get(n, []): ph[p['year']].append(p)
    for y in set(ph) - set(ys): ys[y] = []
    has = {y for y in ys if ys[y]}
    for x in CTX.get('japan', []) + CTX.get('place', []):
        y = int(x['date'][:4])
        if y not in ys and era(n, y, False): ys[y] = []
    num = {i: k for k, i in enumerate((i for i, s in enumerate(S) if s['kind'] == '居住' and spot(s)), 1)}; tl = ''; prev = None
    for y in sorted(ys):
        if prev and y - prev > 1: tl += f'<div class="gap" style="height:{min(12, y - prev - 1) * 24}px"></div>'
        prev = y; li = ''; minor = []
        for d, k, h, body, s, i in ys[y]:
            nd = f'<i class="nd">{num[i] if i in num else {"生": "生", "没": "没", "小": ""}.get(k) if k in "生没小" else ico(i[1] if isinstance(i, tuple) else k)}</i>'
            if isinstance(i, tuple): i = None
            it = f'<li class="it k{k}"' + (f' data-s="{i}"' if i is not None and spot(S[i % RET]) else '') + f'><time>{e('' if d[3] in ('この年', 'この頃') else d[3]).replace('〜', '〜<wbr>')}</time>{nd}<div><h3>{e(h)}{read(n, h)}</h3>{body}{s}</div></li>'
            if k == '小': minor.append((len(li), it))
            li += it
        if len(minor) > 8:   # 多作の年（全集の書誌が数百件ある人がいる）は、主要でない作品を年の末尾に畳む
            for pos, it in reversed(minor): li = li[:pos] + li[pos + len(it):]
            li += f'<li class="more"><details><summary>ほかの作品 {len(minor)} 件</summary><script type="text/html">{kuten("".join(t for _, t in minor))}</script></details></li>'
        fg = ''.join(map(figure, ph.get(y, [])))
        tl += f'<section class="yr{" after" if y > int(b) else ""}" id="y{y}"><h2><b>{y}</b><span>{"・</span><span>".join(dict.fromkeys((wareki(float(y)), wareki(y))))}</span>' + (f'<span>{y - y0}歳</span>' if y <= int(b) else '') + f'</h2><div>{era(n, y, y in has)}<ol>{li}</ol></div>{fg}</section>'
    tl, used = gloss(tl); pts = []; no = 0; LG = legs(S)
    for i, s in enumerate(S):
        if not spot(s): continue
        g, q = spot(s); no += s['kind'] == '居住'; pts.append({'i': i, 'g': g, **({'q': 1} if q else {}), **{k: v for k, v in zip('fb', LG[i]) if v is not None}, 'n': no if s['kind'] == '居住' else 0, 'r': region(g), 'w': ward(s), 't': place(s), 'y': span(s['start'], s['end'] or s['start'])}); u = s.get('ride', {}); pts[-1].update({a: u[c] for a, b, c in (('h', 'f', 'in'), ('k', 'b', 'out')) if b in pts[-1] and c in u})   # 移動手段が分かる移動：h は来るとき、k は帰るとき
    back = {i: (h, d) for i, h, d, *_ in returns(n)}
    for p in [p for p in pts if p['i'] in back]:   # 戻る項目では、旅先から帰り先へ矢印を引く。ピンは帰り先のものを使う
        h, d = back[p['i']]; z = next(q for q in pts if q['i'] == h); p.pop('b'); p.pop('k', 0); u = S[p['i']].get('ride', {}); pts.append({**({'h': u['out']} if 'out' in u else {}), 'i': RET + p['i'], 'm': h, 'g': z['g'], 'n': 0, 'r': z['r'] or p['r'], 'w': z['w'], 't': z['t'], 'y': f'{d[0]}年{d[3]}', 'f': p['i']})
    G = [p['g'] for p in pts]; jp = [g for g in G if inb(g, JP)]; maps = []
    asia = all(90 < g[1] < 150 and g[0] > 15 for g in G)   # 読んでいる項目が国内なら日本・東京、海外なら世界とその地域の地図を出す
    if len(jp) < len(G): maps.append(('東アジア' if asia else '世界', G, 'w'))
    if any(not inb(g, TOKYO) for g in jp): maps.append(('日本', jp, 'd'))
    near = local(pts, S)   # 2 枚目の地図は、読んでいる項目の移動に合わせて範囲を替える
    if near and (len(jp) > 1): maps.append((near[0][0], jp, 'l'))
    for t in dict.fromkeys(region(g) for g in G):
        if t and not asia: maps.append((t, [g for g in G if region(g) == t], t))
    met = collections.Counter(m for c in C['events'] if n in c['people'] and not c.get('unverified') for m in c['people'] if m != n and m in SLUG)
    i = NAMES.index(n); nav = lambda j, c, t: f'<a class="{c}" href="{SLUG[NAMES[j]]}.html"><small>{t}</small>{e(NAMES[j])}</a>' if 0 <= j < len(NAMES) else '<span></span>'
    at = {p['i']: p['g'] for p in pts}; hops = [(at[p[k]], p['g']) for p in pts for k in 'fb' if p.get(k) in at]
    wide = lambda lo, hi: sum((a[1] < -25) != (c[1] < -25) and lo < max(a[1], c[1]) <= hi for a, c in hops)
    if wide(60, 180) >= max(1, wide(-25, 60)):   # 太平洋を渡る移動が大西洋を渡る移動以上にある人は、アメリカを日本の東側に置き、矢印が太平洋を渡るようにする
        far = lambda g: [g[0], g[1] + 360] if g[1] < -25 else g
        for p in pts: p['g'] = far(p['g'])
        maps = [(t, [far(g) for g in q], v) for t, q, v in maps]
    data = json.dumps({'g': {k: [NOTE[k]['text'], NOTE[k]['src'], NOTE[k]['url']] for k in sorted(used)}, 'a': [[p["year"], p["age"], p["file"]] for p in AGES.get(n, [])], 'y': y0, 'e': int(b), 'n': n, 'f': SLUG[n] + '.jpg', 'p': pts, 'b': {i: BD['g'][i] for i in sorted({x for p in pts if p['w'] for x in (p['w'][0], p['w'][2]) if x is not None})}, 'l': near, 'm': [[t, [min(g[0] for g in q), min(g[1] for g in q), max(g[0] for g in q), max(g[1] for g in q)], v] for t, q, v in maps]}, ensure_ascii=False)
    return (HEAD.format(t=f'{n}の年譜', d=f'{n}（{span(a, b)}）が、いつ、どこに住み、何を書き、誰と会ったかを、地図と写真でたどる年譜', x='<link rel="stylesheet" href="../vendor/leaflet.css">', r='../')
        + f'<body class="person"><svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="pen" viewBox="0 0 24 24"><path d="M4 20l1-5L16 4l4 4L9 19zM14 6l4 4"/></symbol><symbol id="ao" viewBox="0 0 28 24"><path d="M9 12a4.200 4.200 0 0 1-.5-8.300A5.800 5.800 0 0 1 19.500 3a4.600 4.600 0 0 1 .5 9z" fill="#cfe0ee"/><path d="M14 12.500C11.500 10.500 7.500 10 3 10.400V21c4.500-.4 8.500 0 11 2 2.500-2 6.500-2.400 11-2V10.400c-4.500-.4-8.500.1-11 2.100zM14 12.500V23" fill="#fff"/></symbol></svg><header class="top"><a href="../index.html">日本近現代文豪年譜</a><p class="here" hidden></p></header><main><div class="hero"><img class="face" src="../img/{SLUG[n]}.jpg" alt="{e(n)}の肖像" width="220" height="280"><div><p class="kana">{KANA[n]}</p><h1>{e(n)}</h1><p class="yrs">{f"{int(a)}年〜" if n in ALIVE else span(a, b)}<span>{OLD.get(n) or wareki(float(a))}〜{"" if n in ALIVE else wareki(float(b))}</span></p>'
        + (f'<p class="tags">{"".join(f"<span>{e(s)}</span>" for s in schools(n))}</p>' if schools(n) else '') + '</div></div>'
        + f'<div class="lifewrap">{lifebar(n, ev)}</div>' + net.net(n, met, PAIR, SLUG, thumb)
        + ('<label class="ctx"><input type="checkbox" checked>時代と土地の出来事も表示する</label>' if CTX else '')
        + f'<div class="cols"><div class="tl">{tl}</div><aside class="maps">' + ''.join(f'<div class="mp{" w" if v == "w" and sum(m[2] in "dl" for m in maps) > 1 else ""}"{" hidden" if v not in "wdl" else ""}><b>{t}</b><div class="map" data-m="{k}"></div></div>' for k, (t, _, v) in enumerate(maps)) + '<p class="now" aria-live="polite"></p></aside></div>'
        + f'<nav class="pn">{nav(i - 1, "pv", "前の人")}{nav(i + 1, "nx", "次の人")}</nav></main>{FOOT}{tabs("../index.html")}<script id="d" type="application/json">{data}</script><script src="../vendor/leaflet.js" defer></script><script src="../pref.js" defer></script><script src="../app.js" defer></script></body></html>')
FACE = {'永井荷風': 'https://commons.wikimedia.org/wiki/File:Kaf%C5%AB_Nagai_1927.jpg', '三島由紀夫': 'https://commons.wikimedia.org/wiki/File:Yukio_Mishima,_1955.jpg'}   # 肖像の出所が国会図書館でない人物
FACE.update({n: v['page'] for n, v in extra_json('faces.json').items() if 'ndl.go.jp/portrait' not in v['page']})
FOOT = '<footer><p>データ：<a href="https://github.com/on6848/bungo-relations-data">文豪の居住地と関係のデータ</a>（CC BY 4.0）。本と雲のアイコン：<a href="https://www.aozora.gr.jp/">青空文庫</a>の本文へのリンク。市区町村の境界：<a href="https://geoshape.ex.nii.ac.jp/city/">『歴史的行政区域データセットβ版』（CODH作成）</a>（<a href="https://doi.org/10.20676/00000447">doi:10.20676/00000447</a>、CC BY 4.0）と<a href="https://nlftp.mlit.go.jp/ksj/">国土交通省 国土数値情報（行政区域）</a>を加工。地図：<a href="https://maps.gsi.go.jp/development/ichiran.html">国土地理院タイル</a>。年齢は満年齢（その年の誕生日を迎えた後）。</p><p>肖像：<a href="https://www.ndl.go.jp/portrait/">国立国会図書館「近代日本人の肖像」</a>。' + '、'.join(f'<a href="{u}">{n}</a>' for n, u in FACE.items()) + 'は Wikimedia Commons（パブリックドメイン）。肖像の写真がない人物は、名前の 1 字を示す。肖像は切り抜いて白黒に、年譜の写真は縮小して掲載。</p></footer>'
WP = 'https://ja.wikipedia.org/wiki/'; KB = 'https://kotobank.jp/word/'; WH = WP + '日本の近現代文学史'
# (名前, 淡く始まる年, 濃く始まる年, 濃く終わる年, 淡く終わる年, 掲載している人のうち出典が名を挙げる人, 時期の根拠, URL)
TREND = [
 ('啓蒙期の文学', 1868, 1868, 1885.6, 1885.6, '福沢諭吉 仮名垣魯文', '明治元年から『小説神髄』（1885年）まで。戯作文学・翻訳文学・政治小説', WH),
 ('写実主義', 1885.6, 1885.6, 1896, 1898, '坪内逍遥 二葉亭四迷 尾崎紅葉 樋口一葉', '『小説神髄』（1885年）から。明治20年代に顕著', KB + '写実主義'),
 ('言文一致運動', 1886, 1886, 1910, 1910, '二葉亭四迷 尾崎紅葉 山田美妙', '「言文一致」の語が使われ、美妙が「です」調の小説を試みた1886年から、文体が確立した明治末期まで', KB + '言文一致運動-61054'),
 ('紅露時代', 1887, 1887, 1897, 1897, '尾崎紅葉 幸田露伴', '尾崎紅葉と幸田露伴が代表的作家だった明治20年代', KB + '紅露時代'),
 ('浪漫主義', 1890, 1890, 1908.9, 1908.9, '森鷗外 樋口一葉 国木田独歩 島崎藤村 泉鏡花 石川啄木 与謝野鉄幹 与謝野晶子 北原白秋 吉井勇', '『舞姫』（1890年）から、雑誌『明星』の終刊（1908年11月）まで', WH),
 ('写生（俳句・短歌の革新）', 1892, 1892, 1902.7, 1902.7, '正岡子規 高浜虚子 河東碧梧桐', '『獺祭書屋俳話』（1892年）から正岡子規の没年（1902年）まで', KB + '正岡子規'),
 ('自然主義', 1900, 1906, 1911, 1920, '島村抱月 国木田独歩 田山花袋 島崎藤村 徳田秋声 正宗白鳥 若山牧水', '1900年代初頭に前期自然主義、『破戒』（1906年）で確立、1910年頃まで最盛期、大正中期まで作品が続く', KB + '自然主義-73587'),
 ('余裕派・高踏派', 1905, 1905, 1912.6, 1912.6, '夏目漱石 森鷗外 鈴木三重吉', '『吾輩は猫である』（1905年）から明治末期', WH),
 ('新傾向・自由律俳句', 1908, 1908, 1940.78, 1940.78, '河東碧梧桐 種田山頭火', '大須賀乙字の論文「俳句界の新傾向」（1908年）から、種田山頭火の没年（1940年）まで', KB + '新傾向俳句-81595'),
 ('耽美派', 1908.9, 1908.9, 1912.6, 1917, '森鷗外 永井荷風 北原白秋 佐藤春夫 谷崎潤一郎 吉井勇', 'パンの会（1908年12月）から大正初期', KB + '耽美派'),
 ('白露時代', 1909, 1909, 1914, 1914, '北原白秋 三木露風', '北原白秋『邪宗門』と三木露風『廃園』（1909年）から、露風『白き手の猟人』（1913年）まで', WP + '三木露風'),
 ('白樺派', 1910.25, 1910.25, 1923.67, 1923.67, '志賀直哉 武者小路実篤 有島武郎 里見弴', '雑誌『白樺』の創刊（1910年4月）から廃刊（1923年8月）まで', KB + '白樺派'),
 ('新現実主義・新思潮派', 1914, 1916, 1927, 1927, '芥川龍之介 菊池寛 室生犀星 久米正雄 松岡譲', '第3次『新思潮』（1914年）から。大正中期・後半の文学', KB + '新現実主義'),
 ('口語自由詩', 1914, 1914, 1924, 1924, '高村光太郎 萩原朔太郎 室生犀星 山村暮鳥', '『道程』（1914年）から『青猫』（1923年）まで', WH),
 ('プロレタリア文学', 1921.1, 1921.1, 1933, 1936, '小林多喜二 中野重治 徳永直 葉山嘉樹', '雑誌『種蒔く人』の創刊（1921年2月）から1935年頃まで', WH),
 ('大衆文学', 1923.75, 1926, 1945.6, 1970, '江戸川乱歩 横溝正史 吉川英治 直木三十五', '関東大震災（1923年9月）の後に形が整った。大正末から昭和前期が最初の最盛期。1960年代後半から質が変わり、しだいにエンターテインメントと呼ばれるようになった', KB + '大衆文学-91290'),
 ('新感覚派', 1924.75, 1924.75, 1927.4, 1927.4, '川端康成 横光利一 岸田國士', '雑誌『文芸時代』の創刊（1924年10月）から終刊（1927年5月）まで。横光利一・川端康成ら', KB + '文芸時代'),
 ('芸術派', 1925, 1925, 1933.8, 1933.8, '梶井基次郎 小林秀雄 三好達治 堀辰雄', '出典が芸術派と呼ぶ作家の活動の時期。梶井基次郎『檸檬』（1925年1月）から、小林秀雄らの雑誌『文学界』の創刊（1933年10月）まで', KB + '芸術派-488743'),
 ('新興芸術派', 1929, 1929, 1931, 1931, '川端康成 井伏鱒二', '十三人倶楽部（1929年）と新興芸術派倶楽部（1930年）', KB + '新興芸術派'),
 ('新心理主義', 1930, 1930, 1932, 1933, '川端康成 横光利一 堀辰雄 伊藤整', '1930年頃から1932年頃まで。伊藤整『感情細胞の断面』（1930年）、評論『新心理主義文学』（1932年）', KB + '新心理主義-537972'),
 ('四季派', 1934.75, 1934.75, 1944.5, 1944.5, '三好達治 堀辰雄 中原中也 立原道造', '第2次『四季』の創刊（1934年10月）から終刊（1944年6月）まで。編集は三好達治・丸山薫・堀辰雄', KB + '四季-72528'),
 ('日本浪曼派', 1935.17, 1935.17, 1938.67, 1938.67, '太宰治 檀一雄', '雑誌『日本浪曼派』の創刊（1935年3月）から廃刊（1938年8月）まで', KB + '日本浪曼派'),
 ('人間探求派', 1939.6, 1939.6, 1941, 1946.78, '中村草田男', '雑誌『俳句研究』1939年8月号の座談会「新しい俳句の課題」から、中村草田男の雑誌『萬緑』の創刊（1946年10月）まで', KB + '人間探求派-1387179'),
 ('無頼派', 1946, 1946, 1950, 1951, '太宰治 坂口安吾 織田作之助 檀一雄 石川淳 田中英光', '太平洋戦争の終結（1945年8月）後、1946年から1949〜50年にかけて', KB + '無頼派'),
 ('戦後派', 1946, 1946, 1951, 1951, '三島由紀夫 大岡昇平 安部公房', '太平洋戦争の終結（1945年8月）後、1946年から1950年頃までに登場した新人', KB + '戦後派文学'),
 ('第三の新人', 1950, 1953, 1956, 1956, '遠藤周作 吉行淳之介', '昭和20年代後半に登場。安岡章太郎・吉行淳之介ら。名は1953年1月の評論から', KB + '第三の新人')]
GROUPS = [('啓蒙期の文学', '仮名垣魯文 福沢諭吉'), ('写実主義', '坪内逍遥 尾崎紅葉 幸田露伴'), ('言文一致運動', '二葉亭四迷 山田美妙'), ('浪漫主義', '森鷗外 樋口一葉 泉鏡花 石川啄木 与謝野鉄幹 与謝野晶子'), ('写生（俳句・短歌の革新）', '正岡子規 伊藤左千夫 高浜虚子 斎藤茂吉 島木赤彦'), ('余裕派・高踏派', '夏目漱石 鈴木三重吉'), ('自然主義', '島村抱月 国木田独歩 田山花袋 島崎藤村 徳田秋声 正宗白鳥 若山牧水'), ('新傾向・自由律俳句', '河東碧梧桐 種田山頭火'), ('耽美派', '永井荷風 谷崎潤一郎 佐藤春夫 吉井勇'),
          ('白露時代', '北原白秋 三木露風'), ('白樺派', '志賀直哉 武者小路実篤 有島武郎 里見弴'), ('新現実主義・新思潮派', '菊池寛 久米正雄 芥川龍之介 松岡譲'), ('口語自由詩', '高村光太郎 山村暮鳥 室生犀星 萩原朔太郎'), ('新感覚派', '川端康成 横光利一 岸田國士'), ('大衆文学', '江戸川乱歩 横溝正史 吉川英治 直木三十五'), ('芸術派', '梶井基次郎 小林秀雄'), ('新興芸術派', '井伏鱒二'), ('新心理主義', '伊藤整'), ('四季派', '三好達治 堀辰雄 中原中也 立原道造'), ('プロレタリア文学', '小林多喜二 中野重治 徳永直 葉山嘉樹'), ('人間探求派', '中村草田男'), ('無頼派', '太宰治 坂口安吾 織田作之助 檀一雄 石川淳 田中英光'), ('戦後派', '大岡昇平 三島由紀夫 安部公房'), ('第三の新人', '遠藤周作 吉行淳之介'), ('そのほか', '小泉八雲 徳富蘇峰 徳富蘆花 小川未明 新美南吉 金田一京助 宮沢賢治 堀口大學 石川達三 井上靖 森茉莉 中島敦 大江健三郎 開高健 筒井康隆 草野心平')]
ALSO = {'伊藤左千夫': 'アララギ派', '斎藤茂吉': 'アララギ派', '島木赤彦': 'アララギ派', '徳富蘆花': '人道主義', '小川未明': '新浪漫主義、のちに童話', '新美南吉': '児童文学', '徳富蘇峰': '平民主義、のちに国家主義', '石川達三': '社会派', '草野心平': '歴程派', '堀口大學': '三田派・芸術詩派', '大江健三郎': '戦後派の次の世代', '開高健': '戦後派の次の世代', '筒井康隆': 'SF'}   # 年表にない分類。関係のデータ（E.json）の出典による
def index():
    lo, hi = 1825, 2027; X = lambda t: (t - lo) / (hi - lo) * 100; row = ''; tr = ''
    for k, (t, a, a1, b1, b, who, why, u) in enumerate(TREND):
        w = b - a; g = f'linear-gradient(90deg,#4a556126,#4a5561 {(a1 - a) / w * 100:.0f}%,#4a5561 {(b1 - a) / w * 100:.0f}%,#4a556126)' if (a1, b1) != (a, b) else '#4a5561'
        g = g.replace('#4a556126,#4a5561 0%', '#4a5561').replace('#4a5561 100%,#4a556126', '#4a5561')
        tr += f'<li style="--i:{k}"><button type="button" data-c="{k}"><span class="tn">{e(t)}</span><span class="tf">{"".join(f'''<img src="{thumb(n)}" alt="{n}" title="{n}" width="26" height="26">''' for n in who.split())}</span><span class="bar"><i style="left:{X(a):.2f}%;width:{X(b) - X(a):.2f}%;background:{g}"></i></span></button></li>'
    era = ''.join(f'<span style="left:{X(a):.2f}%;width:{X(b) - X(a):.2f}%">{t}</span>' for t, a, b in (('明治', 1868.07, 1912.58), ('大正', 1912.58, 1926.98), ('昭和', 1926.98, 1989.02), ('平成', 1989.02, 2019.33), ('令和', 2019.33, hi)))
    head = {}
    for g, who in GROUPS:
        T_ = next((t for t in TREND if t[0] == g), None); m = [n for n in NAMES if n in who.split()]
        head[m[0]] = f'<li class="gh"><h3>{e(g)}' + (f'<small>{int(T_[2])}〜{int(T_[3])}年</small>' if T_ else '') + '</h3></li>'
    order = [n for g, who in GROUPS for n in NAMES if n in who.split()]
    for n in order:
        a, b = life(n); row += head.get(n, ''); tg = '・'.join(t[0].split('（')[0] for t in TREND if n in t[5].split()) or ALSO.get(n, ''); nw = len({(w['title'], w.get('venue')) for w in W if w['author'] == n and not w.get('unverified') and w.get('from')}); nh = len({addr(s) or place(s) for s in P[n] if s['kind'] == '居住'}); row += f'<li data-n="{SLUG[n]}" data-k="{a:.3f},{b:.3f},{int(b - a)},{nh},{nw}"><a href="p/{SLUG[n]}.html"><img src="{thumb(n)}" alt="" width="72" height="92" loading="lazy"><span class="nm"><b>{e(n)}</b><small>{KANA[n]}</small><small class="tg">{tg}</small><small class="sv"></small></span><span class="bar"><i style="left:{X(a):.2f}%;width:{X(b) - X(a):.2f}%"><em>{int(a)}</em><em>{"" if n in ALIVE else int(b)}</em></i></span></a></li>'
    ax = ''.join(f'<span style="left:{X(t):.2f}%">{t}</span>' for t in range(1840, 2021, 20))
    band = lambda q, c: f'<p class="{c}">' + ''.join(f'<span style="left:{X(a):.2f}%;width:{X(b) - X(a):.2f}%" title="{w}（{d}）"><b>{w}</b></span>' for w, a, b, d in q) + '</p>'
    wars = band(WARS, 'wars'); marks = band(MARKS, 'marks'); bg = ''.join(f'<i style="left:{X(a):.2f}%;width:{X(b) - X(a):.2f}%"></i>' for _, a, b, _ in WARS)
    def town(title, T, pos, ward, s):
        """固定した地図と、北から順に並べた町の一覧"""
        def card(t):
            P_ = ''.join(f'<a href="p/{SLUG[n]}.html#y{int(v["start"])}"><img src="{thumb(n)}" alt="" width="36" height="46" loading="lazy"><span>{e(n)}<small>{int(v["start"])}年</small></span></a>' for n, v in sorted(T[t].items(), key=lambda x: x[1]['start']))
            return f'<li data-g="{pos[t][0]:.5f},{pos[t][1]:.5f}" data-c="{len(T[t])}"><h3>{e(t)}<small>{e(ward(t))}</small></h3><p>{P_}</p></li>'
        return f'<div data-s="{s}"><h3 class="tt">{title}<small><i class="key">3</i>住んだ文豪の人数</small></h3><div class="town"><div class="tmap"><div class="map" role="img" aria-label="{title}の地図"></div></div><ul>' + ''.join(map(card, sorted(T, key=lambda t: -pos[t][0]))) + '</ul></div></div>'
    T = collections.defaultdict(dict); U = collections.defaultdict(dict); g = collections.defaultdict(list)
    for n, S in P.items():
        for v in S:
            if v['kind'] != '居住' or not area(v): continue
            if v['area'] not in GENERIC: T[v['area']].setdefault(n, v)
            elif v.get('place_name') and geo(v) and inb(geo(v), JP) and v.get('pref') != '東京都': U[v['place_name']].setdefault(n, v); g[v['place_name']].append((geo(v), v.get('pref') or ''))
    A_ = R['areas']; T = {t: m for t, m in T.items() if len(m) >= 2}; U = {t: m for t, m in U.items() if len(m) >= 2}
    maps = town('東京', T, {t: (A_[t]['lat'], A_[t]['lon']) for t in T}, lambda t: '現・' + A_[t]['ward_now'], '') + town('東京以外', U, {t: sorted(q[0] for q in g[t])[len(g[t]) // 2] for t in U}, lambda t: g[t][0][1], 'o')
    return HEAD.format(t='日本近現代文豪年譜', d=f'{NAMES[0]}から{NAMES[-1]}まで{len(NAMES)}人が、いつ、どこに住み、何を書き、誰と会ったかを、地図と写真でたどる年譜', x='<link rel="stylesheet" href="vendor/leaflet.css">', r='') + f'<body class="home" data-views="people trend places wards"><script src="nav.js"></script><header class="top" data-t="trend places wards"><a href="#people">日本近現代文豪年譜</a></header><main><h1 data-t="people">日本近現代<wbr>文豪年譜</h1><p class="lead" data-t="people">{NAMES[0]}から{NAMES[-1]}まで、{len(NAMES)}人の一生を地図と写真でたどる。</p><div class="chart" data-t="people trend"><div class="axis"><span class="sp"></span><div>{ax}<p class="era">{era}</p>{wars}{marks}</div></div><div data-t="trend"><h2 class="s">文学の潮流</h2><p class="wl"><i></i>赤茶の帯は戦争の期間：{"".join(f"<span>{w}（{int(a)}〜{int(b)}年）</span>" for w, a, b, _ in WARS)}</p><div class="trw"><div class="warbg" aria-hidden="true">{bg}</div><ul class="trend">{tr}</ul></div></div><div data-t="people"><p class="find"><input type="search" placeholder="名前で探す（例：なつめ）" aria-label="名前で探す"><span aria-live="polite"></span><label>並べ替え<select><option value="">文学の潮流の順</option><option value="0">生まれた順</option><option value="1">亡くなった順</option><option value="k">五十音順</option><option value="2">長く生きた順</option><option value="3">住まいの多い順</option><option value="4">作品の多い順</option></select></label></p><ol class="ppl">{row}</ol></div></div><div data-t="trend">{learn.trends(TREND, W, SLUG, thumb)}</div><div data-t="places"><h2>同じ場所で過ごした文豪</h2><nav class="seg" aria-label="地域の切り替え"><a href="#places">東京<small>{len(T)}か所</small></a><a href="#places-o">東京以外<small>{len(U)}か所</small></a></nav>{maps}</div><div data-t="wards">{learn.know(wardmap(), DD["orgs"], SLUG, thumb, WARS)}</div></main>{FOOT.replace("../", "")}{tabs()}<script src="vendor/leaflet.js" defer></script><script src="pref.js" defer></script><script src="index.js" defer></script></body></html>'
def wardmap():
    """昔の 35 区（1932〜1947 年）と今の 23 区の対応を、中心部と全体の 2 枚で示す"""
    O, N = WARDS['w35'], WARDS['w23']; C15 = '麹町 神田 日本橋 京橋 芝 麻布 赤坂 四谷 牛込 小石川 本郷 下谷 浅草 本所 深川'.split()
    def fig(ks, t, small):
        pts = [p for k in ks for q in O[k]['g'][:1] for p in q]; a, b, c, d = min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts); f = 700 / ((d - b) * .812); ht = (c - a) * f
        xy = lambda p: f'{(p[1] - b) * .812 * f:.0f} {(c - p[0]) * f:.0f}'; path = lambda R: ''.join('M' + 'L'.join(dict.fromkeys(map(xy, q))) + 'Z' for q in R)
        lb = ''
        for k in ks:
            if small and k[:-1] in C15: continue
            x, y = map(float, xy(O[k]['c']).split()); x += {'中野区': -16, '淀橋区': 2, '荒川区': 8, '荏原区': -8, '品川区': 6}.get(k, 0) if small else 0; now = '・'.join(O[k]['now']); lb += f'<text x="{x:.0f}" y="{y:.0f}">{k}' + (f'<tspan x="{x:.0f}" dy="21" class="n">{now}</tspan>' if now != k else '') + '</text>'
        cen = [p for k in C15 for p in O[k + '区']['g'][0]]
        box = f'<path class="cb" d="{path([[[max(p[0] for p in cen), min(p[1] for p in cen)], [max(p[0] for p in cen), max(p[1] for p in cen)], [min(p[0] for p in cen), max(p[1] for p in cen)], [min(p[0] for p in cen), min(p[1] for p in cen)]]])}"/>' if small else ''
        return f'<figure{" class=sm" if small else ""}><figcaption>{t}</figcaption><svg viewBox="-6 -6 712 {ht + 12:.0f}" role="img" aria-label="{t}の昔の区と今の区"><g class="o">{"".join(f"<path d=\"{path(O[k]["g"])}\"/>" for k in ks)}</g><g class="w">{"".join(f"<path d=\"{path(v["g"])}\"/>" for v in N.values())}</g>{box}{lb}</svg></figure>'
    return '<p class="wk"><span><svg width="34" height="12" aria-hidden="true"><path d="M1 6H33" class="o"/></svg>1932〜1947年の35区</span><span><svg width="34" height="12" aria-hidden="true"><path d="M1 6H33" class="w"/></svg>今の23区</span><span class="n">灰色の文字：名前が変わった区の今の名前</span></p><div class="wards">' + fig([k + '区' for k in C15], '中心部（1878年からの15区）', False) + fig(list(O), '全体（1932年に20区を加えた範囲）', True) + '</div>' if WARDS else ''
def test_photo():
    """photo.py が、caps.txt にない写真の記録を残し、同じ file の記録を置き換え、新しい写真を足すこと（取得済みの画像を使い、通信はしない）"""
    import hashlib, subprocess, tempfile
    from PIL import Image
    x = lambda t: {'title': f'File:{t}.jpg', 'w': 100, 'url': '', 'thumb': '', 'artist': '', 'page': t, 'lic': 'CC0', 'licurl': ''}
    f = lambda t: f"dazai-{hashlib.md5(f'File:{t}.jpg'.encode()).hexdigest()[:6]}.jpg"
    with tempfile.TemporaryDirectory() as d:
        w = lambda p, s: open(f'{d}/{p}', 'w', encoding='utf-8').write(s); os.mkdir(f'{d}/img')
        for t in 'ab': Image.new('RGB', (8, 8)).save(f'{d}/{t}.jpg')
        old = {'太宰治': [{'file': f('a'), 'cap': '旧'}, {'file': 'z.jpg'}], '三好達治': [{'file': 'm.jpg'}]}
        w('photos.json', json.dumps(old)); w('c.json', json.dumps({'太宰治': {'files': [x('a'), x('b')]}})); w('caps.txt', '太宰治|a.jpg|1930|新\n太宰治|b.jpg|1931|追加\n')
        subprocess.run([sys.executable, f'{H}/photo.py', 'c.json', '.'], cwd=d, check=True, stdout=subprocess.DEVNULL)
        new = json.load(open(f'{d}/photos.json', encoding='utf-8')); assert new['三好達治'] == old['三好達治'] and [(p['file'], p.get('cap')) for p in new['太宰治']] == [(f('a'), '新'), ('z.jpg', None), (f('b'), '追加')], new
def test():
    g = lambda k, a, z, p='日': {'kind': k, 'start': a, 'end': z, 'start_precision': p, 'end_precision': p, 'town_lat': 35, 'town_lon': 139}
    assert stay_len({'start': 1927.0, 'end': 1928.5, 'start_precision': '月', 'end_precision': '月'})[0] == '1年6か月'
    assert stay_len({'start': 1927.0, 'end': 1929.0, 'start_precision': '年', 'end_precision': '年'})[0] == '約2年'
    assert stay_len({'start': 1927.0, 'end': 1927.0, 'start_precision': '月', 'end_precision': '記載なし'}) is None
    assert legs([g('居住', 0, 9), g('旅行・滞在', 1, 2), g('旅行・滞在', 2, 3), g('旅行・滞在', 5, 5.1), g('居住', 9, 20), g('旅行・滞在', 19, 20)]) == {0: (None, None), 1: (0, None), 2: (1, 0), 3: (0, 0), 4: (0, None), 5: (4, None)}
    w = lambda a, b, **k: {**g('旅行・滞在', a, b), 'country': '外国', **k}; assert legs([{**g('居住', 1900, 1910), 'country': '日本'}, w(1902, 1902.01, ride={'in': '船'}), w(1902.05, 1902.06, ride={'in': '船'}), w(1902.5, 1902.6)]) == {0: (None, None), 1: (0, None), 2: (1, 0), 3: (0, 0)}   # 寄港地は前の寄港地から
    W_ = lambda t, v, k, to=None: work({'title': t, 'venue': v, 'venue_kind': k, 'from': '1917', 'to': to})[0]
    assert work({'title': '三八九', 'venue': '三八九', 'venue_kind': '雑誌', 'note': '個人誌'})[0] == '雑誌『三八九』を創刊' and W_('赤い鳥', '赤い鳥', '雑誌') == '『赤い鳥』に『赤い鳥』を発表'
    assert W_('病める薔薇', '黒潮', '雑誌') == '『黒潮』に『病める薔薇』を発表' and W_('三四郎', '東京朝日新聞・大阪朝日新聞', '新聞', '1918') == '『東京朝日新聞』『大阪朝日新聞』に『三四郎』を連載' and W_('学生時代', '新潮社', '単行本') == '『学生時代』を刊行'
    assert wareki(1868) == '明治元年' and wareki(1905) == '明治38年' and wareki(1867) == '慶応3年' and wareki(1926) == '昭和元年' and wareki(1926.24) == '大正15年' and wareki(1912.1) == '明治45年' and wareki(1868.02) == '慶応4年'
    assert ym('1905-01-15') == (1905, '1月15日') and set(NAMES) == set(SLUG)
    assert stay_dt({'start': 1896.283, 'start_precision': '日', 'start_note': '1896年4月13日 熊本着'}, 'start') == (1896, 4, 13, '4月13日') and extra('1896年4月13日 熊本着') == '熊本着'
    assert stay_dt({'start': 1867.105, 'start_precision': '日', 'start_note': '1867年2月9日（慶応3年1月5日）'}, 'start')[:3] == (1867, 2, 9)
    assert dict(parts('初出欄：青猫「詩歌　第七卷第四號」1917（大正6）年4月号月夜「詩歌　第七卷第四號」1917（大正6）年4月号')) == {(1917, 4, None, '詩歌 第七卷第四號'): ['青猫', '月夜']}
    assert all(m in SLUG for t in TREND for m in t[5].split()) and all(t[1] <= t[2] < t[3] <= t[4] for t in TREND)
    for n in NAMES:
        ev = events(n); a, b = life(n); assert ev; bad = [x[:3] for x in ev if x[0][0] < int(a)]; assert not bad, (n, bad)
        h = kuten(person(n)); assert len(re.findall(r'<li class="it', h)) == len(re.findall(r'<li class="it[^>]*?><time>', h)) and '>この年<' not in h and '>この頃<' not in h and 'の在学が終わる</h3>' not in h, n   # 全項目が日付の欄で始まる（年しか分からない項目は空欄）
    assert shop({'shop': '船橋屋', 'kind': '菓子', 'ate': ['葛餅'], 'year_to': None}) == '菓子店「船橋屋」で葛餅を食べる' and shop({'shop': 'ルパン', 'kind': '酒場', 'ate': ['ビール'], 'year_to': None}) == '酒場「ルパン」でビールを飲む' and not re.search(r'<p class="to"><b>[^<]*まで</b>', h)
    for o in DD['orgs']:   # 入学には必ず終わりがある
        for m in o['members']:
            f = FACTS.get(f"D|{o['org']}|{m['name']}|{m.get('from')}", {}); assert not (m['name'] in SLUG and re.search('学生|生徒', m.get('role') or '') and f.get('end') is False) or f.get('events'), (m['name'], o['org'])
    for n in NAMES:
        t = [x[2] for x in events(n) if x[1] == '学']; a = sum(bool(re.search('(に入学|へ転入学|に編入学|に再入学)$', x)) for x in t); z = sum(bool(re.search('(を(卒業|中退|修了|除籍|離れる)|から転校する)$', x)) for x in t); assert a == 0 or z > 0, (n, a, z)
    t = [x[2] for n in ('北原白秋', '若山牧水', '夏目漱石') for x in events(n)]; g = lambda a, b: t.index(a) < t.index(b); assert g('柳河高等小学校を修了', '中学伝習館に入学') and g('羽坂尋常小学校に入学', '坪谷尋常小学校に入学') and g('錦華学校に入学', '錦華学校を卒業')   # 進学の並び
    k = next(x for x in events('坂口安吾') if x[2] == '大井へ転居'); assert '池袋を離れ、東京府荏原郡大井町字元芝849（現・品川区東大井）へ転居。献吉の日英醸造への通勤の便を図り一家で転居</p>' in k[3], k[3]
    k = same_town('夏目漱石', next(s for s in P['夏目漱石'] if '愚陀仏庵' in s['detail'])); assert [m for m, _ in k['同じ時期']] == ['正岡子規'], k.keys()
    assert years([{'start': 1890.5, 'end': 1891.2}, {'start': 1892, 'end': None}, {'start': 1900, 'end': 1901}]) == '1890〜1892年、1900〜1901年'
    for t in TREND: assert set(learn.L[t[0]][3]) <= set(t[5].split()) and all(t[1] - 1 <= int(learn.year(W, n, w)) <= t[4] + 1 for n, w in learn.L[t[0]][3].items()), t[0]   # 解説の作品は、その潮流の人の、その時期の作品
    assert [learn.year(W, *x) for x in (('萩原朔太郎', '月に吠える'), ('三好達治', '艸千里'), ('梶井基次郎', '檸檬'))] == ['1917', '1939', '1925']   # 詩集は収録作の初出でなく刊行の年
    assert learn.yen(1905) == '約1,600円' and learn.yen(1965) == '約2.5円' and set(learn.L) == {t[0] for t in TREND}
    q = ' '.join(w for _, w in GROUPS).split(); assert sorted(q) == sorted(NAMES), set(NAMES) ^ set(q)
    h = era('太宰治', 1945, True); assert '玉音放送' in h.split('<details>')[0]
    test_photo()
    print('合格', {n: len(events(n)) for n in NAMES})
if __name__ == '__main__':
    if sys.argv[1:] == ['test']: test()
    else:
        for n in NAMES: open(f'{H}/p/{SLUG[n]}.html', 'w', encoding='utf-8').write(kuten(person(n)))
        open(f'{H}/index.html', 'w', encoding='utf-8').write(kuten(index())); print(len(NAMES) + 1, 'ページ')
        r = open(f'{H}/README.md', encoding='utf-8').read()   # README の人数を今の値にする
        for k, v in (('n', len(NAMES)), ('p', len(NAMES) + 1)): r = re.sub(f'<!--{k}-->.*?<!--/{k}-->', f'<!--{k}-->{v}<!--/{k}-->', r)
        open(f'{H}/README.md', 'w', encoding='utf-8').write(r)
