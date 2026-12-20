import numpy as np, subprocess, sys
sys.path.insert(0,'/home/user/work/tools'); from ltas import ltas, bands
S=sys.argv[1]; src=sys.argv[2]; ref=sys.argv[3]
EB=[100,140,200,280,400,560,800,1100,1600,2200,3200,4500,6300,9000]
def bandv(path):
    f,db,_,_=ltas(path); out=[]
    for b in EB:
        m=(f>b/2**(1/4))&(f<b*2**(1/4)); out.append(10*np.log10(np.mean(10**(db[m]/10))))
    out=np.array(out); return out-out[3:11].mean()
R=bandv(ref); G=np.zeros(len(EB))
PRE=sys.argv[5] if len(sys.argv)>5 else "highpass=f=75,afftdn=nr=8:nf=-50"
POST="acompressor=threshold=-24dB:ratio=2.5:attack=10:release=150:makeup=2:knee=6,deesser=i=0.4"
def chain(G): return PRE+','+','.join(f"equalizer=f={b}:t=o:w=0.6:g={g:.1f}" for b,g in zip(EB,G))+','+POST
for it in range(5):
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-t','60','-af',chain(G),f'{S}/_m.wav'],check=True)
    C=bandv(f'{S}/_m.wav'); d=R-C
    print(it,' '.join(f'{b}:{x:+.1f}' for b,x in zip(EB,d)))
    G=np.clip(G+0.8*d,-9,[5,7,7,6,3,3,3,3,4,4,4,4,4,3])
print(chain(G)); open(sys.argv[4] if len(sys.argv)>4 else "/home/user/work/tools/voice_chain.txt","w").write(chain(G))
