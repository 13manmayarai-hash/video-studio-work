import json, re, difflib
TM=json.load(open('vclone/timing.json'))
acts=['COLD OPEN','ACT 1','ACT 2','ACT 3','ACT 4','ACT 5','ACT 6','EPILOGUE']
lens=[92.89,175.96,215.18,77.09,187.92,146.67,62.11,37.84]
off=[sum(lens[:i]) for i in range(8)]
# parse script: notes in [..] attach to the next spoken paragraph
L=open('great_train_robbery_script_v3.md').read().split('\n')
notes=[]; pairs=[]
for l in L:
    s=l.strip()
    if s.startswith('[') and s.endswith(']'): notes.append(s[1:-1]); continue
    if s.startswith(('STAMP:','TEXT:')): notes.append(s); continue
    s=s.lstrip('⟡ ').strip()
    if s.startswith('|') or s.startswith('#') or s.startswith('-') or not s: continue
    if len(s)>25 and notes is not None:
        pairs.append((s,notes)); notes=[]
def find(text):
    best=max(TM,key=lambda r: difflib.SequenceMatcher(None,r['text'][:120],text[:120]).ratio())
    return best if difflib.SequenceMatcher(None,best['text'][:120],text[:120]).ratio()>0.8 else None
vis={}
for s,n in pairs:
    r=find(s)
    if r and n: vis[(r['act'],r['par'])]=n
# sound cues: from my spec
ns={}; exec(open('shots/spec.py').read(),ns); SHOTS=ns['SHOTS']
snd={(a,p):s for a,p,_,_,s in SHOTS}
mine={(a,p):(t,d) for a,p,t,d,_ in SHOTS}
music=['Tension 1','Trenchcoats','Tension 2','Out There','Behind the Curtain','Estimations','Thread the Needle','Thread the Needle (cont.)']
fmt=lambda t: f"{int(t//60)}:{t%60:04.1f}"
out=["# The Great Train Robbery — shot list v1 (timed to narration v2)","",
"Picture notes come from the approved script v3 (its bracketed visual directions); timings are exact,",
"measured from the narration v2 audio. **Source** = SCRIPT (script's own visual note) or ADDED (no note in the",
"script for that line; suggestion). Sound cues follow the cue sheet. Figure colours as in the script:",
"RED = robbers · WHITE = railway / postal staff, victims · BLUE = police · GOLD = Tommy Butler.","",
f"Total running time: {fmt(sum(lens))} (narration only; add head/tail and pauses in the edit).",""]
n=0; added=0
for a in range(8):
    out+=[f"## {acts[a]} — starts {fmt(off[a])} · music: {music[a]}","","| # | Time | Narration (start) | Picture | Source | Sound |","|---|---|---|---|---|---|"]
    for r in [x for x in TM if x['act']==a]:
        k=(a,r['par']); n+=1
        if k in vis: pic=' / '.join(vis[k]); src='SCRIPT'
        else: pic=mine.get(k,('', '—'))[1]; src='ADDED'; added+=1
        out.append(f"| {n} | {fmt(off[a]+r['start'])} | {r['text'][:70].replace('|','/')}… | {pic.replace('|','/')} | {src} | {snd.get(k,'')} |")
    out.append("")
open('shots/shot_list_v1.md','w').write('\n'.join(out))
print('beats',n,'script notes used',n-added,'added',added)
