import json,numpy as np,sys,glob
sys.path.insert(0,'/home/user/work'); from cands import C
G=[json.loads(l) for f in sorted(glob.glob('/home/user/work/coca/g[ABC].jsonl')) for l in open(f)]
G=[g for g in G if 'pitch' in g]; T=np.array([g['t'] for g in G])
W=[w for l in open('/home/user/work/coca/utt.jsonl') for w in json.loads(l)['words']]
def gz(a,b):
    gs=[G[i] for i in np.where((T>=a)&(T<=b))[0]]
    if not gs: return None,None
    dn=np.array([(g['eyeLookDownLeft']+g['eyeLookDownRight'])/2 for g in gs]); side=np.array([max(g['eyeLookOutLeft'],g['eyeLookOutRight']) for g in gs])
    return np.mean((dn<0.4)&(side<0.35)), max((g['mouthSmileLeft']+g['mouthSmileRight'])/2 for g in gs)
for k,L in C.items():
    print(k)
    for c in L:
        cams=[];sm=0;txt=[];pr=[]
        for a,b in c:
            g,s=gz(a,b)
            if g is not None: cams.append(g*(b-a)); sm=max(sm,s)
            ws=[w for w in W if a<=w[0]<b]; txt+= [w[2] for w in ws]; pr+=[w[3] for w in ws]
        dur=sum(b-a for a,b in c)
        cam=sum(cams)/dur if cams else -1
        print(f"   {str(c):40s} kam%{cam*100:4.0f} gül{sm:.2f} pmin{min(pr or [0]):.2f} | {' '.join(txt)}")
