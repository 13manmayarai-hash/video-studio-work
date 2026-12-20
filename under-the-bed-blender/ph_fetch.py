# Poly Haven (CC0) downloader: textures (diffuse/rough/normal), glTF models with their textures, HDRIs. Into $PH.
import json, os, sys, urllib.request
OUT = os.environ.get("PH", "/home/user/dl/ph"); RES = os.environ.get("PHRES", "1k")
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "video-render-script/1.0"}), timeout=120).read()
def fetch(aid):
    d = json.loads(get(f"https://api.polyhaven.com/files/{aid}")); od = os.path.join(OUT, aid); os.makedirs(od, exist_ok=True)
    if "hdri" in d:
        r = d["hdri"].get("2k") or d["hdri"][sorted(d["hdri"])[0]]; u = r["hdr"]["url"]; open(os.path.join(od, os.path.basename(u)), "wb").write(get(u)); return "hdri"
    if "gltf" in d:
        g = (d["gltf"].get(RES) or d["gltf"][sorted(d["gltf"])[0]])["gltf"]; open(os.path.join(od, os.path.basename(g["url"])), "wb").write(get(g["url"]))
        for rel, inf in g.get("include", {}).items():
            p = os.path.join(od, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(get(inf["url"]))
        return "model"
    got = []
    for m in ("Diffuse", "diff", "Rough", "rough", "nor_gl"):
        if m in d:
            r = d[m].get(RES) or d[m][sorted(d[m])[0]]; f = r.get("jpg") or r.get("png"); u = f["url"]; open(os.path.join(od, os.path.basename(u)), "wb").write(get(u)); got.append(m)
    return "tex " + ",".join(got)
for a in sys.argv[1:]:
    try: print(a, fetch(a), flush=True)
    except Exception as e: print(a, "FAIL", e, flush=True)
