import sys,subprocess
sys.argv=['parts.py','out/FULL_v19.mp4','vo/outro1.wav','vo/intro2.wav']
src=open('/tmp/claude-0/s/797914534803/scratchpad/ai/code/parts.py').read().split("if __name__=='__main__':")[0]
exec(src)
voice_card('intro2f',V_IN2,2,P1_END)
run(['ffmpeg','-v','error','-y','-i','am/close_m_fix.wav','-af','adelay=450|450,apad=whole_dur=14.33','-ar','48000','-ac','2','closing/close_voice.wav'])
T0,T1=93.914,183.64; F0,F1=189.945,191.17
run(['ffmpeg','-v','error','-y','-ss',str(T0),'-t',str(round(T1-T0,3)),'-i','out/FULL_v19.mp4','-i','closing/gfx.mp4','-i','closing/close_voice.wav',
 '-ss',str(F0),'-t',str(round(F1-F0,3)),'-i','kaba_rt.mov','-ss',str(F0),'-t',str(round(F1-F0,3)),'-i','out/FULL_v19.mp4',
 '-loop','1','-t',str(round(F1-F0+0.6,3)),'-i','closing/onemli.png','-filter_complex',
 f"[0:v]setpts=PTS-STARTPTS,fps=30,format=yuv420p[v0];[0:a]asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.02,afade=t=out:st={round(T1-T0-0.05,3)}:d=0.05[a0];"
 "[1:v]setpts=PTS-STARTPTS,fps=30,format=yuv420p[v1];[2:a]asetpts=PTS-STARTPTS[a1];"
 "[3:v]setpts=PTS-STARTPTS,fps=30,scale=1080:1920,tpad=stop_mode=clone:stop_duration=0.6[f];[5:v]format=rgba,fade=in:st=0.03:d=0.12:alpha=1[t];[f][t]overlay=0:0:shortest=1,format=yuv420p[v2];"
 "[4:a]asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.015,apad=pad_dur=0.6[a2];[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a]",
 '-map','[v]','-map','[a]','-c:v','libx264','-crf','14','-preset','medium','-r','30','-c:a','aac','-b:a','192k','-ar','48000','parts/s2_new.mp4'])
run(['ffmpeg','-v','error','-y','-i','parts/intro2f.mp4','-i','parts/s2_new.mp4','-filter_complex',
 '[0:v]fps=30,format=yuv420p,setsar=1[a];[1:v]fps=30,format=yuv420p,setsar=1[b];[0:a]aresample=48000[x];[1:a]aresample=48000[y];[a][x][b][y]concat=n=2:v=1:a=1[v][au]',
 '-map','[v]','-map','[au]','-c:v','libx264','-preset','slow','-crf','14','-maxrate','18M','-bufsize','36M','-c:a','aac','-b:a','192k','-movflags','+faststart','out/Video03_Part2_v15_pre.mp4'])
print('P2DONE')
# Aysun: "ses daha tok olmalı" → tüm Part 2 (kart + gövde + kapanış) aynı tok EQ, iki geçişli loudnorm
import json as _j,re as _re
TOK=open('code/tok2.txt').read().strip()
m=subprocess.run(['ffmpeg','-hide_banner','-i','out/Video03_Part2_v15_pre.mp4','-af',TOK+',loudnorm=I=-14:TP=-1.5:LRA=8:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
J=_j.loads(m[m.rindex('{'):m.rindex('}')+1])
LN=f"loudnorm=I=-14:TP=-1.5:LRA=8:measured_I={J['input_i']}:measured_TP={J['input_tp']}:measured_LRA={J['input_lra']}:measured_thresh={J['input_thresh']}:offset={J['target_offset']}:linear=true"
run(['ffmpeg','-v','error','-y','-i','out/Video03_Part2_v15_pre.mp4','-c:v','copy','-af',TOK+','+LN+',alimiter=limit=0.79:attack=1:release=50:level=false,aresample=48000','-c:a','aac','-b:a','192k','-movflags','+faststart','out/Video03_Part2_v15.mp4'])
print('V8DONE')
