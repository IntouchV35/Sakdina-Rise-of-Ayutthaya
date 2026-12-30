import json,subprocess,sys
D='/home/claude/work/film/';TL=json.load(open(D+'tl.json'));F=30
inp=['-loop','1','-framerate','30','-t',str(TL['logo']),'-i',D+'logo.png'];fc=[f"[0:v]fps=30,format=yuv420p,trim=end_frame={round(TL['logo']*F)},setpts=PTS-STARTPTS,fade=in:0:18,fade=out:{round(TL['logo']*F)-14}:14,setsar=1[v0]"]
t=TL['logo'];at={};n=1;names=['[v0]']
for k,d in TL['scenes']:
    at[k]=t;nf=round((t+d)*F)-round(t*F);t+=d;inp+=['-i',D+k+'.mp4'];x=''
    if k=='palace':x=',fade=in:0:10'
    if k in('run','duel1'):x=',fade=in:0:4:color=white'
    fc.append(f"[{n}:v]fps=30,trim=end_frame={nf},setpts=PTS-STARTPTS{x},setsar=1,format=yuv420p[v{n}]");names.append(f'[v{n}]');n+=1
E=TL['end'];ne=round((t+E)*F)-round(t*F);inp+=['-loop','1','-framerate','30','-t',str(E),'-i',D+'endcard.png'];fc.append(f"[{n}:v]fps=30,trim=end_frame={ne},setpts=PTS-STARTPTS,fade=in:0:8:color=white,fade=out:{ne-24}:24,setsar=1,format=yuv420p[v{n}]");names.append(f'[v{n}]');n+=1
fc.append(''.join(names)+f'concat=n={len(names)}:v=1:a=0[b0]');cur='b0'
for i,(o,k,off,du) in enumerate(TL['caps']):
    s=at[k]+off;inp+=['-loop','1','-framerate','30','-t',str(du),'-i',D+f'o_{o}.png'];fc.append(f"[{n}:v]format=rgba,fade=in:st=0:d=0.25:alpha=1,fade=out:st={du-.35}:d=0.35:alpha=1,setpts=PTS-STARTPTS+{s}/TB[c{i}]");fc.append(f"[{cur}][c{i}]overlay=eof_action=pass:enable='between(t,{s},{s+du})'[b{i+1}]");cur=f'b{i+1}';n+=1
inp+=['-f','s16le','-ar','48000','-ac','2','-i',D+'mix.raw']
subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',';'.join(fc),'-map',f'[{cur}]','-map',f'{n}:a','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',D+'trailer.tmp.mp4'],check=True)
import os;os.rename(D+'trailer.tmp.mp4',D+'Sakdina Rise of Ayutthaya Trailer.mp4');print(t+E)
