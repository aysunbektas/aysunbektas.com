import json,sys,numpy as np,soundfile as sf
SP=sys.argv[1]; D='/tmp/claude-0/-home-user-aysunbektas-com/7359fac8-e048-5336-a58c-069672dfdf3f/scratchpad/sfx/'
E=json.load(open(SP+'/events.json')); sr=48000
VOL={'click':0.55,'pop':0.22,'whoosh':0.28,'msg':0.3,'shutter':0.28}
out=np.zeros(int((E['TOT']+2)*sr))
for k,t in E['SFX']:
    x,r=sf.read(D+k+'.wav')
    if x.ndim>1: x=x.mean(1)
    if r!=sr: x=np.interp(np.arange(0,len(x),r/sr),np.arange(len(x)),x)
    x=x/np.abs(x).max()*VOL[k]; i=int(max(0,t)*sr); out[i:i+len(x)]+=x[:len(out)-i]
sf.write(SP+'/clicks.wav',out,sr); print(len(E['SFX']),'efekt')
