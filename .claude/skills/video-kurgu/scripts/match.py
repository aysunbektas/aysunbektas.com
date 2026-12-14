import subprocess,numpy as np,sys
B=[(80,200),(200,500),(500,1000),(1000,2500),(2500,5000),(5000,9000)]
def ld(f,ss,t,af='anull'):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-t',str(t),'-i',f,'-af',af,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
def prof(x):
    fr=x[:len(x)//2400*2400].reshape(-1,2400); e=(fr**2).mean(1); fr=fr[e>np.percentile(e,40)]
    S=(np.abs(np.fft.rfft(fr*np.hanning(2400),axis=1))**2).mean(0); f=np.fft.rfftfreq(2400,1/48000); tot=S[(f>80)&(f<9000)].sum()
    return np.array([10*np.log10(S[(f>=a)&(f<b)].sum()/tot) for a,b in B]), 10*np.log10(e[e>np.percentile(e,40)].mean())
t,tl=prof(ld('am/close_m_fix.wav',11.5,2.5))
af=sys.argv[1] if len(sys.argv)>1 else 'anull'
c,cl=prof(ld('out/FULL_v19.mp4',189.945,0.8,af))
print('hedef',t.round(1),'%.1f'%tl); print('klip ',c.round(1),'%.1f'%cl); print('fark ',(t-c).round(1),'seviye %.1f'%(tl-cl))
