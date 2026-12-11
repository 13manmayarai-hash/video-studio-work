import re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
def get(u):
    try: return urllib.request.urlopen(u, timeout=30).read().decode('utf-8', 'ignore')
    except Exception: return ''
want = [w.lower() for w in sys.argv[1].split('|')]
pages = []
for idx in sys.argv[2:]:
    base = idx.rsplit('/', 1)[0]; html = get(idx)
    subs = re.findall(r'href="([0-9a-z_\-]+/index\.html)"', html)
    for s in subs:
        b2 = f"{base}/{s}".rsplit('/', 1)[0]; h2 = get(f"{base}/{s}")
        pages += [f"{b2}/{p}" for p in set(re.findall(r'href="([0-9a-z_\-]+\.html)"', h2)) if p != 'index.html']
    pages += [f"{base}/{p}" for p in set(re.findall(r'href="([0-9a-z_\-]+\.html)"', html)) if p != 'index.html']
def chk(u):
    h = get(u); t = re.search(r'<title>(.*?)</title>', h, re.S); t = t.group(1).strip() if t else ''
    if any(w in t.lower() for w in want): return f"{t[:80]} | {' '.join(sorted(set(re.findall(r'/art/[^\"]+?\.jpg', h))))}"
with ThreadPoolExecutor(12) as ex:
    for r in ex.map(chk, pages):
        if r: print(r)
print('scanned', len(pages), file=sys.stderr)
