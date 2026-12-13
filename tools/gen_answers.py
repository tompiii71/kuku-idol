# answer clips a{v}.mp3 (traditional readings) for れんしゅう
import sys, os, subprocess, wave, numpy as np, pyopenjtalk
from pyopenjtalk import HTSEngine
VOICE, OUT = sys.argv[1], sys.argv[2]
U = {1:"いち",2:"に",3:"さん",4:"し",5:"ご",6:"ろく",7:"しち",8:"はち",9:"く"}
T = {1:"じゅう",2:"にじゅう",3:"さんじゅう",4:"しじゅう",5:"ごじゅう",6:"ろくじゅう",7:"しちじゅう",8:"はちじゅう",9:"きゅうじゅう"}
def read(v):
    if v == 100: return "ひゃく"
    t, u = divmod(v, 10)
    return (T[t] if t else "") + (U[u] if u else "")
def kata(s):
    return ''.join(chr(ord(c)+96) if 'ぁ'<=c<='ゖ' else c for c in s).replace('ュウ','ュー').replace('ョウ','ョー')
eng = HTSEngine(VOICE.encode())
vals = sorted({d*m for d in range(1,10) for m in range(1,11)})
for v in vals:
    eng.set_speed(0.95); eng.add_half_tone(3.0)
    x = eng.synthesize(pyopenjtalk.extract_fullcontext(kata(read(v)))); sr = eng.get_sampling_frequency(); eng.refresh(); eng.add_half_tone(-3.0)
    x = x/max(1,np.abs(x).max())*0.95; nz = np.where(np.abs(x)>0.02)[0]; x = x[max(0,nz[0]-100):nz[-1]+600]
    with wave.open('/tmp/_a.wav','wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x*32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/_a.wav','-af','highpass=f=120,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-14','-ar','24000','-ac','1','-b:a','48k',f'{OUT}/a{v}.mp3'],check=True)
print(len(vals))
