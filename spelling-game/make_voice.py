# สร้างเสียงอ่านทุกคำในเกม -> voice.json (mp3 เข้ารหัส base64)
# ต้องมี: pip install pythaitts onnxruntime pythainlp huggingface_hub numpy และ ffmpeg
# เสียง: MakHamTTS Paradee จาก PyThaiTTS (Apache-2.0)
# ใช้: python3 make_voice.py            หรือใส่ไฟล์ voice_picks.json (คำ -> ลำดับแบบ) เป็นอาร์กิวเมนต์เพื่อเลือกแบบเสียง
import base64, json, re, subprocess, sys
from pathlib import Path
import numpy as np
from pythaitts.pretrained.makham.paradee_tts import MakHamTTSParadee

here, SR = Path(__file__).parent, 24000
VARIANTS = [(speed, n) for speed in (.7, .85, 1) for n in (3, 2, 4)]  # ความเร็ว, ความยาวสระยาว
# คำที่ตัวแปลงเสียงอ่านผิด กำหนดเสียงเอง
FIX = {'นม': 'nom→', 'กบ': 'kop↓', 'นอม': 'nɔːm→', 'หอย': 'hɔːj↗', 'เดอ': 'dɤː→', 'ชอ': 'ʨʰɔː→', 'ยิ้': 'jiʔ↑'}
_tts = None

def words():
    page = (here / 'template.html').read_text(encoding='utf8')
    out = ['กอ', 'งอ', 'นอ', 'มอ', 'ยอ', 'วอ', 'ดอ', 'บอ']
    for w, b, d in re.findall(r'^(?:const W=`)?([ก-๙]+)\|([ก-๙]+)\|[a-z0-9-]+\|[a-z]*\|([ก-๙ ]*)', page, re.M):
        out += [w, b, *d.split()]
    return list(dict.fromkeys(out))

def phonemes(w):
    global _tts
    _tts = _tts or MakHamTTSParadee()
    p = FIX.get(w) or _tts._text_to_phonemes(w)
    if 'ː' not in p and 'ia' not in p and re.search('[aeiouɛɔɤɯ][→↓↑↗↘]$', p):
        p = p[:-1] + 'ʔ' + p[-1]  # สระสั้นไม่มีตัวสะกด
    return p

def clip(w, variant=0):
    p = phonemes(w)
    speed, n = VARIANTS[variant]
    v = _tts._vocab
    ids = [0, *[v[c] for c in p.replace('ː', 'ː' * n)], 0]
    a = np.asarray(_tts._session.run(None, {'input_ids': np.array([ids]), 'speed': np.array([speed], 'f')})[0][0], 'f')
    h = 120
    e = np.array([np.sqrt(np.mean(a[i:i + h] ** 2)) for i in range(0, len(a) - h, h)])
    e = np.convolve(e, np.ones(5) / 5, 'same')
    db = 20 * np.log10(e / e.max() + 1e-6)
    k = int(np.argmax(e))
    # ต้นคำ: ตัดเสียงซ่าก่อนพยัญชนะ (พยัญชนะที่มีลมต้องเก็บลมไว้)
    airy = 'ʰ' in p[:3] or p[0] in 'sfhʨ'
    s = max(0, int(np.argmax(db > (-26 if airy else -17))) - (5 if airy else 7))
    t = min(len(e), len(db) - int(np.argmax(db[::-1] > -30)) + 6)
    if p[-2] in 'ptkʔ':  # คำตาย: จบที่ช่วงปิดปาก ไม่มีลมระเบิดตามหลัง
        for i in range(k + 3, len(e) - 3):
            after = db[i:i + 24].max()
            if db[i] < -7 and db[i] <= db[i - 3:i + 4].min() + .01 and (after - db[i] > 2.5 or db[i] < -20):
                t = i + 1
                break
    a = a[s * h:t * h].copy()
    f, g = SR // 100, SR // 40
    a[:f] *= np.linspace(0, 1, f)
    a[-g:] *= np.linspace(1, 0, g)
    return a * (.8 / np.abs(a).max())

def mp3(a):
    a = np.concatenate([np.zeros(SR // 20, 'f'), a, np.zeros(SR // 7, 'f')])
    return subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '40k', '-map_metadata', '-1',
                           '-write_xing', '0', '-id3v2_version', '0', '-f', 'mp3', '-'], input=a.astype('<f4').tobytes(), capture_output=True, check=True).stdout

if __name__ == '__main__':
    picks = json.loads(Path(sys.argv[1]).read_text(encoding='utf8')) if len(sys.argv) > 1 else {}
    out = {w: base64.b64encode(mp3(clip(w, picks.get(w, 0)))).decode() for w in words()}
    (here / 'voice.json').write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding='utf8')
    print(len(out), 'เสียง', (here / 'voice.json').stat().st_size // 1024, 'KB')
