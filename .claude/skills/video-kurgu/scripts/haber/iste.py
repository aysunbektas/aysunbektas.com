import soundfile as sf, numpy as np, subprocess, sys, re
S=sys.argv[1]; sr=48000
a=sf.read(f'{S}/son_D_alcak.wav')[0]
rms=lambda x:np.sqrt((x**2).mean())
def put(b,seg,t0,f=0.012):
    b=b.copy(); i=int(t0*sr); n=len(seg); k=int(f*sr); w=np.ones(n); w[:k]=np.linspace(0,1,k); w[-k:]=np.linspace(1,0,k)
    b[i:i+n]=b[i:i+n]*(1-w[:,None])+seg*w[:,None]; return b
CH=open('/home/user/work/render2.py').read(); CH=''.join(re.findall(r'"(.*?)"',re.search(r'CH=\((.*?)\)\n',CH,re.S).group(1)))
subprocess.run(['ffmpeg','-v','error','-y','-ss','289.6','-t','1.6','-i','/home/user/work/coca/raw/IMG_7415.MOV','-vn','-ac','2','-ar','48000','-af',CH,f'{S}/_t1i.wav'],check=True)
t,_=sf.read(f'{S}/_t1i.wav'); seg=t[int((290.585-289.6)*sr):int((290.81-289.6)*sr)]
ref=a[int(18.18*sr):int(18.37*sr)]; seg=seg*rms(ref)/rms(seg)
X=a.copy(); i0,i1=int(18.155*sr),int(18.375*sr); X[i0:i1]*=0  # eski "işte"yi kaldır
X=put(X,seg,18.375-len(seg)/sr)
Y=a.copy(); i0,i1=int(18.155*sr),int(18.205*sr); g=np.ones(len(Y)); g[i0:i1]=0; n=int(.012*sr); g[i1:i1+n]=np.linspace(0,1,n); Y=Y*g[:,None]
for n,x in [('X_diger_cekim_iste',X),('Y_iste_girisi_kirpik',Y)]:
    sf.write(f'{S}/{n}.wav',np.clip(x,-1,1),sr)
    subprocess.run(['ffmpeg','-v','error','-y','-ss','15.7','-t','4.6','-i','/home/user/work/final_dl/cocacola_dudak.mp4','-ss','15.7','-t','4.6','-i',f'{S}/{n}.wav','-map','0:v','-map','1:a','-vf','scale=720:1280','-c:v','libx264','-crf','20','-c:a','aac','-b:a','192k',f'/home/user/aysunbektas.com/varya_{n}.mp4'],check=True)
print('ok')
