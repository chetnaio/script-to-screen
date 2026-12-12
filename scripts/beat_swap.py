#!/usr/bin/env python3
"""Lay AI clips (e.g. Seedance device shots) as rounded cards over windows of a reel track.

beat_swap.py BG.mp4 OUT.mp4 --clip clip.mp4:START:DUR:CROPY [--clip ...]
BG is the reel rendered with those shots removed (background + captions only).
Each clip is slowed to fill DUR, cropped to the card ratio from CROPY, and rises in over 0.22 s.
"""
import argparse, subprocess, json, tempfile, os
from PIL import Image, ImageDraw, ImageFilter
ap=argparse.ArgumentParser();ap.add_argument('bg');ap.add_argument('out');ap.add_argument('--clip',action='append',required=True)
ap.add_argument('--w',type=int,default=960);ap.add_argument('--h',type=int,default=1400);ap.add_argument('--top',type=int,default=70);ap.add_argument('--radius',type=int,default=40)
a=ap.parse_args();W,H,R=a.w,a.h,a.radius
tmp=tempfile.mkdtemp()
m=Image.new('L',(W,H),0);ImageDraw.Draw(m).rounded_rectangle((0,0,W-1,H-1),R,fill=255);m.save(f'{tmp}/mask.png')
s=Image.new('RGBA',(W+120,H+120),(0,0,0,0));ImageDraw.Draw(s).rounded_rectangle((60,80,60+W,80+H),R,fill=(27,20,14,70));s.filter(ImageFilter.GaussianBlur(24)).save(f'{tmp}/shadow.png')
def probe(p):
  o=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height:format=duration','-of','json',p]))
  return o['streams'][0]['width'],o['streams'][0]['height'],float(o['format']['duration'])
ins=['-i',a.bg,'-loop','1','-i',f'{tmp}/mask.png','-loop','1','-i',f'{tmp}/shadow.png'];fc=[];n=len(a.clip)
fc.append(f'[1:v]format=gray,split={n}'+''.join(f'[mk{i}]' for i in range(n)))
fc.append(f'[2:v]format=rgba,split={n}'+''.join(f'[sh{i}]' for i in range(n)))
last='0:v';x=(1080-(W+120))//2;y0=a.top-80
for i,c in enumerate(a.clip):
  p,st,du,cy=c.rsplit(':',3);st,du,cy=float(st),float(du),int(cy);cw,ch,cd=probe(p);ins+=['-i',p];k=3+i
  hh=round(cw*H/W);f=du/cd
  fc.append(f'[{k}:v]setpts={f:.4f}*(PTS-STARTPTS),fps=30,crop={cw}:{hh}:0:{cy},scale={W}:{H}:flags=lanczos,format=rgba[c{i}];[c{i}][mk{i}]alphamerge,trim=duration={du}[ca{i}]')
  fc.append(f'[sh{i}]trim=duration={du}[st{i}];[st{i}][ca{i}]overlay=60:60:shortest=1,fade=t=in:st=0:d=0.18:alpha=1,setpts=PTS+{st}/TB[card{i}]')
  fc.append(f"[{last}][card{i}]overlay={x}:'{y0}+if(lt(t-{st},0.22),(0.22-(t-{st}))*500,0)':enable='between(t,{st},{st+du})':eof_action=pass[o{i}]");last=f'o{i}'
fc.append(f'[{last}]format=yuv420p[v]')
t=a.out+'.tmp.mp4'
subprocess.check_call(['ffmpeg','-nostdin','-y','-loglevel','error','-stats_period','10',*ins,'-filter_complex',';'.join(fc),'-map','[v]','-c:v','libx264','-preset','veryfast','-crf','18','-an',t]);os.replace(t,a.out)
