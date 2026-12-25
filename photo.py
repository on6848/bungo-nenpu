"""年譜の写真を取得して photos.json と img/ を作る。
入力：caps.txt（人物名|Commons の題の一部|年|説明）、候補の一覧（引数 1。題・作者・利用条件・URL の JSON）、取得した原寸に近い画像の置き場（引数 2）"""
import json, sys, re, os, time, html, hashlib, urllib.request
from PIL import Image, ImageOps
from build import SLUG
C = json.load(open(sys.argv[1])); BIG = sys.argv[2]; UA = {'User-Agent': 'image-license-check/1.0 (static site build)'}; out = {}; miss = 0
txt = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<div.*|<[^>]*>?', '', s or '', flags=re.S))).strip()
for l in open('caps.txt', encoding='utf-8'):
    n, q, y, cap = l.rstrip('\n').split('|'); x = next(x for x in C[n]['files'] if q in x['title'])
    f = f"{BIG}/{re.sub(r'[^\w.]', '_', x['title'][5:])}"; s = next((s for s in (960, 500, 330) if s < x['w']), 0); u = x['thumb'].split('?')[0].replace('/330px-', f'/{s}px-') if s else x['url'].split('?')[0]   # 原寸の取得は制限が厳しいので縮小版を使う
    for t in range(2):
        try: im = Image.open(f); im.load(); break
        except Exception:
            try: open(f, 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()); time.sleep(6)
            except Exception as e: print('待', getattr(e, 'code', e), q, flush=True); time.sleep(min(60, int(getattr(e, 'headers', {}).get('retry-after') or 15)))
    else: print('取得できず', n, q, flush=True); miss += 1; continue
    im = ImageOps.exif_transpose(im).convert('RGB'); im.thumbnail((840, 840), Image.LANCZOS); name = f"{SLUG[n]}-{hashlib.md5(x['title'].encode()).hexdigest()[:6]}.jpg"
    im.save(f'img/{name}', quality=80, optimize=True); a = txt(x['artist']); a = '' if 'nknown' in a else a
    out.setdefault(n, []).append(dict(file=name, cap=cap, year=int(y), w=im.width, h=im.height, page=x['page'], by=a[:60], lic='パブリックドメイン' if x['lic'] == 'Public domain' else x['lic'], licurl=x['licurl']))
json.dump(out, open('photos.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('写真', sum(map(len, out.values())), '取得できず', miss)
