# edit_project: ไฟล์โปรเจกต์สำหรับแก้ไข/เรนเดอร์ใหม่ (คลิป #2 ม้าริมทะเล)

ใช้ตอนต้องการแก้ข้อความ จังหวะตัด หรือกราฟิก แล้วเรนเดอร์คลิปใหม่จากไฟล์ต้นฉบับ
เครื่องมือที่ต้องมี: Python 3 (numpy, scipy, soundfile, opencv), Node + Playwright (Chromium) และ ffmpeg

ให้รันจากโฟลเดอร์ที่มี `scripts/ render/ fonts/ build/ work/` อยู่ด้วยกัน
ก่อนเริ่ม ให้คัดลอกไฟล์ใน `data/` (`timeline.json`, `track.json`, `sfx_events.json`) ไปไว้ที่ `build/`
แล้วแก้ค่า `SRC` ใน `compose.py` และ `cover_frames.py` ให้ชี้ไปที่ไฟล์วิดีโอต้นฉบับ

1. `ffmpeg -i <ต้นฉบับ.mp4> -vn -c:a pcm_f32le work/orig_f32.wav`: แยกเสียงต้นฉบับแบบ float
2. `python3 scripts/timeline.py`: ไทม์ไลน์และจุดตัดที่ 24 fps (ช่วงทดสอบและช่วงเปรียบเทียบมีค่า `protected=True` ห้ามตัดเสียง)
3. `python3 scripts/track.py <ต้นฉบับ.mp4>`: track หัวม้าและไฟ LED ของไมค์ (ข้ามขั้นนี้ได้ถ้าใช้ `data/track.json`)
4. `python3 scripts/build_audio.py sfx 0`: ประกอบเสียง (เสียงต้นฉบับ + เพลง/SFX เฉพาะช่วงเปิดและปิดคลิป, -0.6 dB คงที่ทั้งคลิป)
5. `python3 scripts/build_data.py`: สร้างซับ (.srt), events, ตำแหน่งม้า/ไมค์บนจอ และเส้นทางวงกลมขยายไมค์ (`build/mag.json`)
   ถ้าแก้เวลาใน `build_data.py` ให้รันข้อ 4 ซ้ำ เพื่อให้ SFX ตรงกับเวลาใหม่
6. `node render/render.js frames build/overlay 0 706 4`: เรนเดอร์กราฟิกและซับเป็น PNG โปร่งใส (ข้อความทั้งหมดอยู่ใน `render/overlay.html`)
7. `python3 scripts/compose.py build/master_lossless.mkv`: แต่งสี, ซูม, วงกลมขยายไมค์, ซ้อนกราฟิก แล้วเขียนเป็น master แบบ lossless
8. `python3 scripts/encode_final.py build/final.mp4 15M`: เข้ารหัส 2-pass เป็นไฟล์ส่งงาน
9. `python3 scripts/qa.py build/final.mp4`: ตรวจสเปก, เทียบเสียงช่วงทดสอบกับต้นฉบับ และวัดความดัง
10. ภาพปก: `python3 scripts/cover_frames.py 28.40` แล้วรัน `node render/cover.js build/cover_1080x1920.png`

พรีวิวกราฟิกบางจุดโดยไม่ต้องเรนเดอร์ทั้งคลิป:
`python3 scripts/bg_frames.py 2.625,11.25` แล้วรัน `node render/render.js preview work/pv 2.625,11.25 work/bg`

ไฟล์อื่นใน `data/`:
- `align_hook_test.json` และ `align_question_cta.json`: เวลารายคำจาก forced alignment (Whisper) ใช้อ้างอิงตอนแก้ซับ
- `mag.json`: ตำแหน่งและขนาดของวงกลมขยายไมค์ในแต่ละเฟรม
- `events.json`: เวลาของกราฟิกแต่ละชิ้น
