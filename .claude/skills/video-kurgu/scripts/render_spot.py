import json,subprocess
S='/tmp/claude-0/-home-user-aysunbektas-com/7359fac8-e048-5336-a58c-069672dfdf3f/scratchpad'; SP=S+'/spot'
E=json.load(open(SP+'/events.json')); SR=S+'/raw/ScreenRecording.mp4'
def rnd(r): return f"format=yuva444p,geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='if(gt(abs(W/2-X),W/2-{r})*gt(abs(H/2-Y),H/2-{r}),if(lte(hypot({r}-(W/2-abs(W/2-X)),{r}-(H/2-abs(H/2-Y))),{r}),255,0),255)'"
cmd=['ffmpeg','-nostdin','-v','error','-y','-i',SP+'/kaba_rt.mov']
fc=[]; ins=1; base='0:v'
g8a,g8b=E['g8']; g14a,g14b=E['g14']
# G14: karartma
fc.append(f"[{base}]null[b0]")
base='b0'
# G8: arkada Aysun hafifçe görünür (karartılmış + bulanık)
fc.append(f"[{base}]split[gs][gd];[gd]trim=start={g8a}:end={g8b},setpts=PTS-STARTPTS,gblur=sigma=9,eq=brightness=-0.36:saturation=0.7,format=yuva420p,fade=in:st=0:d=0.35:alpha=1,fade=out:st={g8b-g8a-0.3}:d=0.3:alpha=1,setpts=PTS+{g8a}/TB[g8];[gs][g8]overlay=enable='between(t,{g8a},{g8b})':eof_action=pass[b1]")
base='b1'
k=2
for g in E['G']:
    a,b=g['a'],g['b']; C=a+0.45
    if g.get('full'):
        cmd+=['-ss',str(g['src']),'-t',str(b-a+0.5),'-i',SR]
        fc.append(f"[{ins}:v]fps=30,scale=1080:-2,crop=1080:1920:0:(ih-1920)/2,format=yuva420p,fade=in:st=0:d=0.25:alpha=1,fade=out:st={b-a-0.25}:d=0.25:alpha=1,setpts=PTS+{a}/TB[fu{k}];[{base}][fu{k}]overlay=enable='between(t,{a},{b})':eof_action=pass[b{k}]")
        base=f'b{k}'; ins+=1; k+=1; continue
    if 'vid' in g:
        cmd+=['-ss',str(g['vss']),'-t',str(b-a+0.5),'-i',g['vid']]
        chain=f"[{ins}:v]fps=30,{g['crop']},"+rnd(18)+",format=rgba"
    elif 'img' in g:
        cmd+=['-loop','1','-t',str(b-a+0.5),'-i',g['img']]
        chain=f"[{ins}:v]{g['crop']}"+(","+rnd(18) if g.get('card') else "")+",format=rgba"
    else:
        cmd+=['-ss',str(g['src']),'-t',str(b-a+0.5),'-i',SR]
        chain=f"[{ins}:v]fps=30,{g['crop']}"+("" if g.get('obj') else ","+rnd(18))+",format=rgba"
    ins+=1
    fc.append(f"{chain},fade=out:st={b-a-0.25}:d=0.25:alpha=1,setpts=PTS+{a}/TB,scale=w='{g['w']}*(0.9+0.1*min(1,max(0,(t-{C})/0.12)))':h=-1:eval=frame[im{k}];[{base}][im{k}]overlay=x='{g['cx']}-w/2':y='{g['cy']}-h/2':enable='between(t,{C},{b})':eof_action=pass[b{k}]")
    base=f'b{k}'
    # imleç
    cmd+=['-loop','1','-t','1.4','-i',S+'/click/cursor.png']
    TX=g['cx']+g['w']*0.22; TY=g['cy']-60
    fc.append(f"[{ins}:v]format=rgba,fade=out:st=1.0:d=0.25:alpha=1,setpts=PTS+{a}/TB,scale=w='iw*if(between(t,{C}-0.03,{C}+0.07),0.86,1)':h=-1:eval=frame[cu{k}];[{base}][cu{k}]overlay=x='{TX}+(1040-{TX})*pow(1-min(1,(t-{a})/0.38),3)-4':y='{TY}+(1880-{TY})*pow(1-min(1,(t-{a})/0.38),3)-4':enable='between(t,{a},{a+1.3})':eof_action=pass[c{k}]")
    base=f'c{k}'; ins+=1; k+=1
fc.append(f"[{base}]ass={SP}/final.ass:fontsdir={S}/fonts,format=yuv420p[v]")
tt=[float(v) for v in open(SP+"/keys_times.txt").read().split()]
th=[];last=-9
for t in tt:
    if t-last>=0.17: th.append(t); last=t
open(SP+"/keys_thin.txt","w").write(" ".join(f"{t:.3f}" for t in th))
subprocess.run(["python3",S+"/kb/place_clean.py",S+"/kb/lap.wav",SP+"/keys_thin.txt",SP+"/keys.wav","8"],check=True)
subprocess.run(["python3",S+"/scripts/sfx_mix.py",SP],check=True)
cmd+=["-i",SP+"/keys.wav","-i",SP+"/clicks.wav"]
fc.append(f"[0:a]highpass=f=80,afftdn=nr=6:nf=-55,equalizer=f=115:t=q:w=1.2:g=6,equalizer=f=400:t=q:w=1.2:g=-4,equalizer=f=3000:t=q:w=1.5:g=2.5,acrossover=split=160:order=4th[lo][hi];[lo]acompressor=threshold=-32dB:ratio=12:attack=0.3:release=40:knee=2[loc];[loc][hi]amix=inputs=2:normalize=0,acompressor=threshold=-24dB:ratio=4:attack=5:release=100:makeup=2.5,deesser=i=0.5,asoftclip=type=tanh:threshold=0.9[vo];[{ins}:a]volume=0.0,aformat=sample_rates=48000:channel_layouts=stereo[kb];[{ins+1}:a]volume=1.0,aformat=sample_rates=48000:channel_layouts=stereo[ck];[vo][kb][ck]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=8[a]")
cmd+=['-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-c:v','libx264','-preset','medium','-crf','18','-r','30','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',SP+'/spotify_wrapped_v1.mp4']
subprocess.run(cmd,check=True); print('ok')
