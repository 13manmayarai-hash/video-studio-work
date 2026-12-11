import numpy as np
def load(path):
    V=[]; F={}; g=None
    for line in open(path):
        if line.startswith('v '): V.append([float(x) for x in line.split()[1:4]])
        elif line.startswith('g '): g=line.split()[1]
        elif line.startswith('f '):
            F.setdefault(g,[]).append([int(t.split('/')[0])-1 for t in line.split()[1:]])
    V=np.array(V)
    V=V[:,[0,2,1]]*np.array([1,-1,1])   # Y-up -> Z-up, facing -Y
    J={}
    for k,fs in F.items():
        if k.startswith('joint-'):
            idx=np.unique(np.concatenate([np.array(f) for f in fs]))
            J[k[6:]]=V[idx].mean(0)
    return V,F,J
