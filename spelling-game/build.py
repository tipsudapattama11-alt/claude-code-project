# ใส่ภาพจาก icons.json (Fluent Emoji โดย Microsoft, MIT) และเสียงจาก voice.json (เสียงที่ครูอัด: คำ -> mp3/wav แบบ base64) ลงใน template.html -> index.html
import json, re
from pathlib import Path

here = Path(__file__).parent
icons = json.loads((here / 'icons.json').read_text(encoding='utf8'))
page = (here / 'template.html').read_text(encoding='utf8')
names = sorted(set(re.findall(r'^(?:const W=`)?[ก-๙]+\|[ก-๙]+\|([a-z0-9-]+)\|', page, re.M)))
voice = json.loads((here / 'voice.json').read_text(encoding='utf8'))
page = page.replace('/*VOICE*/', json.dumps(voice, ensure_ascii=False))
(here / 'index.html').write_text(page.replace('/*ICONS*/', json.dumps({n: icons[n] for n in names})), encoding='utf8')
print(f'สร้าง index.html แล้ว ({len(names)} ภาพ)')
