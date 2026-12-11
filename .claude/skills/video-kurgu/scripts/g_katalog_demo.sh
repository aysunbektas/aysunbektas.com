#!/bin/bash
# G1–G15 demo: her efekt Aysun'un klibi + Wrapped kaydıyla, köşede efekt etiketi
set -e
ONLY="${ONLY:-}"
S=/tmp/claude-0/-home-user-aysunbektas-com/7359fac8-e048-5336-a58c-069672dfdf3f/scratchpad
cd $S/gcat
V=$S/out/kesilmis/IMG_7183_kesilmis.mp4; SR=$S/raw/ScreenRecording.mp4
WR="crop=1320:2200:0:330"
FB=/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf
FX=/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf
D=2.6
rnd(){ echo "format=yuva444p,geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='if(gt(abs(W/2-X),W/2-$1)*gt(abs(H/2-Y),H/2-$1),if(lte(hypot($1-(W/2-abs(W/2-X)),$1-(H/2-abs(H/2-Y))),$1),255,0),255)'"; }
lab(){ echo "drawbox=x=40:y=60:w=$2:h=74:color=black@0.55:t=fill,drawtext=fontfile=$S/fonts/PlexMono-TR.ttf:text='$1':fontsize=40:fontcolor=white:x=62:y=80"; }
enc="-c:v libx264 -crf 19 -pix_fmt yuv420p -r 30 -c:a pcm_s16le -ar 48000 -ac 2 -shortest"
A="[0:a]volume=1[a]"
# G1 Arkamda
ffmpeg -v error -y -t $D -i $V -ss 100.8 -t $D -i $SR -framerate 30 -i $S/matte/mk/%04d.png -filter_complex "[1:v]$WR,scale=600:-2,$(rnd 22),fade=in:st=0.1:d=0.3:alpha=1[w];[0:v][w]overlay=x=240:y=150[bg];[2:v]scale=1080:1920,format=gray,tmix=frames=3,gblur=sigma=2[m];[0:v][m]alphamerge[fg];[bg][fg]overlay=0:0,$(lab 'G1 · arkamda' 360)[v];$A" -map "[v]" -map "[a]" $enc g01.mov
# G2 Yanımda
ffmpeg -v error -y -ss 3.0 -t $D -i $V -ss 109 -t $D -i $SR -filter_complex "[1:v]$WR,scale=330:-2,$(rnd 16),fade=in:st=0.05:d=0.25:alpha=1[w];[0:v][w]overlay=x=700:y=230,$(lab 'G2 · yanımda' 360)[v];$A" -map "[v]" -map "[a]" $enc g02.mov
# G3 Önümde
ffmpeg -v error -y -ss 5.6 -t $D -i $V -ss 84 -t $D -i $SR -filter_complex "[1:v]$WR,scale=470:-2,crop=470:560:0:60,$(rnd 18),fade=in:st=0.1:d=0.3:alpha=1[w];[0:v][w]overlay=x=(W-w)/2:y=1190,$(lab 'G3 · önümde' 340)[v];$A" -map "[v]" -map "[a]" $enc g03.mov
# G4 Slayt kutu (3 görsel sırayla)
ffmpeg -v error -y -ss 9.1 -t $D -i $V -ss 16 -t 0.9 -i $SR -ss 30 -t 0.9 -i $SR -ss 116 -t 0.9 -i $SR -filter_complex "[1:v]$WR,scale=470:-2,crop=470:560:0:200,setpts=PTS-STARTPTS[x1];[2:v]$WR,scale=470:-2,crop=470:560:0:150,setpts=PTS-STARTPTS[x2];[3:v]$WR,scale=470:-2,crop=470:560:0:250,setpts=PTS-STARTPTS[x3];[x1][x2][x3]concat=n=3,$(rnd 18),fade=in:st=0:d=0.25:alpha=1[w];[0:v][w]overlay=x=(W-w)/2:y=1190,$(lab 'G4 · slayt kutu' 400)[v];$A" -map "[v]" -map "[a]" $enc g04.mov
# G5 Alt bant (+ soru işareti)
ffmpeg -v error -y -ss 0.3 -t $D -i $V -ss 109 -t $D -i $SR -filter_complex "[1:v]$WR,scale=1080:-2,crop=1080:560:0:330,format=rgba,fade=in:st=0.05:d=0.25:alpha=1[w];[0:v][w]overlay=x=0:y=1260,drawtext=fontfile=$FX:text='?':fontsize=230:fontcolor=white:x=(w-tw)/2:y=1380:enable='gt(t,0.6)':shadowcolor=black@0.5:shadowx=4:shadowy=4,$(lab 'G5 · alt bant' 360)[v];$A" -map "[v]" -map "[a]" $enc g05.mov
# G6 Sinema bandı
ffmpeg -v error -y -ss 3.0 -t $D -i $V -ss 124 -t $D -i $SR -filter_complex "[0:v]crop=1080:960:0:420[top];[1:v]$WR,scale=1080:-2,crop=1080:600:0:150[c];color=black:s=1080x960:d=$D[bk];[bk][c]overlay=0:240:shortest=1,drawtext=fontfile=$FB:text='359 dakika erol evgin':fontsize=54:fontcolor=white:x=(w-tw)/2:y=120[bot];[top][bot]vstack,$(lab 'G6 · sinema bandı' 440)[v];$A" -map "[v]" -map "[a]" $enc g06.mov
# G7 Tam ekran
ffmpeg -v error -y -ss 5.6 -t $D -i $V -ss 29 -t $D -i $SR -filter_complex "[1:v]scale=1080:-2,crop=1080:1920:0:(ih-1920)/2,$(lab 'G7 · tam ekran' 380)[v];$A" -map "[v]" -map "[a]" $enc g07.mov
# G8 Tam ekran + alıntı
ffmpeg -v error -y -ss 9.1 -t $D -i $V -ss 96 -t $D -i $SR -filter_complex "[1:v]scale=1080:-2,crop=1080:1920:0:(ih-1920)/2,eq=brightness=-0.25:saturation=0.6,drawtext=fontfile=$FX:text='reklamını':fontsize=120:fontcolor=white:x=(w-tw)/2:y=780:alpha='min(1,t/0.3)',drawtext=fontfile=$FX:text='biz yapıyoruz.':fontsize=120:fontcolor=0xE85D2A:x=(w-tw)/2:y=910:alpha='min(1,max(0,(t-0.5)/0.3))',$(lab 'G8 · tam ekran + alıntı (tasarım)' 560)[v];$A" -map "[v]" -map "[a]" $enc g08.mov
# G9 Galeri duvarı (mor zemin + krem çerçeveli görseller sırayla)
ffmpeg -v error -y -ss 0.3 -t $D -i $V -ss 80 -t 0.9 -i $SR -ss 36 -t 0.9 -i $SR -ss 116 -t 0.9 -i $SR -filter_complex "color=0x4B1B35:s=1080x1920:d=$D,noise=alls=8:allf=t[bg];[1:v]$WR,scale=600:-2,crop=600:760:0:120,setpts=PTS-STARTPTS[x1];[2:v]$WR,scale=600:-2,crop=600:760:0:150,setpts=PTS-STARTPTS[x2];[3:v]$WR,scale=600:-2,crop=600:760:0:150,setpts=PTS-STARTPTS[x3];[x1][x2][x3]concat=n=3,pad=640:800:20:20:0xF5EFE6[w];[bg][w]overlay=(W-w)/2:(H-h)/2-60:shortest=1,$(lab 'G9 · galeri duvarı (tasarım)' 480)[v];$A" -map "[v]" -map "[a]" $enc g09.mov
# G10 Kesik obje (Wrapped dürbünü, koyu zemin silinir)
ffmpeg -v error -y -ss 3.0 -t $D -i $V -ss 17 -t $D -i $SR -filter_complex "[1:v]crop=900:800:210:900,colorkey=0x101010:0.22:0.12,scale=520:-2,fade=in:st=0.1:d=0.3:alpha=1[w];[0:v][w]overlay=x=(W-w)/2:y=1180,$(lab 'G10 · kesik obje' 420)[v];$A" -map "[v]" -map "[a]" $enc g10.mov
# G11 Dörtlü şerit
ffmpeg -v error -y -ss 5.6 -t $D -i $V -ss 12 -t $D -i $SR -ss 16 -t $D -i $SR -ss 30 -t $D -i $SR -ss 84 -t $D -i $SR -filter_complex "[1:v]$WR,scale=240:-2,crop=240:320:0:60,$(rnd 12)[a1];[2:v]$WR,scale=240:-2,crop=240:320:0:60,$(rnd 12)[a2];[3:v]$WR,scale=240:-2,crop=240:320:0:60,$(rnd 12)[a3];[4:v]$WR,scale=240:-2,crop=240:320:0:60,$(rnd 12)[a4];[0:v]drawbox=x=0:y=1180:w=1080:h=400:color=0xF5EFE6@0.92:t=fill[b];[b][a1]overlay=20:1220:enable='gt(t,0.1)'[b1];[b1][a2]overlay=285:1220:enable='gt(t,0.5)'[b2];[b2][a3]overlay=550:1220:enable='gt(t,0.9)'[b3];[b3][a4]overlay=815:1220:enable='gt(t,1.3)',$(lab 'G11 · dörtlü şerit' 440)[v];$A" -map "[v]" -map "[a]" $enc g11.mov
# G12 Alıntı kartı
ffmpeg -v error -y -ss 9.1 -t $D -i $V -ss 124 -t $D -i $SR -filter_complex "[1:v]$WR,scale=1080:-2,crop=1080:560:0:600,eq=brightness=-0.22[w];[0:v][w]overlay=0:1290,drawtext=fontfile=$FX:text='“':fontsize=170:fontcolor=0xE85D2A:x=70:y=1300,drawtext=fontfile=$FX:text='bizi en iyi tanıyan':fontsize=72:fontcolor=white:x=80:y=1450,drawtext=fontfile=$FX:text='uygulama spotify.':fontsize=72:fontcolor=white:x=80:y=1535,$(lab 'G12 · alıntı kartı (tasarım)' 460)[v];$A" -map "[v]" -map "[a]" $enc g12.mov
# G13 Kavram başlığı
ffmpeg -v error -y -ss 0.3 -t $D -i $V -filter_complex "[0:v]drawtext=fontfile=$FX:text='kişiselleştirme':fontsize=140:fontcolor=0xE85D2A:x=(w-tw)/2:y=1260:alpha='min(1,max(0,(t-0.2)/0.25))':shadowcolor=black@0.45:shadowx=5:shadowy=6,$(lab 'G13 · kavram başlığı (tasarım)' 520)[v];$A" -map "[v]" -map "[a]" $enc g13.mov
# G14 Karartma + tek kelime
ffmpeg -v error -y -ss 3.0 -t $D -i $V -filter_complex "[0:v]split[p][q];[q]gblur=sigma=6,eq=brightness=-0.35,format=rgba,fade=in:st=0:d=0.5:alpha=1[dk];[p][dk]overlay,drawtext=fontfile=$FX:text='veri':fontsize=220:fontcolor=0xE85D2A:x=(w-tw)/2:y=(h-th)/2:alpha='min(1,max(0,(t-0.5)/0.3))',$(lab 'G14 · karartma + tek kelime (tasarım)' 640)[v];$A" -map "[v]" -map "[a]" $enc g14.mov
# G15 Işık geçişi (Aysun → tam ekran görsel)
ffmpeg -v error -y -ss 5.6 -t $D -i $V -ss 48 -t $D -i $SR -filter_complex "[1:v]scale=1080:-2,crop=1080:1920:0:(ih-1920)/2,fps=30,settb=AVTB,setsar=1,format=yuv420p[f];[0:v]fps=30,settb=AVTB,setsar=1,format=yuv420p[o];[o][f]xfade=transition=fade:duration=0.3:offset=1.1,eq=brightness='0.55*exp(-pow((t-1.25)/0.18,2))':gamma_r='1+0.5*exp(-pow((t-1.25)/0.2,2))':eval=frame,$(lab 'G15 · ışık geçişi' 420)[v];$A" -map "[v]" -map "[a]" $enc g15.mov
ls g*.mov | wc -l
