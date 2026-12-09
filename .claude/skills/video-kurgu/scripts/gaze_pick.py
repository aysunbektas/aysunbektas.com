import json,numpy as np
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
G=[]
for f in ['au/g1.json','au/g2.json','au/g3.json']: G+=json.load(open(A+f))
G=np.array(sorted([[x if x is not None else np.nan for x in r] for r in G]),float)
def score(a,b):
    g=G[(G[:,0]>=a-0.05)&(G[:,0]<=b+0.05)]
    if not len(g): return None
    d=np.nan_to_num(g[:,3],nan=1.0)
    hi=d>0.72; run=mx=0
    for x in d>0.65: run=run+1 if x else 0; mx=max(mx,run)
    return dict(n=len(g),hi=int(hi.sum()),run=mx,mean=round(float(d.mean()),2),seq=''.join('X' if v>0.72 else ('x' if v>0.6 else '.') for v in d))
if __name__=='__main__':
    U=json.load(open(A+'units.json'))['U']
    for u in U:
        if u.get('title'): print('==',u['text']); continue
        print(f"[{u['id']}] {u['text'][:55]}")
        for x in u['c']:
            s=score(x['a'],x['b'])
            print(f"   {x['a']:8.2f} {x['dur']:4.2f} p{x['pmin']}/{x['pm']} r{x['r']} gap{x['gap']} | hi{s['hi']} run{s['run']} m{s['mean']} {s['seq']}")
