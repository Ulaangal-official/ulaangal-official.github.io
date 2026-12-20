"""Builds the two public versions of the site from website/.
   python3 tools/build.py teaser   -> site-public/ with silhouettes only (safe before 12.20)
   python3 tools/build.py launch   -> site-public/ with the real pieces (push on 12.20 before 19:00)
"""
import json, re, shutil, sys, os
mode = sys.argv[1]
src = os.path.join(os.path.dirname(__file__), '..', 'website')
out = os.path.join(os.path.dirname(__file__), '..', 'site-public')
keep_git = os.path.isdir(os.path.join(out, '.git'))
if os.path.isdir(out):
    for n in os.listdir(out):
        if n == '.git': continue
        p = os.path.join(out, n); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
os.makedirs(out, exist_ok=True)
used = open(os.path.join(src, 'index.html')).read()
prods = json.load(open(os.path.join(src, 'products.json')))
shown = ['assets/img/' + i.split('/')[-1] for p in prods if p.get('reveal') for i in [p['img']] + p.get('imgs', [])]   # pieces revealed before launch
skip = lambda d, names: [n for n in names if (n.startswith('case-') and ('assets/img/' + n not in used or (mode == 'teaser' and 'assets/img/' + n not in shown))) or n == 'NotoSansMongolian.woff2']
shutil.copytree(os.path.join(src, 'assets'), os.path.join(out, 'assets'), ignore=skip)
h = open(os.path.join(src, 'index.html')).read()
h = h.replace('const PREVIEW = true;', 'const PREVIEW = false;')
assert 'const PREVIEW = false;' in h
if mode == 'teaser':
    def scrub(p): return {"no": p["no"], "name": "Нууц", "img": "assets/img/shade/01.webp", "fit": p.get("fit"), "tier": "Оч", "status": "open"}
    prods = [p if p.get('reveal') else scrub(p) for p in prods]
    start = h.index('const PRODUCTS = ['); end = h.index('];', start) + 2
    h = h[:start] + 'const PRODUCTS = ' + json.dumps(prods, ensure_ascii=False) + ';' + h[end:]
    for p in json.load(open(os.path.join(src, 'products.json'))):
        if p.get('reveal'): continue
        assert p["name"] not in h.split('const PRODUCTS = ')[1].split(';')[0], p["name"]
open(os.path.join(out, 'index.html'), 'w').write(h)
open(os.path.join(out, 'products.json'), 'w').write("[\n" + ",\n".join("  " + json.dumps(p, ensure_ascii=False) for p in prods) + "\n]\n")
open(os.path.join(out, '.nojekyll'), 'w').write('')

# Private list page: every piece, open now, only for people who get this link (always built, so launch keeps it).
slug = open(os.path.join(os.path.dirname(__file__), 'list-slug.txt')).read().strip()
lo = os.path.join(out, slug)
shutil.copytree(os.path.join(src, 'assets'), os.path.join(lo, 'assets'), ignore=lambda d, names: [n for n in names if (n.startswith('case-') and 'assets/img/' + n not in used) or n == 'NotoSansMongolian.woff2'])
l = used.replace('const PREVIEW = true;', 'const PREVIEW = false;')
a = l.index('const OPEN_AT = '); b = l.index(';', a) + 1
l = l[:a] + 'const OPEN_AT = 0;' + l[b:]
l = l.replace('<head>', '<head>\n<meta name="robots" content="noindex,nofollow">', 1)
assert 'const OPEN_AT = 0;' in l and 'noindex' in l
open(os.path.join(lo, 'index.html'), 'w').write(l)
shutil.copy(os.path.join(src, 'products.json'), os.path.join(lo, 'products.json'))
print('list page ->', slug)
print(mode, 'build ->', os.path.abspath(out), len(prods), 'pieces')
