import soundfile as sf, numpy as np, subprocess, sys
S=sys.argv[1]; sr=48000
def fx(x,flt):
    sf.write(f'{S}/_i.wav',x,sr); subprocess.run(['ffmpeg','-v','error','-y','-i',f'{S}/_i.wav','-af',flt,'-ar','48000',f'{S}/_o.wav'],check=True)
    return sf.read(f'{S}/_o.wav')[0]
def mute(b,t0,t1,f=0.02):
    i0,i1=int(t0*sr),int(t1*sr); n=int(f*sr); g=np.ones(len(b))
    g[i0:i1]=0
    if i0>=n: g[i0-n:i0]=np.linspace(1,0,n)
    g[i1:i1+n]=np.linspace(0,1,n); return b*g[:,None]
for src,name in [('D_diger_cekim','D_alcak')]:
    a=sf.read(f'{S}/{src}.wav')[0]
    if name=='D_alcak':
        T0,T1=17.58,18.10; win=a[int(T0*sr):int(T1*sr)]; y=fx(win,'rubberband=pitch=0.92:formant=preserved')[:len(win)]
        f=int(.015*sr); w=np.ones(len(y)); w[:f]=np.linspace(0,1,f); w[-f:]=np.linspace(1,0,f)
        a[int(T0*sr):int(T0*sr)+len(y)]=win*(1-w[:,None])+y*w[:,None]
    a=mute(a,0.0,0.53,0.02)        # baştaki nefes
    a=mute(a,18.07,18.165,0.012)   # "işte" öncesi tık
    a=mute(a,18.875,19.215,0.015)  # "onlarla" sonrası yutkunma
    sf.write(f'{S}/son_{name}.wav',np.clip(a,-1,1),sr)
    subprocess.run(['ffmpeg','-v','error','-y','-ss','15.7','-t','4.6','-i','/home/user/work/final_dl/cocacola_dudak.mp4','-ss','15.7','-t','4.6','-i',f'{S}/son_{name}.wav','-map','0:v','-map','1:a','-vf','scale=720:1280','-c:v','libx264','-crf','20','-c:a','aac','-b:a','192k',f'/home/user/aysunbektas.com/varya_son_{name}.mp4'],check=True)
print('ok')
