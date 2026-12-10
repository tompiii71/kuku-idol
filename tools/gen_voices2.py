# Generates the idol voice clips (HTS voice "Mei" happy, CC BY 3.0) for 九九アイドル.
# usage: python3 gen_voices2.py <htsvoice> <outdir>
import sys, os, json, subprocess, wave, numpy as np, pyopenjtalk
from pyopenjtalk import HTSEngine

VOICE, OUT = sys.argv[1], sys.argv[2]
# traditional readings: question for d x m (m=1..9), and the answer reading
Q = {
 1: "いんいち いんに いんさん いんし いんご いんろく いんしち いんはち いんく",
 2: "にいち ににん にさん にし にご にろく にしち にはち にく",
 3: "さんいち さんに さざん さんし さんご さぶろく さんしち さんぱ さんく",
 4: "しいち しに しさん しし しご しろく ししち しは しく",
 5: "ごいち ごに ごさん ごし ごご ごろく ごしち ごは ごっく",
 6: "ろくいち ろくに ろくさん ろくし ろくご ろくろく ろくしち ろくは ろっく",
 7: "しちいち しちに しちさん しちし しちご しちろく しちしち しちは しちく",
 8: "はちいち はちに はちさん はちし はちご はちろく はちしち はっぱ はっく",
 9: "くいち くに くさん くし くご くろく くしち くは くく",
 10: "じゅういち じゅうに じゅうさん じゅうし じゅうご じゅうろく じゅうしち じゅうはち じゅうく",
}
DAN = "いち に さん よん ご ろく なな はち きゅう じゅう".split()
EXTRA = {"seikai": "せいかい！", "sugoi": "すごーい！", "ikuyo": "いくよー！", "again": "もういっかい！",
         "clear": "クリア！", "zenbu": "ぜんぶの だん！", "ganbare": "いっしょに がんばろうね！",
         "live1": "さいこうの ライブだったね！", "live2": "みんな ありがとー！", "live3": "こえ ちゃんと とどいたよ！", "live4": "きょうも きらきら できたね！", "live5": "また あいに きてね！"}

def kata(s):
    k = ''.join(chr(ord(c) + 96) if 'ぁ' <= c <= 'ゖ' else c for c in s)
    return k.replace('ュウ', 'ュー').replace('ョウ', 'ョー').replace('イッカイ', 'イッカイ')

eng = HTSEngine(VOICE.encode())
def synth(text, speed, tone):
    labels = pyopenjtalk.extract_fullcontext(kata(text))
    eng.set_speed(speed); eng.add_half_tone(tone)
    x = eng.synthesize(labels); eng.refresh()
    eng.add_half_tone(-tone)
    return x, eng.get_sampling_frequency()

jobs = {}
for d, s in Q.items():
    for m, q in enumerate(s.split(), 1):
        jobs[f"q{d}_{m}"] = (q, 0.9)
for i, n in enumerate(DAN, 1):
    jobs[f"q{i}_10"] = (n + " かける じゅう", 0.95)
for i, n in enumerate(DAN, 1):
    jobs[f"d{i}"] = (n + "の だん！", 1.0)
for k, t in EXTRA.items():
    jobs[k] = (t, 1.0)

os.makedirs(OUT, exist_ok=True)
for key, (text, speed) in jobs.items():
    x, sr = synth(text, speed, 3.0)
    x = x / max(1, np.abs(x).max()) * 0.95
    nz = np.where(np.abs(x) > 0.02)[0]; x = x[max(0, nz[0] - 100):nz[-1] + 600]
    with wave.open('/tmp/_c.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/_c.wav', '-af',
                    'highpass=f=120,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-14',
                    '-ar', '24000', '-ac', '1', '-b:a', '48k', f'{OUT}/{key}.mp3'], check=True)
json.dump({"q": {d: s.split() for d, s in Q.items()}}, open(f'{OUT}/../readings.json', 'w'), ensure_ascii=False)
print(len(jobs), "clips")
