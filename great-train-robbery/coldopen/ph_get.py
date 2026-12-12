"""Download Poly Haven CC0 assets (textures/models as .blend with their textures, HDRIs as .exr) into $PH (default /home/user/assets_ph).
usage: python3 ph_get.py textures:2k gravel_floor_02 ...   |  models:2k shrub_01 ...  |  hdris:2k rogland_moonlit_night ..."""
import sys, os, json, urllib.request
PH = os.environ.get('PH', '/home/user/assets_ph')
kind, res = sys.argv[1].split(':')
def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0: return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    req = urllib.request.Request(url, headers={'User-Agent': 'video-pipeline-asset-fetch'})
    with urllib.request.urlopen(req, timeout=120) as r, open(path + '.part', 'wb') as f: f.write(r.read())
    os.replace(path + '.part', path)
for aid in sys.argv[2:]:
    req = urllib.request.Request(f'https://api.polyhaven.com/files/{aid}', headers={'User-Agent': 'video-pipeline-asset-fetch'})
    files = json.load(urllib.request.urlopen(req, timeout=60))
    base = os.path.join(PH, kind, aid)
    if kind == 'hdris':
        f = files['hdri'][res]['exr']; get(f['url'], os.path.join(base, f'{aid}_{res}.exr'))
    else:
        b = files['blend'][res]['blend']
        get(b['url'], os.path.join(base, os.path.basename(b['url'])))
        for rel, inc in b.get('include', {}).items(): get(inc['url'], os.path.join(base, rel))
    print('ok', kind, aid)
