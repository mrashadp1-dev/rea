import json, sys, numpy as np, soundfile as sf
sys.path.insert(0, '.')
from script import SCENES
from kokoro_onnx import Kokoro
M='/tmp/claude-0/s/161672067965/scratchpad/tts/'
k=Kokoro(M+'kokoro.onnx', M+'voices.bin')
GAP=0.28
out={}
for sid,_,phrases in SCENES:
    parts=[];t=0.0;starts=[]
    for p in phrases:
        a,sr=k.create(p, voice='af_heart', speed=0.98, lang='en-us')
        # trim leading/trailing silence
        nz=np.where(np.abs(a)>0.01)[0]; a=a[max(nz[0]-200,0):nz[-1]+800]
        starts.append(round(t,3)); parts.append(a); t+=len(a)/sr
        parts.append(np.zeros(int(GAP*sr),dtype=a.dtype)); t+=GAP
    audio=np.concatenate(parts[:-1]); dur=len(audio)/sr
    sf.write(f'assets/vo/{sid}.wav', audio, sr)
    out[sid]={'starts':starts,'dur':round(dur,3)}
    print(sid, round(dur,2), starts)
json.dump(out, open('timings.json','w'), indent=1)
