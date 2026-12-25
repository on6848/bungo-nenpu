"""人物ごとの交流のネットワーク図。中心が本人、周りが相手。記録の多い相手ほど内側の輪に置き、線を太くする"""
import math, itertools
from html import escape as e

def ring(a, b, cw, ch, k=720):
    """楕円の周を、名札（cw × ch）が重ならない距離で測った長さと、その位置"""
    P = [(a * math.cos(2 * math.pi * i / k - math.pi / 2), b * math.sin(2 * math.pi * i / k - math.pi / 2)) for i in range(k + 1)]; s = [0]
    for p, q in zip(P, P[1:]): s.append(s[-1] + max(abs(p[0] - q[0]) / cw, abs(p[1] - q[1]) / ch))
    return P, s

def order(ms, tie):
    """記録のある相手どうしが隣り合うように、円周の順を入れ替える"""
    o = list(ms); N = len(o); adj = {m: [(q, tie[frozenset((m, q))]) for q in ms if q != m and frozenset((m, q)) in tie] for m in ms}; pos = {m: i for i, m in enumerate(o)}
    cost = lambda m: sum(w * min(d := abs(pos[m] - pos[q]), N - d) for q, w in adj[m])
    for _ in range(30):
        moved = False
        for i, j in itertools.combinations(range(N), 2):
            x, y = o[i], o[j]; c = cost(x) + cost(y); pos[x], pos[y] = j, i
            if cost(x) + cost(y) < c: o[i], o[j] = y, x; moved = True
            else: pos[x], pos[y] = i, j
        if not moved: break
    return o

def place(ms, met, W, cw, ch, core):
    """全員が入る最も低い図の高さと、各人の位置"""
    for H in range(220, 1400, 20):
        R = []; a, b = W / 2 - cw / 2, H / 2 - ch / 2
        while a > core and b > core:
            R.append(ring(min(a, b * 2.3), b, cw, ch)); a -= cw * 1.15; b -= ch * 1.15
        cap = [int(s[-1] / 1.12) for _, s in R]
        if sum(cap) >= len(ms): break
    n = []; left = len(ms)   # 外側の輪から、入る人数に比例して割り当てる
    for i, c in enumerate(cap): x = min(left, math.ceil(len(ms) * c / sum(cap))); n.append(x); left -= x
    rank = sorted(ms, key=lambda m: (met[m], -ms.index(m))); at = {}; k = 0
    for i, c in enumerate(n):
        g = set(rank[k:k + c]); k += c; q = [m for m in ms if m in g]; P, s = R[i]; j = 0
        for t, m in enumerate(q):
            j = 0; v = ((t + .5 * (i % 2)) / len(q) + (.25 if len(ms) < 4 else 0)) % 1 * s[-1]
            while s[j] < min(v, s[-1]): j += 1
            at[m] = (W / 2 + P[j][0], H / 2 + P[j][1])
    return H, at

def svg(n, met, tie, SLUG, thumb, W, cls):
    r, cw, ch, core = (24, 84, 88, 78) if W > 500 else (18, 66, 68, 62)
    ms = order(sorted(met, key=lambda m: (-met[m], m)), tie); H, at = place(ms, met, W, cw, ch, core); up = -9; cx, cy = W / 2, H / 2; o = ''; h = H / 2 if len(ms) > 2 else ch * .72   # 相手が2人以下のときは左右に並ぶので、上下の余白を切る
    for p, q in itertools.combinations(ms, 2):
        if frozenset((p, q)) in tie: o += f'<line class="o" data-a="{SLUG[p]} {SLUG[q]}" x1="{at[p][0]:.0f}" y1="{at[p][1] + up:.0f}" x2="{at[q][0]:.0f}" y2="{at[q][1] + up:.0f}"/>'
    for m in ms: o += f'<line class="s" data-a="{SLUG[m]}" x1="{cx}" y1="{cy + up}" x2="{at[m][0]:.0f}" y2="{at[m][1] + up:.0f}" stroke-width="{width(met[m]):.1f}"/>'
    def node(m, x, y, r, t):
        c = f'{cls}{SLUG[m]}'; g = f'<clipPath id="{c}"><circle cx="{x:.0f}" cy="{y:.0f}" r="{r}"/></clipPath><circle cx="{x:.0f}" cy="{y:.0f}" r="{r + 1}" fill="#fff"/><image href="../{thumb(m)}" x="{x - r:.0f}" y="{y - r:.0f}" width="{2 * r}" height="{r * 2.56:.0f}" preserveAspectRatio="xMidYMin slice" clip-path="url(#{c})"/><circle class="c" cx="{x:.0f}" cy="{y:.0f}" r="{r}"/><text x="{x:.0f}" y="{y + r + 14:.0f}">{e(m)}</text>'
        return g + (f'<text class="k" x="{x:.0f}" y="{y + r + 27:.0f}">{t}</text>' if t else '')
    for m in ms: o += f'<a href="{SLUG[m]}.html" data-n="{SLUG[m]}" aria-label="{e(m)}、交流の記録 {met[m]} 件">{node(m, at[m][0], at[m][1] + up, r, f"{met[m]}件")}</a>'
    return f'<svg class="{cls}" viewBox="0 {cy - h:.0f} {W} {2 * h:.0f}" role="group" aria-label="{e(n)}と交流の記録がある文豪のネットワーク図">{o}{node(n, cx, cy + up, r * 1.35, "")}</svg>'

width = lambda c: 1 + 1.6 * math.sqrt(c - 1)
def net(n, met, ties, SLUG, thumb):
    """広い画面用と狭い画面用の 2 枚。ties は 2 人の組 → 記録の件数"""
    if not met: return ''
    tie = {frozenset(k): v for k, v in ties.items() if set(k) <= set(met)}; hi = max(met.values()); L = sorted({1, hi})
    key = ''.join(f'<span><svg width="30" height="12" aria-hidden="true"><path class="s" d="M0 6H30" stroke-width="{width(c):.1f}"/></svg>{c}件</span>' for c in L) + ('<span><svg width="30" height="12" aria-hidden="true"><path class="o" d="M0 6H30"/></svg>相手どうしの交流</span>' if tie else '')
    return f'<section class="net"><h2>交流の記録がある文豪</h2><p class="wk">{key}</p>{svg(n, met, tie, SLUG, thumb, 1000, "nw")}{svg(n, met, tie, SLUG, thumb, 356, "nn")}</section>'

if __name__ == '__main__':   # 名札が重ならないこと・図の中に収まること
    for W, cw, ch, core in ((1000, 84, 88, 78), (356, 66, 68, 62)):
        for N in range(1, 50):
            ms = [str(i) for i in range(N)]; H, at = place(ms, {m: int(m) + 1 for m in ms}, W, cw, ch, core); assert len(at) == N
            for (x, y), (u, v) in itertools.combinations(at.values(), 2): assert abs(x - u) >= cw * .8 or abs(y - v) >= ch * .8, (W, N, x, y, u, v)
            assert all(cw / 2 - 1 <= x <= W - cw / 2 + 1 and ch / 2 - 1 <= y <= H - ch / 2 + 1 for x, y in at.values()), (W, N)
            assert all(abs(x - W / 2) >= cw * .7 or abs(y - H / 2) >= ch * .7 for x, y in at.values()), (W, N)
    print('合格')
