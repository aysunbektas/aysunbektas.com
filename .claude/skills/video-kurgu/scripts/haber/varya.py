import soundfile as sf, numpy as np, subprocess, sys, re
S=sys.argv[1]; sr=48000
a,_=sf.read(f'{S}/fin48.wav'); 
def fx(x,flt):
    sf.write(f'{S}/_i.wav',x,sr); subprocess.run(['ffmpeg','-v','error','-y','-i',f'{S}/_i.wav','-af',flt,'-ar','48000',f'{S}/_o.wav'],check=True)
    y,_=sf.read(f'{S}/_o.wav'); return y
def put(base,seg,t0,fade=0.015):
    b=base.copy(); i=int(t0*sr); n=len(seg); f=int(fade*sr)
    w=np.ones(n); w[:f]=np.linspace(0,1,f); w[-f:]=np.linspace(1,0,f)
    b[i:i+n]=b[i:i+n]*(1-w[:,None])+seg*w[:,None]; return b
rms=lambda x:np.sqrt((x**2).mean())
T0,T1=17.58,18.10
win=a[int(T0*sr):int(T1*sr)]
V={}
V['A_orijinal']=a
V['B_daha_alcak_ton']=put(a,fx(win,'rubberband=pitch=0.89:formant=preserved')[:len(win)],T0)
y=win.copy(); k=int((17.80-T0)*sr); g=np.ones(len(y)); g[k:]=10**(-7/20); g[k-int(.03*sr):k]=np.linspace(1,10**(-7/20),int(.03*sr))
V['C_sakin_kisa_ya']=put(a,fx(y*g[:,None],'rubberband=pitch=0.92:formant=preserved')[:len(win)],T0)
# D: diğer çekim (ham take 1)
CH=open('/home/user/work/render2.py').read(); CH=re.search(r'CH=\((.*?)\)\n',CH,re.S).group(1); CH=''.join(re.findall(r'"(.*?)"',CH))
subprocess.run(['ffmpeg','-v','error','-y','-ss','271.0','-t','1.6','-i','/home/user/work/coca/raw/IMG_7415.MOV','-vn','-ac','2','-ar','48000','-af',CH,f'{S}/_t1.wav'],check=True)
t1,_=sf.read(f'{S}/_t1.wav'); t1=t1[int(0.64*sr):int(1.12*sr)]
t1=fx(t1,f'atempo={len(t1)/len(win):.4f}')[:len(win)]
if len(t1)<len(win): t1=np.pad(t1,((0,len(win)-len(t1)),(0,0)))
t1=t1*rms(win)/rms(t1); V['D_diger_cekim']=put(a,t1,T0)
y=win.copy(); g=np.ones(len(y)); g[k:]=0; g[k-int(.04*sr):k]=np.linspace(1,0,int(.04*sr))
V['E_ya_yok']=put(a,y*g[:,None],T0)
for n,x in V.items():
    sf.write(f'{S}/{n}.wav',np.clip(x,-1,1),sr)
    subprocess.run(['ffmpeg','-v','error','-y','-ss','15.7','-t','3.9','-i','/home/user/work/final_dl/cocacola.mp4','-ss','15.7','-t','3.9','-i',f'{S}/{n}.wav','-map','0:v','-map','1:a','-vf','scale=720:1280','-c:v','libx264','-crf','20','-c:a','aac','-b:a','192k',f'/home/user/aysunbektas.com/varya_{n}.mp4'],check=True)
print('ok')
