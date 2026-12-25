# ซอร์สโค้ด — Merry Christmas Special

ภาพทุกเฟรมวาดด้วยโค้ด (HTML Canvas) แล้วเรนเดอร์ผ่าน Chromium แบบ headless · เพลงและเสียงประกอบสังเคราะห์ด้วย Python (numpy / scipy) ไม่ได้ใช้ภาพ เพลง หรือเสียงจากแหล่งอื่น

| ไฟล์ | หน้าที่ |
|---|---|
| `vo_edit.py` | ตัดชื่อบทและคำกำกับที่ TTS อ่านออกมา จัดเวลาแต่ละประโยค ปรับเสียงซานต้าและเอลฟ์ → `vo/vo.wav`, `vo/vo48.npy`, `vo/parts.json`, `web/vo_data.js` (เวลาของประโยค + ข้อมูลปากขยับ 60 ครั้ง/วินาที) |
| `web/` | ตัวละคร (`chars.js`), ฉาก (`sets.js`), ซับและกราฟิก (`ui.js`), 32 ช็อต (`shots.js`), ตัวคุมเฟรม (`main.js`) — ภาพแต่ละเฟรมคำนวณจากเวลาอย่างเดียว (`window.renderFrame(t)`) |
| `render.js` | เปิด `web/index.html` ใน Chromium แล้วส่งเฟรมเข้า ffmpeg (H.264 CRF 17) |
| `render_all.sh` | เรนเดอร์ 3 ส่วนพร้อมกันแล้วต่อเป็น `out/video.mp4` |
| `audio/music.py` | BGM ออเคสตราที่แต่งใหม่ → `audio/music.npy` |
| `audio/sfx.py` | เสียงประกอบทุกชิ้น → `audio/sfx.npy` |
| `audio/mix.py` | มิกซ์เสียงพูด เพลง และ SFX (ลดเพลงอัตโนมัติเมื่อมีเสียงพูด) + มาสเตอร์ −14 LUFS → `audio/mix.wav` และตาราง QC `audio/qc_audio.json` |
| `audio/synth.py`, `audio/loud.py` | เครื่องดนตรีสังเคราะห์ / วัดความดังตาม BS.1770 |
| `export_cues.js` | ดึงซับจากหน้าเว็บ → `out/cues.json` (ใช้ทำไฟล์ `.srt`) |
| `qc_measure.py` | ตรวจภาพกระโดดเทียบจุดตัดช็อต + แผ่นตรวจ safe zone ทุก 0.5 วินาที (อ่าน `out/final.mp4`) |
| `web/cover.html`, `web/cover.js` | ภาพหน้าปก TikTok (ใช้ตัวละครและฉากชุดเดียวกับคลิป) — เวลา `10` = มีป้าย "แจกฟรี!", `0` = ไม่มีป้าย |

## สร้างใหม่

ต้องมี Node 18+ กับ playwright (Chromium), ffmpeg, Python 3 + numpy, scipy, pillow, praat-parselmouth

ฟอนต์ (SIL Open Font License, ดาวน์โหลดจาก Google Fonts) วางใน `web/fonts/`: `Kanit-Regular.ttf`, `Kanit-Medium.ttf`, `Kanit-SemiBold.ttf`, `Kanit-Bold.ttf`, `Kanit-ExtraBold.ttf`, `Kanit-Black.ttf`, `BebasNeue-Regular.ttf`, `Cinzel.ttf` (variable)

ไฟล์เสียงต้นฉบับที่ได้รับ วางเป็น `vo_raw.wav` (ไม่ได้ใส่ไว้ใน repo)

```bash
mkdir -p vo out
python3 vo_edit.py                      # ต้องมี vo_raw.wav
cd audio && python3 music.py && python3 sfx.py && python3 mix.py && cd ..
./render_all.sh                         # → out/video.mp4 (1,740 เฟรม, 30 fps)
ffmpeg -i out/video.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart -shortest out/final.mp4
```

ถ้าแก้แค่ภาพ ไม่ต้องรัน `vo_edit.py` ใหม่ (`web/vo_data.js` ในโฟลเดอร์นี้สร้างไว้แล้ว) แต่ `audio/mix.py` ยังต้องใช้ `vo/vo48.npy` และ `vo/parts.json` จาก `vo_edit.py`

ภาพหน้าปก:

```bash
node render.js web/cover.html 30 --stills out/cover 10,0   # → out/cover/f_010.00.png (มีป้าย), f_000.00.png (ไม่มีป้าย)
```
