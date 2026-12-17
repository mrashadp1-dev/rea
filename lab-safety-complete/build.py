import json, subprocess, sys, numpy as np, soundfile as sf
sys.path.insert(0,'.')
from shots import SHOTS
vo=json.load(open('vo.json'))
FPS=30; LEAD=0.45; TAIL=0.75
CLIPDUR={}
def cdur(ref):
    if isinstance(ref,str) and not ref.startswith('ag_'): return 999.0
    if ref not in CLIPDUR:
        CLIPDUR[ref]=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'assets/clips/{ref}.mp4']))
    return CLIPDUR[ref]
tl=[]; t=0.0
for sid,sec,ref,st,label,text,narr in SHOTS:
    extra = 1.0 if label.startswith('PART') or sec in('open','close') else 0.0
    if sid=='c1': extra=2.5
    D=round((LEAD+vo[sid]+TAIL+extra)*FPS)/FPS
    s=max(0.0,min(st,cdur(ref)-D-0.1))
    if cdur(ref)-s<D: print('SLOWED',sid)
    tl.append(dict(id=sid,sec=sec,ref=ref,src=s,start=round(t,3),dur=D,vo=round(t+LEAD,3),vodur=vo[sid],label=label,text=text))
    t+=D
total=round(t,3); json.dump(tl,open('timeline.json','w'),indent=1); print('total',total)
# b-roll: trim, scale/crop, grade, concat
inp=[];fc=[]
for i,s in enumerate(tl):
    r=s['ref']; D=s['dur']
    if isinstance(r,str) and r.startswith('illus'):
        inp+=['-f','lavfi','-t',str(D+0.1),'-i','color=c=0x0b1118:s=1920x1080:r=30']
        fc.append(f"[{i}:v]setsar=1,trim=duration={D},setpts=PTS-STARTPTS[v{i}]")
    elif isinstance(r,str) and not r.startswith('ag_'):
        inp+=['-loop','1','-framerate',str(FPS),'-t',str(D+0.1),'-i',f"assets/clips/{r}.jpg"]
        w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height','-of','csv=p=0',f"assets/clips/{r}.jpg"]).decode().split(','))
        if h>w:  # portrait: blurred fill + slow push-in on the sharp photo
            fc.append(f"[{i}:v]split[b{i}][f{i}];[b{i}]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=40:2,eq=brightness=-0.18[bb{i}];"
                      f"[f{i}]scale=-2:'trunc(1080*(1+0.06*t/{D})/2)*2':eval=frame[ff{i}];[bb{i}][ff{i}]overlay=x='(W-w)/2':y='(H-h)/2':eval=frame,fps={FPS},setsar=1,eq=contrast=1.04:saturation=0.92,trim=duration={D},setpts=PTS-STARTPTS[v{i}]")
        else:   # landscape: slow push-in
            fc.append(f"[{i}:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,scale=3840:2160,"
                      f"zoompan=z='1+0.07*on/{round(D*FPS)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps={FPS},setsar=1,eq=contrast=1.04:saturation=0.92,trim=duration={D},setpts=PTS-STARTPTS[v{i}]")
    else:
        avail=cdur(r)-s['src']; slow=max(1.0,(D+0.1)/avail)
        inp+=['-ss',str(s['src']),'-i',f"assets/clips/{r}.mp4"]
        fc.append(f"[{i}:v]setpts={slow:.4f}*(PTS-STARTPTS),fps={FPS},scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,eq=contrast=1.04:saturation=0.92,trim=duration={D},setpts=PTS-STARTPTS[v{i}]")
fc.append(''.join(f'[v{i}]' for i in range(len(tl)))+f'concat=n={len(tl)}:v=1:a=0[out]')
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',';'.join(fc),'-map','[out]','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-g','15','-an','assets/broll.mp4'],check=True)
# music: soft documentary pad
sr=44100; n=int(sr*total); tt=np.arange(n)/sr; m=np.zeros(n)
chords=[[146.83,220,293.66,349.23],[116.54,174.61,233.08,293.66],[130.81,196,261.63,329.63],[110,164.81,220,277.18]]
seg=8.0
for k in range(int(total/seg)+1):
    a=int(k*seg*sr); b=min(n,int((k+1)*seg*sr)+sr)
    if a>=n: break
    x=tt[a:b]-k*seg; env=np.minimum(1,x/2.5)*np.minimum(1,np.maximum(0,(seg+1-x))/2.5)
    for f in chords[k%4]:
        m[a:b]+=env*(np.sin(2*np.pi*f*tt[a:b])+0.3*np.sin(2*np.pi*2*f*tt[a:b]))/4
# pulse
m+=0.15*np.sin(2*np.pi*73.42*tt)*(0.5+0.5*np.sin(2*np.pi*tt*0.5))**4
m*=np.minimum(1,tt/3)*np.minimum(1,(total-tt)/4); m=m/np.abs(m).max()*0.5
sf.write('assets/music.wav',np.stack([m,m],1).astype(np.float32),sr)
