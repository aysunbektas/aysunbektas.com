import numpy as np, wave, sys
S=sys.argv[1]; T0=23.6; DUR=5.2
words=[(24.02,25.02,"instagram"),(25.02,25.68,"hikâyenizde"),(25.68,25.98,"spotify"),(25.98,26.54,"reklamını"),(26.54,26.98,"paylaşır"),(26.98,27.32,"mıydınız?")]
breaks={1:"\\N",3:"\\N"}  # after word index -> line break, else space
# per-char times
events=[]; text=""; keys=[]
for i,(a,b,w) in enumerate(words):
    a-=T0; b-=T0; n=len(w)
    for j,c in enumerate(w):
        t=a+(b-a)*j/n*0.95; text+=c; events.append((t,text)); keys.append(t)
    if i<len(words)-1:
        t=b-0.02; text+=breaks.get(i," "); events.append((t,text)); keys.append(t)
def ts(t):
    t=max(t,0); h=int(t//3600); m=int(t%3600//60); s=t%60; return f"{h}:{m:02d}:{s:05.2f}"
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Type,IBM Plex Mono Medium,64,&H002A5DE8,&H002A5DE8,&H00000000,&HA0000000,0,0,0,0,100,100,0,0,1,0,2,7,90,90,300,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
lines=[]
first=keys[0]
# blinking cursor before typing
t=0.0; on=True
while t<first:
    e=min(t+0.4,first)
    if on: lines.append((t,e,"_"))
    t=e; on=not on
for k,(t,s) in enumerate(events):
    e=events[k+1][0] if k+1<len(events) else t+0.3
    lines.append((t,e,s+"_"))
t=events[-1][0]+0.3; on=False
while t<DUR:
    e=min(t+0.45,DUR); lines.append((t,e,text+("_" if on else ""))); t=e; on=not on
with open(f"{S}/out/intro.ass","w") as f:
    f.write(hdr)
    for a,b,s in lines:
        if b>a: f.write(f"Dialogue: 0,{ts(a)},{ts(b)},Type,,0,0,0,,{{\\pos(90,300)}}{s}\n")
# keyboard synth
sr=48000; out=np.zeros(int(sr*DUR)); rng=np.random.default_rng(7)
def click(amp):
    n=int(sr*0.06); t=np.arange(n)/sr
    noise=rng.standard_normal(n)
    # sharp top click: highpassed noise burst
    hp=np.diff(noise,prepend=0)*np.exp(-t/0.0025)
    # plastic body: damped resonances
    f1=rng.uniform(1800,2600); f2=rng.uniform(320,520)
    body=0.5*np.sin(2*np.pi*f1*t)*np.exp(-t/0.006)+0.8*np.sin(2*np.pi*f2*t)*np.exp(-t/0.012)
    thud=0.4*noise*np.exp(-t/0.008)
    s=hp*0.6+body+thud
    return amp*s/np.abs(s).max()
for t in keys:
    t+=rng.uniform(-0.01,0.01); i=int(t*sr)
    c=click(rng.uniform(0.5,0.8)); out[i:i+len(c)]+=c[:len(out)-i]
    r=int((t+rng.uniform(0.06,0.09))*sr)  # key release, quieter
    c2=click(rng.uniform(0.12,0.2)); out[r:r+len(c2)]+=c2[:max(0,len(out)-r)]
# small room
ir=np.zeros(int(sr*0.08)); ir[0]=1
for d,g in [(0.011,0.25),(0.019,0.18),(0.031,0.12),(0.047,0.07)]: ir[int(d*sr)]=g
out=np.convolve(out,ir)[:len(out)]
out=out/np.abs(out).max()*0.9
w=wave.open(f"{S}/out/keys.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
print(len(keys),"keys")
