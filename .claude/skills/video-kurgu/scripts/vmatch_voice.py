# Telefon kaydını video sesine eşitler: zincir + 1/3 oktav LTAS eşleme (2 tur) + oda tınısı + oda sesi + konuşma seviyesi
import numpy as np, subprocess, soundfile as sf, sys, json
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
VOICE=open(A+'code/chain.txt').read().strip()+",rubberband=pitch=0.971:formant=preserved:pitchq=quality,equalizer=f=190:t=q:w=0.9:g=3,equalizer=f=3200:t=q:w=1.4:g=-1.5,highshelf=f=9000:g=0.5,acompressor=threshold=-22dB:ratio=2.5:attack=12:release=140:makeup=1.5,asoftclip=type=tanh"
CF=[63,80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500]
def rd(f,ss=None,t=None):
    c=['ffmpeg','-v','error']+(['-ss',str(ss),'-t',str(t)] if ss is not None else [])+['-i',f,'-ac','1','-ar','48000','-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).astype(float)
def ltas(x):
    h=4096; S=np.zeros(h//2+1); n=0
    thr=np.percentile([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0,len(x)-h,h//2)],60)
    for i in range(0,len(x)-h,h//2):
        s=x[i:i+h]
        if np.sqrt(np.mean(s**2))<thr: continue   # sadece konuşma (üst %40 enerji)
        S+=np.abs(np.fft.rfft(s*np.hanning(h)))**2; n+=1
    f=np.fft.rfftfreq(h,1/48000); out=[]
    for c in CF:
        m=(f>=c/2**(1/6))&(f<c*2**(1/6)); out.append(10*np.log10(S[m].mean()/n+1e-20))
    out=np.array(out); return out-out[CF.index(1000)]
def speech_level(x):
    h=int(0.4*48000); r=[20*np.log10(np.sqrt(np.mean(x[i:i+h]**2))+1e-9) for i in range(0,len(x)-h,h//2)]
    return np.percentile(r,80)
def ff(src,af,out):
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-af',af,'-ar','48000','-ac','1',out],check=True)
def fir(g): return "firequalizer=gain_entry='"+';'.join(f'entry({c},{v:.2f})' for c,v in zip(CF,g))+"':zero_phase=on"
if __name__=='__main__':
    src,out=sys.argv[1],sys.argv[2]; WET_DB=float(sys.argv[3]) if len(sys.argv)>3 else -20
    tgt=np.mean([ltas(rd(A+'out/FULL_v9.mp4',a,40)) for a in (15,55,105,140)],axis=0)
    body=rd(A+'out/FULL_v9.mp4',105,60); tlev=speech_level(body)
    tmp=A+'am/t.wav'; base=src
    ff(src,VOICE,A+'am/c0.wav')
    g=np.zeros(len(CF))
    for it in range(3):
        ff(A+'am/c0.wav',fir(g),tmp)
        d=tgt-ltas(rd(tmp)); d=np.convolve(np.pad(d,1,mode='edge'),[0.25,0.5,0.25],'valid')
        g=np.clip(g+0.6*d,-12,12); print('tur',it,'kalan fark',np.round(d,1).tolist())
    # oda tınısı: kamera mikrofonu uzakta -> hafif erken yansımalar; oda sesi: ham videonun sessiz anı, aynı zincirden
    room_src=A+'am/room.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-ss','3238.2','-t','5.5','-i',A+'au/full48.wav','-af',VOICE,'-ac','1','-ar','48000',room_src],check=True)
    ff(A+'am/c0.wav',fir(g),tmp)
    x=rd(tmp)
    # yayık oda yansıması: kısa sentetik oda tepkisi (üstel sönen gürültü, ~0.25 sn), tarak filtresi yok
    rng=np.random.default_rng(7); n=int(0.35*48000); tt=np.arange(n)/48000
    ir=rng.standard_normal(n)*np.exp(-tt/0.05); ir[:int(0.006*48000)]=0; ir/=np.sqrt(np.sum(ir**2))
    from scipy.signal import fftconvolve, butter, sosfilt
    wet=fftconvolve(x,ir)[:len(x)]; wet=sosfilt(butter(2,[200,5000],'bandpass',fs=48000,output='sos'),wet)
    x=x+wet*10**(WET_DB/20); x*=10**((tlev-speech_level(x))/20)
    rm=rd(room_src); rm=np.tile(rm,int(len(x)/len(rm))+1)[:len(x)]
    # oda sesi: videodaki gövdeyle aynı kazanç (ham kaba sesi aynı zincirden geçirip FULL ile karşılaştır)
    ff(A+'au/kaba.wav',VOICE,A+'am/kb.wav'); kb=rd(A+'am/kb.wav',105,60)
    G=tlev-speech_level(kb); rm*=10**(G/20); print('oda kazancı',round(G,1))
    y=x+rm; y=np.clip(y,-0.98,0.98)
    # son düzeltme: yansıma + oda sesiyle oluşan kalan farkı da kapat
    d=tgt-ltas(y); d=np.convolve(np.pad(d,1,mode='edge'),[0.25,0.5,0.25],'valid'); d=np.clip(d,-6,6)
    sf.write(A+'am/pre.wav',y,48000); ff(A+'am/pre.wav',fir(0.8*d),A+'am/post.wav'); y=rd(A+'am/post.wav'); y*=10**((tlev-speech_level(y))/20); y=np.clip(y,-0.98,0.98)
    sf.write(out,y.astype(np.float32),48000,subtype='FLOAT')
    print('seviye hedef',round(tlev,1),'sonuç',round(speech_level(y),1),'kalan ltas',np.round(tgt-ltas(y),1).tolist())
    json.dump(g.tolist(),open(out+'.eq.json','w'))
