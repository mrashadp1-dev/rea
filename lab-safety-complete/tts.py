import json, sys, numpy as np, soundfile as sf
sys.path.insert(0,'.')
from shots import SHOTS
from kokoro_onnx import Kokoro
M='/tmp/claude-0/s/161672067965/scratchpad/tts/'
k=Kokoro(M+'kokoro.onnx', M+'voices.bin')
out={}
for sid,*_,text in SHOTS:
    a,sr=k.create(text, voice='bm_george', speed=0.95, lang='en-gb')
    nz=np.where(np.abs(a)>0.01)[0]; a=a[max(nz[0]-200,0):nz[-1]+800]
    sf.write(f'assets/vo/{sid}.wav', a, sr)
    out[sid]=round(len(a)/sr,3); print(sid,out[sid])
json.dump(out, open('vo.json','w'), indent=1)
