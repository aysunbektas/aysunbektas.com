import json,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
A='/tmp/claude-0/s/797914534803/scratchpad/ai/'
SRC=A+'raw/IMG_7413.MOV'
P=json.load(open(A+'plan.json'))
os.makedirs(A+'pc3',exist_ok=True)
COL=open(A+'col.txt').read().strip()
HOOK="highpass=f=110,equalizer=f=250:t=q:w=1:g=-3,equalizer=f=3200:t=q:w=1.2:g=4,equalizer=f=6000:t=q:w=1:g=2,acompressor=threshold=-24dB:ratio=3:attack=5:release=80"
only=[int(x) for x in sys.argv[1:]]
def dur(p):
    hl=sum(e-s for s,e in p.get('holes',[])); return round(round((p['b']-p['a']-hl)/p.get('speed',1.0)*30)/30,4)
def render(i):
    p=P[i]; a,b=p['a'],p['b']; sp=p.get('speed',1.0); z=p.get('zoom',1.0); H=p.get('holes',[]); tag=p.get('tag','')
    d=dur(p)
    th=((p['vhold']-a-sum(e-s for s,e in H if e<=p['vhold']))/sp) if p.get('vhold') else 0
    sel=''.join(f'*not(between(t,{s-a:.3f},{e-a:.3f}))' for s,e in H)
    vsel=f"select='1{sel}',setpts=N/FRAME_RATE/TB," if H else ''
    asel=f"aselect='1{sel}',asetpts=N/SR/TB," if H else ''
    af=f"volume={p.get('gain',0)}dB,highpass=f=70"
    if tag=='hook': af+=","+HOOK
    ES=0.35 if tag=='end' else 0.0
    if tag=="end": af+=f",afade=t=out:st={d}:d=0.3"
    af=f"[0:a]{asel}{af}"+(f",atempo={sp}" if sp!=1.0 else "")+f",aformat=sample_rates=48000:channel_layouts=stereo,apad,atrim=duration={round(d+ES,4)}[ao]"
    vf=(f"[0:v]scale=1080:1920:flags=bicubic,fps=30,{vsel}"+(f"setpts=PTS/{sp}," if sp!=1.0 else "")
        +(f"crop=iw/{z}:ih/{z}:(iw-iw/{z})*{p.get('cx',0.5)}:(ih-ih/{z})*0.35,scale=1080:1920," if z!=1.0 else "")
        +(f"zoompan=z='1+{p['push']}*on/{int(d*30)}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*0.3':d=1:s=1080x1920:fps=30," if p.get('push') else "")+f"{COL},fps=30,setsar=1,format=yuv420p,"+(f"trim=duration={th:.3f},tpad=stop_mode=clone:stop_duration={d-th+0.1:.3f}," if th else "")+f"trim=duration={d}"+(f",tpad=stop_mode=clone:stop_duration={ES}" if ES else "")+"[vo]")
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','2','-ss',str(a),'-t',str(round(b-a,4)+0.25),'-i',SRC,'-filter_complex',vf+';'+af,'-map','[vo]','-map','[ao]','-c:v','libx264','-preset','fast','-crf','16','-c:a','pcm_s16le',f'{A}pc3/u_{p["id"]}.mov'],check=True)
    return i
idx=only or [i for i in range(len(P)) if not os.path.exists(f"{A}pc3/u_{P[i]['id']}.mov")]
with ThreadPoolExecutor(4) as ex:
    for i in ex.map(render,idx): print('parça',i,flush=True)
N=len(P); X=0.1
D=[float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f"{A}pc3/u_{P[i]['id']}.mov"],capture_output=True,text=True).stdout) for i in range(N)]
fc=[];off=0;vp='0:v';ap='0:a';starts=[0.0]
for i in range(1,N):
    off+=D[i-1]-X; starts.append(off)
    fc.append(f"[{vp}][{i}:v]xfade=transition=fade:duration={X}:offset={off:.3f}[v{i}]"); fc.append(f"[{ap}][{i}:a]acrossfade=d={X}:c1=tri:c2=tri[a{i}]"); vp,ap=f'v{i}',f'a{i}'
cmd=['ffmpeg','-nostdin','-v','error','-y']
for i in range(N): cmd+=['-i',f"{A}pc3/u_{P[i]['id']}.mov"]
cmd+=['-filter_complex',';'.join(fc),'-map',f'[{vp}]','-map',f'[{ap}]','-c:v','libx264','-preset','fast','-crf','16','-c:a','pcm_s16le',A+'kaba.mov']
subprocess.run(cmd,check=True)
json.dump({'starts':starts,'durs':D},open(A+'timeline.json','w')); print('toplam',round(starts[-1]+D[-1],2))
