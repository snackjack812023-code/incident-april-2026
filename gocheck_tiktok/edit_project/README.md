# edit_project: ไฟล์โปรเจกต์สำหรับแก้ไข/เรนเดอร์ใหม่

ใช้ตอนต้องการแก้ข้อความ จังหวะตัด หรือกราฟิก แล้วเรนเดอร์คลิปใหม่จากไฟล์ต้นฉบับ
เครื่องมือที่ต้องมี: Python 3 (numpy, scipy, soundfile, opencv), Node + Playwright (Chromium) และ ffmpeg

ให้รันจากโฟลเดอร์ที่มี `scripts/ render/ fonts/ build/ work/` อยู่ด้วยกัน
ก่อนเริ่ม ให้คัดลอก `data/sfx_events.json` ไปไว้ที่ `build/`
แล้วแก้ค่า `SRC` ใน `compose.py` และ `cover_frames.py` ให้ชี้ไปที่ไฟล์วิดีโอต้นฉบับ

1. `ffmpeg -i <ต้นฉบับ.mp4> -vn -c:a pcm_f32le work/orig_f32.wav`: แยกเสียงต้นฉบับแบบ float
2. `python3 scripts/timeline.py`: ไทม์ไลน์และจุดตัด (ช่วงทดสอบมีค่า `protected=True` ห้ามตัด)
3. `python3 scripts/build_audio.py build/sfx_events.json -1.5`: ประกอบเสียง (ใช้เสียงพูดต้นฉบับ + เพลง/SFX เฉพาะช่วงเปิดและปิดคลิป)
4. `python3 scripts/build_data.py`: สร้างซับ (.srt) และข้อมูลสำหรับกราฟิก
5. `node render/render.js frames build/overlay 0 1012 4`: เรนเดอร์กราฟิกและซับเป็น PNG โปร่งใส (ข้อความทั้งหมดอยู่ใน `render/overlay.html`)
6. `python3 scripts/compose.py build/master_lossless.mkv`: แต่งสี, ซูม, ซ้อนกราฟิก แล้วเขียนเป็น master แบบ lossless
7. `python3 scripts/encode_final.py build/final.mp4 15M`: เข้ารหัส 2-pass เป็นไฟล์ส่งงาน
8. `python3 scripts/qa.py build/final.mp4`: ตรวจสเปก, เทียบเสียงช่วงทดสอบกับต้นฉบับ และวัดความดัง
9. ภาพปก: `python3 scripts/cover_frames.py 21.84` แล้วรัน `node render/cover.js build/cover_1080x1920.png`

`data/align.json` เก็บเวลารายคำที่ได้จากการถอดเสียง (Whisper) ใช้อ้างอิงตอนแก้ซับ
