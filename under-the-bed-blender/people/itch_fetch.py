"""Fetch the free Standard pack of Quaternius's Universal Base Characters (CC0) from itch.io,
the same steps as pressing "No thanks, just take me to the downloads" on the page.
Usage: itch_fetch.py <game page url> <name filter> <out dir>"""
import sys, re, json, os, urllib.request, urllib.parse, http.cookiejar
page, want, out = sys.argv[1], sys.argv[2].lower(), sys.argv[3]
os.makedirs(out, exist_ok=True)
cj = http.cookiejar.CookieJar(); op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders = [("User-Agent", "Mozilla/5.0 (X11; Linux x86_64) asset-fetch")]
def get(u, data=None):
    if data is not None: data = urllib.parse.urlencode(data).encode()
    return op.open(u, data).read().decode("utf8", "replace")
html = get(page)
csrf = re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)
r = json.loads(get(page.rstrip("/") + "/download_url", {"csrf_token": csrf}))
print("download_url ->", {k: v for k, v in r.items() if k != "url"}, flush=True)
dl = r["url"]; key = dl.rstrip("/").split("/")[-1]
dhtml = get(dl)
csrf = re.search(r'name="csrf_token" value="([^"]+)"', dhtml).group(1)
ups = re.findall(r'data-upload_id="(\d+)".*?class="name"[^>]*title="([^"]+)"', dhtml, re.S)
if not ups: ups = [(i, n) for n, i in re.findall(r'title="([^"]+\.zip)".*?data-upload_id="(\d+)"', dhtml, re.S)]
print("uploads:", ups, flush=True)
for uid, name in ups:
    if want not in name.lower(): continue
    fr = json.loads(get(f"{page.rstrip('/')}/file/{uid}?source=game_download&key={key}", {"csrf_token": csrf}))
    path = os.path.join(out, name); print("fetching", name, flush=True)
    with op.open(fr["url"]) as s, open(path, "wb") as f:
        while (b := s.read(1 << 20)): f.write(b)
    print("OK", name, os.path.getsize(path)); sys.exit(0)
print("FAIL no upload matching", want); sys.exit(1)
