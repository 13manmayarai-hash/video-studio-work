import json, os, sys, urllib.request
OUT='/home/user/dl/ph'
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'video-render-script/1.0'}), timeout=60).read()
def fetch(aid, res='1k'):
    d=json.loads(get(f'https://api.polyhaven.com/files/{aid}'))
    od=os.path.join(OUT,aid); os.makedirs(od,exist_ok=True)
    if 'hdri' in d:
        r=d['hdri'].get('2k') or d['hdri'][sorted(d['hdri'])[0]]; u=r['hdr']['url']; open(os.path.join(od,os.path.basename(u)),'wb').write(get(u)); return 'hdri'
    if 'gltf' in d:
        g=d['gltf'].get(res) or d['gltf'][sorted(d['gltf'])[0]]
        g=g['gltf']; main=g['url']; open(os.path.join(od,os.path.basename(main)),'wb').write(get(main))
        for rel,inf in g.get('include',{}).items():
            p=os.path.join(od,rel); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(get(inf['url']))
        return 'model'
    out={}
    for m in ('Diffuse','diff','Rough','rough','nor_gl','Displacement','AO','arm'):
        if m in d:
            r=d[m].get(res) or d[m][sorted(d[m])[0]]
            f=r.get('jpg') or r.get('png'); u=f['url']; p=os.path.join(od,os.path.basename(u)); open(p,'wb').write(get(u)); out[m]=p
    return 'tex '+','.join(out)
if __name__=='__main__':
    for a in sys.argv[1:]:
        try: print(a, fetch(a), flush=True)
        except Exception as e: print(a,'FAIL',e, flush=True)
