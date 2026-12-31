# คาเฟ่ตัวสะกด

เกมฝึกอ่านและสะกดคำไทยที่มีตัวสะกด 8 มาตรา

- `template.html` ตัวเกม รายการคำ และภาพวาดฉาก
- `icons.json` ภาพประกอบคำ (Fluent Emoji โดย Microsoft, MIT)
- `voice.json` เสียงอ่านทุกคำ สร้างด้วย `make_voice.py voice_picks.json` (MakHamTTS จาก PyThaiTTS, Apache-2.0)
- `build.py` รวมไฟล์ข้างบนเป็น `index.html`

สร้างเกม: `python3 build.py` แล้วเปิด `index.html` ในเบราว์เซอร์

ถ้าเพิ่มหรือแก้คำ ต้องสร้าง `voice.json` ใหม่ก่อน `build.py`
