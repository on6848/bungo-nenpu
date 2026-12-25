"""青空文庫の公開作品一覧と、著者・題・初出の年で照合して aozora.json（「著者|題」→ 本文の URL）を作る。実行: python3 aozora.py <公開作品一覧の CSV>
一覧: https://www.aozora.gr.jp/index_pages/list_person_all_extended_utf8.zip"""
import csv, sys, re, json, collections, unicodedata, build as b
ALIAS = {'森鷗外': '森鴎外'}
norm = lambda t: re.sub(r'[\s「」『』・、。―—－\-（）()]', '', unicodedata.normalize('NFKC', re.sub('（.*?）', '', t)))
I = collections.defaultdict(list)
for r in csv.DictReader(open(sys.argv[1], encoding='utf-8-sig')):
    if r['役割フラグ'] == '著者' and not r['副題']: I[r['姓'] + r['名'], norm(r['作品名'])].append(r)
o, ng = {}, []
for w in b.W:
    if w.get('unverified') or not w.get('from'): continue
    k = f"{w['author']}|{w['title']}"; q = I.get((ALIAS.get(w['author'], w['author']), norm(w['title'])), [])
    if not q or k in o: continue
    if max(collections.Counter(r['文字遣い種別'] for r in q).values()) > 1: ng.append((k, '同じ題の作品が複数')); continue
    ys = {int(y) for r in q for y in re.findall(r'(1[89]\d\d|20\d\d)', r['初出'])}; y = int(str(w['from'])[:4]); z = int(str(w.get('to') or w['from'])[:4])
    if ys and w.get('venue_kind') != '単行本' and not any(y - 1 <= v <= z + 1 for v in ys): ng.append((k, f'初出の年が違う {y} {sorted(ys)}')); continue
    q.sort(key=lambda r: ('新字新仮名', '新字旧仮名').index(r['文字遣い種別']) if r['文字遣い種別'] in ('新字新仮名', '新字旧仮名') else 2)
    u = q[0]['XHTML/HTMLファイルURL']; o[k] = u if u.startswith('https://www.aozora.gr.jp/') else q[0]['図書カードURL']
json.dump(o, open(f'{b.H}/aozora.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(o), '件。外した', len(ng)); print(*ng[:25], sep='\n')
