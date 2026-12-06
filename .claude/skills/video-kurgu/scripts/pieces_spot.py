import json,subprocess,sys
SP='/tmp/claude-0/-home-user-aysunbektas-com/7359fac8-e048-5336-a58c-069672dfdf3f/scratchpad/spot'
P=json.load(open(SP+'/pieces.json')); only=[int(x) for x in sys.argv[1:]]
G={'IMG_7180':-4.6,'IMG_7182':2.5,'IMG_7184':0.5,'IMG_7187':2.5}
COL="colorchannelmixer=rr=0.955:gg=0.995:bb=1.055,curves=all='0/0 0.2/0.23 0.5/0.57 0.8/0.86 1/1',eq=saturation=1.06,unsharp=5:5:0.45"
RADIO="highpass=f=550,highpass=f=550,lowpass=f=2900,lowpass=f=2900,equalizer=f=1300:t=q:w=0.8:g=9,acompressor=threshold=-26dB:ratio=8:attack=3:release=60,volume=6dB,asoftclip=type=hard:threshold=0.6,acrusher=bits=9:mix=0.25:mode=log,volume=-1dB"
Z={4: 1.08, 9: 1.08, 13: 1.1, 16: 1.08, 20: 1.08, 23: 1.08, 27: 1.08, 34: 1.08, 37: 1.08, 40: 1.08}
for i,(n,a,b,tag,gain,*sp) in enumerate(P):
    holes=sp[1] if len(sp)>1 else []
    z=Z.get(i,1.0)
    sp=sp[0] if sp else 1.0
    hl=sum(e-s for s,e in holes)
    if only and i not in only: continue
    d=round(round((b-a-hl)/sp*30)/30,4)
    sel=''.join(f'*not(between(t,{s-a:.3f},{e-a:.3f}))' for s,e in holes)
    vsel=f"select='1{sel}',setpts=N/FRAME_RATE/TB," if holes else ''
    asel=f"aselect='1{sel}',asetpts=N/SR/TB," if holes else ''
    base=f"volume={gain}dB,highpass=f=70"
    if False:
        # yalnızca "niye paylaşayım" radyo (yerel 0.00–0.82 sn)
        af=f"{base},asplit[d][r];[d]volume='1-clip((0.95-t)/0.12,0,1)':eval=frame[dd];[r]{RADIO},volume='clip((0.95-t)/0.12,0,1)':eval=frame[rr];[dd][rr]amix=inputs=2:normalize=0"
    elif tag=='radio': af=f"{base},{RADIO}"
    elif tag=='hook': af=f"{base},highpass=f=110,equalizer=f=250:t=q:w=1:g=-3,equalizer=f=3200:t=q:w=1.2:g=4,equalizer=f=6000:t=q:w=1:g=2,acompressor=threshold=-24dB:ratio=3:attack=5:release=80"
    elif tag=='radioQ':
        af=f"{base},asplit[d][r];[d]volume='clip((t-2.12)/0.12,0,1)':eval=frame[dd];[r]{RADIO},volume='1-clip((t-2.12)/0.12,0,1)':eval=frame[rr];[dd][rr]amix=inputs=2:normalize=0"
    elif tag=='end': af=f"{base},afade=t=out:st={d-0.3}:d=0.3,apad=pad_dur=0.8"
    elif tag=='radioA': af=f"{base},{RADIO},afade=t=out:st={d-0.07}:d=0.07,apad=pad_dur=0.3"
    else: af=base
    ES=0.08 if tag=='radioA' else (0.6 if tag=='end' else 0.0)
    af=f"[0:a]{asel}{af}"+(f",atempo={sp}" if sp!=1.0 else "")+f",aformat=sample_rates=48000:channel_layouts=stereo,apad,atrim=duration={round(d+ES,4)}[ao]"
    vf=f"[0:v]fps=30,{vsel}"+(f"setpts=PTS/{sp}," if sp!=1.0 else "")+(f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*0.35,scale=1080:1920," if z!=1.0 else "")+f"{COL},fps=30,setsar=1,format=yuv420p,trim=duration={d}"+(f",tpad=stop_mode=clone:stop_duration={ES}" if ES else "")+"[vo]"
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(a),'-t',str(round(b-a,4)+0.2),'-i',f'{SP}/px/{n}.mkv','-filter_complex',vf+';'+af,'-map','[vo]','-map','[ao]','-c:v','libx264','-preset','fast','-crf','16','-c:a','pcm_s16le',f'{SP}/pc2/{i:02d}.mov'],check=True)
N=len(P); X=0.1
D=[float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{SP}/pc2/{i:02d}.mov'],capture_output=True,text=True).stdout) for i in range(N)]
fc=[];off=0;vp='0:v';ap='0:a';starts=[0.0]
for i in range(1,N):
    off+=D[i-1]-X; starts.append(off)
    fc.append(f"[{vp}][{i}:v]xfade=transition=fade:duration={X}:offset={off:.3f}[v{i}]"); fc.append(f"[{ap}][{i}:a]acrossfade=d={X}:c1=tri:c2=tri[a{i}]"); vp,ap=f'v{i}',f'a{i}'
cmd=['ffmpeg','-nostdin','-v','error','-y']
for i in range(N): cmd+=['-i',f'{SP}/pc2/{i:02d}.mov']
cmd+=['-filter_complex',';'.join(fc),'-map',f'[{vp}]','-map',f'[{ap}]','-c:v','libx264','-preset','fast','-crf','16','-c:a','pcm_s16le',SP+'/kaba.mov']
subprocess.run(cmd,check=True)
json.dump({'starts':starts,'durs':D},open(SP+'/timeline.json','w')); print('toplam',round(starts[-1]+D[-1],2))
