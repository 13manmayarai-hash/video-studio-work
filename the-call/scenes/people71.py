# Varied MakeHuman people for crowd shots: men, women, old people and children, with hair (MakeHuman CC0 data).
import numpy as np, math, random, bpy
import figures as FG
MQ=FG.MQ
ETH=('african','asian','caucasian')
def _mix(sex,age,eth=(0.25,0.6,0.15)):
    return {f'macrodetails/{e}-{sex}-{age}':w for e,w in zip(ETH,eth)}
_cur={}
def body(sex='male',age='young',eth=(0.25,0.6,0.15),extra=None):
    """morph the shared base mesh to this person (undo the last one first)"""
    global _cur
    FG.init()
    if not _cur: _cur={**MQ.MALE,'macrodetails/universal-male-young-maxmuscle-averageweight':0.25}
    want={**_mix(sex,age,eth),**(extra or {})}
    d={}
    for k,w in _cur.items(): d[k]=d.get(k,0)-w
    for k,w in want.items(): d[k]=d.get(k,0)+w
    MQ.morph({k:w for k,w in d.items() if abs(w)>1e-9}); _cur=want
    FG.V_mh=np.stack([MQ._V[:,0],MQ._V[:,2],-MQ._V[:,1]],1)
HAIR={'short':('../hair/short02','short02.mhclo'),'short3':('../hair/short03','short03.mhclo'),'long':('../hair/long01','long01.mhclo'),
      'braid':('../hair/braid01','braid01.mhclo'),'bob':('../hair/bob02','bob02.mhclo'),'pony':('../hair/ponytail01','ponytail01.mhclo'),'short4':('../hair/short04','short04.mhclo')}
def person(name,sex,age,cloth,hair=None,hair_col=(0.025,0.018,0.014),eth=(0.25,0.6,0.15),extra=None,tint=None):
    body(sex,age,eth,extra)
    items=[(cloth,cloth+'.mhclo',tint,0.85,0.25)]
    if hair: f,c=HAIR[hair]; items.append((f,c,hair_col,0.55))
    return FG.dress(name,items)
