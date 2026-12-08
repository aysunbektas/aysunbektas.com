import numpy as np
env=np.load('/home/user/work/coca/env.npy'); TH=-51.0
def islands(a,b):
    i0,i1=int(a/0.02),int(b/0.02); on=env[i0:i1]>TH
    I=[];s=None
    for k,v in enumerate(on):
        if v and s is None:s=k
        if (not v or k==len(on)-1) and s is not None:I.append([(i0+s)*0.02,(i0+k)*0.02]);s=None
    M=[]
    for x in I:
        if M and x[0]-M[-1][1]<0.12:M[-1][1]=x[1]
        else:M.append(x)
    return [x for x in M if x[1]-x[0]>=0.08]
def subs(a,b,pause=0.32,pre=0.10,post=0.15,keep=0.0):
    I=islands(a,b)
    # baştaki/sondaki yarım (aralık dışına taşan) adaları at
    if I and I[0][0]<=a+0.02 and len(I)>1: I=I[1:]
    if I and I[-1][1]>=b-0.02 and len(I)>1: I=I[:-1]
    out=[]
    for s,e in I:
        if out and s-out[-1][1]+post < pause+keep: out[-1][1]=e
        else: out.append([s,e])
    return [[round(s-pre,3),round(e+post,3)] for s,e in out]
