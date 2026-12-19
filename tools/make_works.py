# 작품마다 검색엔진이 읽을 수 있는 정적 페이지를 만든다.
# 사용: python3 make_works.py <사이트 폴더>   (index.html 안의 let D = {...} 를 읽음)
import sys, os, re, json, html, shutil, datetime

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
SITE = 'https://parranii.com/'
s = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
D = json.loads(re.search(r'let D = (\{.*?\}); const BAKED', s, re.S).group(1))
# 두 번째 인자: 관리에서 '반영하기'로 저장한 최신 스냅숏(JSON) — 있으면 이걸로 작품 페이지를 만듦
if len(sys.argv) > 2:
    _sn = json.load(open(sys.argv[2], encoding='utf-8'))
    D = _sn.get('data', _sn)
E = html.escape
today = datetime.date.today().isoformat()

works = [w for w in D['works'] if not w['data'].get('hidden') and (w['data'].get('title') or '').strip()]
works.sort(key=lambda w: float(w['data'].get('order') or 1e9))
exh = {}
for x in D.get('exhibitions', []):
    for wid in x['data'].get('workIds', []):
        exh.setdefault(wid, []).append(x['data'])

def img(d):
    for k in ('webId', 'image'):
        b = d.get(k)
        if b and os.path.exists(os.path.join(ROOT, 'b', b)):
            return 'b/' + b
    return ''

def clean(t):
    return re.sub(r'\s+', ' ', (t or '')).strip()

CSS = """*{box-sizing:border-box}body{margin:0;background:#f6f2ea;color:#2a2622;font-family:'Gowun Batang',serif;line-height:1.75}
a{color:inherit}header{display:flex;justify-content:space-between;align-items:center;padding:18px 24px;border-bottom:1px solid #e3dccf}
header a{text-decoration:none;font-family:'Italiana',serif;font-size:20px;letter-spacing:.06em}
header nav a{font-family:'Jost',sans-serif;font-size:13px;margin-left:16px;letter-spacing:.08em}
main{max-width:980px;margin:0 auto;padding:32px 24px 64px}
.work{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:40px;align-items:start}
.work img{width:100%;height:auto;display:block;background:#ece6da}
.no{font-family:'Jost',sans-serif;font-size:12px;letter-spacing:.14em;color:#8a8075}
h1{font-size:26px;margin:.2em 0 .6em;font-weight:700}
dl{display:grid;grid-template-columns:auto 1fr;gap:4px 16px;font-size:15px;margin:0 0 20px}dt{color:#8a8075}dd{margin:0}
.desc{white-space:pre-line;font-size:15px}
.pn{display:flex;justify-content:space-between;gap:12px;margin-top:48px;padding-top:20px;border-top:1px solid #e3dccf;font-size:14px}
.pn a{text-decoration:none}.cta{display:inline-block;margin-top:24px;padding:10px 18px;border:1px solid #2a2622;text-decoration:none;font-size:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:22px}
.grid a{text-decoration:none;font-size:13px}.grid img{width:100%;aspect-ratio:1;object-fit:cover;display:block;background:#ece6da;margin-bottom:6px}
.grid span{display:block;color:#8a8075;font-size:12px}
footer{text-align:center;font-size:12px;color:#8a8075;padding:30px}
@media(max-width:720px){.work{grid-template-columns:1fr;gap:24px}}"""

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&family=Italiana&family=Jost:wght@300;400&display=swap">'

