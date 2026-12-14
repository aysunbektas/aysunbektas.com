# parça listesi -> senkronlu birleştirme (video+ses eşit süre, 0.1 sn çapraz geçiş)
import json,subprocess,sys,numpy as np,wave
D=sys.argv[1]; P=json.load(open(D+'/pieces.json'))
X=0.08; durs=[]; XS=[p.get('x',X) for p in P]
def p90(wav,a,b):
    w=wave.open(wav); sr=w.getframerate(); w.setpos(int(a*sr)); x=np.frombuffer(w.readframes(int((b-a)*sr)),np.int16).reshape(-1,2).mean(1)/32768
    fl=960; n=len(x)//fl; e=20*np.log10(np.sqrt((x[:n*fl].reshape(n,fl)**2).mean(1))+1e-9); return np.percentile(e,90)
for i,p in enumerate(P):
    src,a,b,sp=p['src'],p['a'],p['b'],p.get('speed',1.0)
    g=float(np.clip(-22-p90(f"{D}/{src}.wav",a,b),-6,9))
    d=round(round((b-a)/sp*30)/30,4); durs.append(d)
    af=f"volume={g:.2f}dB"+(f",atempo={sp}" if sp!=1 else "")+f",aformat=sample_rates=48000:channel_layouts=stereo,apad,atrim=duration={d},afade=t=in:d=0.012,afade=t=out:st={d-0.015:.4f}:d=0.015"
    z=p.get('zoom',1.0); zf=(f",scale={int(1080*z)//2*2}:{int(1920*z)//2*2},crop=1080:1920:(iw-1080)/2:(ih-1920)*0.35" if z!=1 else "")
    vf=(f"setpts=PTS/{sp}," if sp!=1 else "")+"fps=30"+zf+f",trim=duration={d},setpts=PTS-STARTPTS"
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(a),'-t',str(b-a+0.3),'-i',f'{D}/{src}.mp4','-ss',str(a),'-t',str(b-a+0.3),'-i',f'{D}/{src}.wav',
        '-filter_complex',f'[0:v]{vf}[v];[1:a]{af}[a]','-map','[v]','-map','[a]','-c:v','libx264','-preset','fast','-crf','14','-c:a','pcm_s16le',f'{D}/pc_{i:02d}.mov'],check=True)
# sert kesim (xfade hayalet görüntü yapıyordu); ses parçaları 12-15 ms yumuşak uçlu
starts=[0.0]
for i in range(1,len(P)): starts.append(round(starts[-1]+durs[i-1],4))
fc=[''.join(f'[{i}:v][{i}:a]' for i in range(len(P)))+f'concat=n={len(P)}:v=1:a=1[v][a]']; vp,ap='v','a'
cmd=['ffmpeg','-nostdin','-v','error','-y']
for i in range(len(P)): cmd+=['-i',f'{D}/pc_{i:02d}.mov']
cmd+=['-filter_complex',';'.join(fc),'-map',f'[{vp}]','-map',f'[{ap}]']
cmd+=['-c:v','libx264','-preset','fast','-crf','14','-c:a','pcm_s16le',f'{D}/kaba.mov']
subprocess.run(cmd,check=True)
json.dump({'starts':starts,'durs':durs},open(D+'/timeline.json','w')); print('toplam',round(starts[-1]+durs[-1],2))
