# kullanım: enhmix.py enhanced.wav chain.txt out.wav dur   (radyo parçaları ses_raw'dan aynen alınır, parça seviyeleri ses_raw ile eşlenir)
import sys, json, subprocess, numpy as np, soundfile as sf
enh,chain,out,dur=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4])
O='/home/user/work/coca/out3'; SR=48000
subprocess.run(['ffmpeg','-v','error','-y','-i',enh,'-af','aresample=48000,'+open(chain).read().strip(),'-ac','1','-ar','48000',out+'.tmp.wav'],check=True)
x,_=sf.read(out+'.tmp.wav'); ref,_=sf.read(O+'/ses_raw.wav'); n=min(len(x),len(ref),int(dur*SR)); x=x[:n]; ref=ref[:n]
TL=json.load(open(O+'/timeline.json')); C=json.load(open('/home/user/work/cut_v3.json')); R={p['label'] for p in C['pieces'] if p.get('radio')}
y=np.zeros(n); F=int(0.02*SR)
for p in TL:
    a,b=int(p['T0']*SR),min(int(p['T1']*SR),n)
    if a>=n: break
    if p['label'] in R: seg=ref[a:b]
    else:
        s=x[a:b]; r=ref[a:b]; g=np.sqrt((r**2).mean()+1e-12)/np.sqrt((s**2).mean()+1e-12); seg=s*g
    w=np.ones(b-a); w[:F]=np.linspace(0,1,F); w[-F:]=np.linspace(1,0,F)
    y[a:b]+=seg*w
y=np.clip(y,-0.98,0.98); sf.write(out,y,SR); print('ok',out,round(20*np.log10(abs(y).max()),1))