def page(title, desc, url, ogimg, body, ld, up):
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="파르라니 갤러리 Gallery Parranii">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{ogimg}"><meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}img/logo/parranii-logo.png">
{FONTS}<style>{CSS}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head><body>
<header><a href="{up}">gallery parranii</a><nav><a href="{up}works/">all works</a><a href="{up}#about">about</a><a href="{up}#contact">contact</a></nav></header>
<main>{body}</main>
<footer>© 김성순 · 파르라니 갤러리 Gallery Parranii · <a href="{SITE}">parranii.com</a></footer>
</body></html>
"""

ART = {"@type": "Person", "name": "김성순", "alternateName": "Kim Sungsoon", "url": SITE}
out = os.path.join(ROOT, 'works')
if os.path.isdir(out):
    shutil.rmtree(out)
os.makedirs(out)

for i, w in enumerate(works):
    d, wid = w['data'], w['id']
    t = clean(d.get('title'))
    med, size, year = clean(d.get('medium')), clean(d.get('size')), clean(d.get('year'))
    desc_full = (d.get('desc') or '').strip()
    xs = exh.get(wid, [])
    im = img(d)
    url = f'{SITE}works/{wid}.html'
    meta_bits = ', '.join(b for b in (med, size, year) if b)
    sdesc = clean(desc_full)[:110]
    mdesc = f"김성순 작가의 작품 〈{t}〉" + (f" ({meta_bits})" if meta_bits else '') + '. ' + (sdesc or '파르라니 갤러리(Gallery Parranii)에서 감상하세요.')
    rows = ''.join(f'<dt>{k}</dt><dd>{E(v)}</dd>' for k, v in (('재료', med), ('크기', size), ('제작', year)) if v)
    for x in xs:
        rows += f'<dt>전시</dt><dd>{E(clean(x.get("title")))}{(" · " + E(clean(x.get("venue")))) if x.get("venue") else ""}{(" · " + E(clean(x.get("period")))) if x.get("period") else ""}</dd>'
    prev_w = works[i - 1] if i > 0 else None
    next_w = works[i + 1] if i + 1 < len(works) else None
    pn = '<nav class="pn">' + (f'<a href="{prev_w["id"]}.html">← {E(clean(prev_w["data"]["title"]))}</a>' if prev_w else '<span></span>') + \
         (f'<a href="{next_w["id"]}.html">{E(clean(next_w["data"]["title"]))} →</a>' if next_w else '<span></span>') + '</nav>'
    body = (f'<article class="work"><div>' + (f'<img src="../{im}" alt="{E(t)} — 김성순, {E(med)}" loading="eager">' if im else '') + '</div>'
            f'<div><div class="no">NO. {i + 1:03d}</div><h1>{E(t)}</h1><dl><dt>작가</dt><dd>김성순</dd>{rows}</dl>'
            + (f'<p class="desc">{E(desc_full)}</p>' if desc_full else '') +
            f'<a class="cta" href="../#room">갤러리에서 전체 작품 보기</a></div></article>{pn}')
    ld = {"@context": "https://schema.org", "@type": "VisualArtwork", "name": t, "creator": ART, "url": url,
          "isPartOf": {"@type": "WebSite", "name": "파르라니 갤러리", "url": SITE}}
    if im: ld["image"] = SITE + im
    if med: ld["artMedium"] = med
    if year: ld["dateCreated"] = year
    if size: ld["size"] = size
    if desc_full: ld["description"] = clean(desc_full)
    open(os.path.join(out, wid + '.html'), 'w', encoding='utf-8').write(
        page(f'{t} — 김성순 | 파르라니 갤러리', mdesc, url, (SITE + im) if im else SITE + 'og.jpg', body, ld, '../'))

cards = ''.join(
    f'<a href="{w["id"]}.html">' + (f'<img src="../{img(w["data"])}" alt="{E(clean(w["data"]["title"]))}" loading="lazy">' if img(w['data']) else '') +
    f'{E(clean(w["data"]["title"]))}<span>{E(clean(w["data"].get("medium")))}{(" · " + E(clean(w["data"].get("year")))) if w["data"].get("year") else ""}</span></a>'
    for w in works)
idx_body = (f'<h1>전체 작품 ({len(works)}점)</h1><p>김성순 작가의 한지·한국화물감, 자개, 오일파스텔, 아크릴릭·과슈, 도자기 작품을 한곳에 모았어요. '
            f'<a href="../">파르라니 갤러리 홈으로</a></p><div class="grid">{cards}</div>')
idx_ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "파르라니 갤러리 전체 작품", "url": SITE + 'works/',
          "author": ART, "hasPart": [{"@type": "VisualArtwork", "name": clean(w['data']['title']), "url": f'{SITE}works/{w["id"]}.html'} for w in works]}
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(
    page('전체 작품 — 김성순 | 파르라니 갤러리 (Gallery Parranii)',
         f'김성순 작가의 작품 {len(works)}점. 한지·한국화물감, 자개, 오일파스텔, 아크릴릭·과슈, 도자기 작품을 파르라니 갤러리에서 만나보세요.',
         SITE + 'works/', SITE + 'og.jpg', idx_body, idx_ld, '../'))

# 사이트맵
urls = [(SITE, '1.0', 'weekly'), (SITE + 'works/', '0.9', 'weekly')] + [(f'{SITE}works/{w["id"]}.html', '0.7', 'monthly') for w in works]
open(os.path.join(ROOT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'  <url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>{f}</changefreq><priority>{p}</priority></url>\n' for u, p, f in urls) + '</urlset>\n')

# 첫 페이지 숨은 소개 글의 '작품 목록'을 작품 페이지 링크로 교체
links = '<p><a href="works/">전체 작품 보기</a></p><ul>' + ''.join(f'<li><a href="works/{w["id"]}.html">{E(clean(w["data"]["title"]))}</a></li>' for w in works) + '</ul>'
s2, n = re.subn(r'(<h2>작품 목록</h2>).*?(?=<h2>문의)', lambda m: m.group(1) + links, s, count=1, flags=re.S)
assert n == 1
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(s2)
print('works pages:', len(works))
