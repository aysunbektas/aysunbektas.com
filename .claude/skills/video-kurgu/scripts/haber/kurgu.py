# Coca-Cola / Dünyadan Marka Haberleri kurgu motoru
# cut.json -> parça videoları + ses zaman çizelgesi + altyazı + efektler -> final
import json, subprocess, sys, os, numpy as np, soundfile as sf, re
W='/home/user/work/coca'; OUT=W+'/out';
import json as _j; _C=_j.load(open(sys.argv[1])); OUT=W+'/'+_C.get('out','out'); os.makedirs(OUT+'/pc',exist_ok=True); os.makedirs(OUT+'/pc_raw',exist_ok=True)
C=json.load(open(sys.argv[1])); TAG=sys.argv[2] if len(sys.argv)>2 else 'v1'
P=C['pieces']; FPS=30; SR=48000
RAW=os.environ.get('RAW')=='1'
COL="null" if RAW else "colorchannelmixer=rr=0.975:gg=0.995:bb=1.03,curves=all='0/0 0.2/0.225 0.5/0.56 0.8/0.85 1/1',eq=saturation=1.04,unsharp=5:5:0.4"
fr=lambda x: round(x*FPS)/FPS
# ---- zaman çizelgesi (ses), çerçeveye yuvarlanmış
T=[0.0]
for p in P: T.append(fr(T[-1]+(p['b']-p['a'])/p.get('speed',1.0)))
for i,p in enumerate(P):
    p['T0'],p['T1']=T[i],T[i+1]; p['d']=T[i+1]-T[i]
    p['j']=p.get('j',0.0) if i>0 else 0.0
TOT=T[-1]+C.get('tail',0.0)
# ---- ses: numpy ile kes, eşitle, yumuşak geçiş
if not os.path.exists(W+'/a48.wav'):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',W+'/raw/IMG_7415.MOV','-map','0:a:0','-vn','-ac','1','-ar','48000',W+'/a48.wav'],check=True)
A,_=sf.read(W+'/a48.wav')
buf=np.zeros(int((TOT+1)*SR))
F=int(0.03*SR); ramp=0.5-0.5*np.cos(np.linspace(0,np.pi,F))
for p in P:
    sp=p.get('speed',1.0)
    x=A[int(p['a']*SR):int(p['a']*SR)+int(p['d']*sp*SR)+SR//10].copy()
    af=[]
    if sp!=1.0: af.append(f'atempo={sp}')
    PLAIN=os.environ.get('PLAIN')=='1'
    if C.get('voice') and not p.get('radio') and not PLAIN: af.append(open(C['voice']).read().strip())
    if p.get('radio') and not PLAIN: af.append("highpass=f=380,lowpass=f=3300,equalizer=f=1800:t=q:w=1:g=5,acompressor=threshold=-26dB:ratio=8:attack=2:release=60:makeup=8,asoftclip=type=hard:threshold=0.5")
    if af:
        sf.write(OUT+'/_p.wav',x,SR); subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',OUT+'/_p.wav','-af',','.join(af),'-ar',str(SR),'-ac','1',OUT+'/_q.wav'],check=True)
        x,_=sf.read(OUT+'/_q.wav')
    x=x[:int(p['d']*SR)].copy()
    # konuşma p90 -> -22 dB
    h=480; n=len(x)//h; e=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-9)
    g=np.clip(-22-np.percentile(e,90),-6,9)+p.get('gain',0); x*=10**(g/20)
    x[:F]*=ramp; x[-F:]*=ramp[::-1]
    i=int(p['T0']*SR); buf[i:i+len(x)]+=x
if os.environ.get('PLAIN')=='1': sf.write(OUT+'/ses_plain.wav',buf[:int(TOT*SR)],SR); sys.exit()
sf.write(OUT+('/ses_raw.wav' if RAW else '/ses_ham.wav'),buf[:int(TOT*SR)],SR)
# ---- video parçaları: görüntü [a+j_i, b+j_{i+1}]
segs=[]
for i,p in enumerate(P):
    jn=P[i+1]['j'] if i+1<len(P) else C.get('tail',0.0)
    v0=p['a']+p['j']; nfr=round((p['d']-p['j']+jn)*FPS)
    z=p.get('zoom',1.0); zy=p.get('zy',0.30)
    sp=p.get('speed',1.0)
    pre=f"setpts=PTS/{sp}," if sp!=1.0 else ""
    if p.get('bw'):
        dd=(p['d']-p['j']+jn); z0=p.get('zoom',1.12)
        pre+=f"scale=w='trunc(1080*({z0}+0.16*t/{dd:.3f})/2)*2':h=-2:eval=frame:flags=bicubic,crop=1080:1920:(iw-1080)/2:(ih-1920)*0.32,hue=s=0,eq=contrast=1.15:brightness=-0.02,"
        z=1.0
    vf=pre+f"fps=30,"+(f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*{zy},scale=1080:1920:flags=lanczos," if z!=1.0 else "")+COL+",setsar=1,format=yuv420p"
    f=f"{OUT}/{'pc_raw' if RAW else 'pc'}/{i:02d}.mp4"; segs.append(f)
    key=f"{v0:.3f}|{nfr}|{vf}"
    if os.path.exists(f+'.key') and open(f+'.key').read()==key: continue
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',f'{v0:.3f}','-i',W+'/px.mkv','-an','-vf',vf,'-frames:v',str(nfr),'-c:v','libx264','-preset','fast','-crf','16','-r','30',f],check=True)
    open(f+'.key','w').write(key)
open(OUT+'/list_raw.txt' if RAW else OUT+'/list.txt','w').write(''.join(f"file '{s}'\n" for s in segs))
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',OUT+('/list_raw.txt' if RAW else '/list.txt'),'-c','copy',OUT+('/video_ham_raw.mp4' if RAW else '/video_ham.mp4')],check=True)
json.dump([{k:p[k] for k in ('label','a','b','T0','T1','j')} for p in P],open(OUT+'/timeline.json','w'),ensure_ascii=False,indent=0)
print('süre',round(TOT,2))
