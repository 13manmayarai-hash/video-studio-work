"""BlendKit CC0 helper (free assets only, no key needed).
  python3 bk_get.py search "query words" [model|material] [n]   -> lists CC0 hits (name, id, thumbnail)
  python3 bk_get.py get <asset_base_id_or_name_query> [model|material] -> downloads the .blend to /home/user/assets_bk/<slug>/
Only license cc_zero and isFree assets are accepted."""
import sys, json, os, re, urllib.request, urllib.parse
API = 'https://www.blendkit.com/api/v1'
OUT = '/home/user/assets_bk'
def _j(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'blender-asset-fetch'}), timeout=60) as r: return json.load(r)
def search(q, kind='model', n=12):
    qs = f'{q} asset_type:{kind} license:cc_zero is_free:true'
    d = _j(f'{API}/search/?query={urllib.parse.quote(qs)}&page_size={n}')
    return [r for r in d['results'] if r.get('license') == 'cc_zero' and r.get('isFree')]
def get(r):
    f = next(f for f in r['files'] if f['fileType'] == 'blend')
    d = _j(f['downloadUrl'] + '?scene_uuid=00000000-0000-0000-0000-000000000000')
    url = d['filePath'] if isinstance(d.get('filePath'), str) else d['filePath']
    if not isinstance(url, str): url = d.get('filePaths', [{}])[0].get('url') or url
    slug = re.sub(r'[^a-z0-9]+', '_', r['name'].lower()).strip('_')
    os.makedirs(f'{OUT}/{slug}', exist_ok=True); dst = f'{OUT}/{slug}/{slug}.blend'
    urllib.request.urlretrieve(url, dst)
    json.dump({'name': r['name'], 'id': r['id'], 'assetBaseId': r.get('assetBaseId'), 'license': r['license'], 'author': r.get('author', {}).get('fullName'), 'dimensions': [r.get('dimensionX'), r.get('dimensionY'), r.get('dimensionZ')]}, open(f'{OUT}/{slug}/meta.json', 'w'), indent=1)
    return dst
if __name__ == '__main__':
    cmd, q = sys.argv[1], sys.argv[2]; kind = sys.argv[3] if len(sys.argv) > 3 else 'model'
    if cmd == 'search':
        for r in search(q, kind, int(sys.argv[4]) if len(sys.argv) > 4 else 12):
            print('%-50s %s  %sx%sx%s m' % (r['name'][:50], r['assetBaseId'], r.get('dimensionX'), r.get('dimensionY'), r.get('dimensionZ')))
    else:
        hits = search(f'asset_base_id:{q}', kind, 1) if re.fullmatch(r'[0-9a-f-]{36}', q) else search(q, kind, 1)
        print(get(hits[0]))
