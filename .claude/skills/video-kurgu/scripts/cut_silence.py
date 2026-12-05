import sys, subprocess, re
src, wav, out = sys.argv[1], sys.argv[2], sys.argv[3]
dur = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src]))
log = subprocess.run(["ffmpeg","-i",wav,"-af","silencedetect=n=-36dB:d=0.4","-f","null","-"],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",log)]; en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",log)]
if len(en)<len(st): en.append(dur)
speech=[]; t=0.0
for a,b in zip(st,en):
    if a>t: speech.append([t,a])
    t=b
if t<dur: speech.append([t,dur])
PRE,POST=0.12,0.22
segs=[]
for a,b in speech:
    if b-a<0.35: continue
    a=max(0,a-PRE); b=min(dur,b+POST)
    if segs and a<=segs[-1][1]+0.05: segs[-1][1]=b
    else: segs.append([a,b])
print("segments:",[(round(a,2),round(b,2)) for a,b in segs], "total",round(sum(b-a for a,b in segs),2),"of",round(dur,2))
voice=("highpass=f=75,afftdn=nf=-28:tn=1,"
       "equalizer=f=160:t=q:w=1.0:g=3,equalizer=f=320:t=q:w=1.2:g=-2,"
       "equalizer=f=3500:t=q:w=1.0:g=3,equalizer=f=7500:t=q:w=2:g=-2,"
       "acompressor=threshold=-21dB:ratio=3:attack=8:release=120:makeup=2,"
       "loudnorm=I=-14:TP=-1.5:LRA=7")
fc=[]
for i,(a,b) in enumerate(segs):
    fc.append(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,fps=30[v{i}]")
    fc.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-0.03:.3f}:d=0.03[a{i}]")
n=len(segs)
fc.append("".join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[v][araw]")
fc.append(f"[araw]{voice}[a]")
subprocess.run(["ffmpeg","-v","error","-y","-i",src,"-filter_complex",";".join(fc),"-map","[v]","-map","[a]",
  "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",out],check=True)
print("ok",out)
