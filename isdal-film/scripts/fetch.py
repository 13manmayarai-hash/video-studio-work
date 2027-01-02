# fetch.py kind res name...   (Poly Haven, CC0) resumable
import json,sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor
kind,res=sys.argv[1:3]; root='/home/user/isdal/assets'
def curl(u,p):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    if not os.path.exists(p) or os.path.getsize(p)==0:
        subprocess.run(["curl","-sSfL","--retry","3","-A","Mozilla/5.0","-o",p,u],check=True)
def one(a):
    try:
        f=json.loads(subprocess.run(["curl","-sSfL","-A","Mozilla/5.0",f"https://api.polyhaven.com/files/{a}"],capture_output=True,check=True).stdout)
        if kind=='hdri': curl(f['hdri'][res]['exr']['url'],f"{root}/hdri/{a}.exr"); return a
        r=res if res in f['blend'] else sorted(f['blend'])[0]
        b=f['blend'][r]['blend']; d={'models':'models','tex':'tex'}[kind]
        for rel,v in b.get('include',{}).items(): curl(v['url'],f"{root}/{d}/{a}/{rel}")
        curl(b['url'],f"{root}/{d}/{a}/{a}.blend"); return a
    except Exception as e: return f'FAIL {a} {e}'
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(one,sys.argv[3:]): print(r,end=' ',flush=True)
print()
