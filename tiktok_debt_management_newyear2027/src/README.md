# วิธีสร้างคลิปนี้ใหม่จากโค้ด

กราฟิกทั้งหมดในคลิปวาดด้วยโค้ดบน canvas ทีละเฟรม (`web/`) ช็อตหน้าจอแอปเป็นภาพที่อัดจากเว็บเดโมใน `../demo/` ส่วนผู้นำเสนอ (v2) คือคนในภาพหน้าปก แยกเป็นลำตัว แขน และหัว แล้วขยับทีละเฟรมด้วยสคริปต์ใน `presenter/` · ดนตรีและเอฟเฟกต์สังเคราะห์ด้วย Python (`audio/`)

ต้องมี: Node 22 + Playwright (Chromium), ffmpeg 6, Python 3 + numpy, scipy, Pillow

## ฟอนต์ (ไม่ได้ใส่ไว้ในโฟลเดอร์นี้)

ดาวน์โหลดจาก Google Fonts (สัญญาอนุญาต SIL OFL) แล้ววางใน `web/fonts/`:
`Kanit-Regular/Medium/SemiBold/Bold/ExtraBold/Black.ttf`, `Montserrat.ttf` (variable), `IBMPlexSansThai-Regular/Medium/SemiBold/Bold.ttf`

## ขั้นตอน (รันในโฟลเดอร์นี้)

```bash
cp -r ../demo demo                     # rec_demo.js อัดหน้าจอจาก demo/index.html

# 1) เสียงพูด: วางไฟล์เสียงต้นฉบับเป็น vo_raw.wav
python3 vo_edit.py                     # → vo/vo.wav, vo/vo48.npy, vo/parts.json, web/vo_data.js (เวลาประโยค ซับ และข้อมูลปาก)
#    (web/vo_data.js ในโฟลเดอร์นี้สร้างไว้แล้ว ถ้าแก้แค่ภาพไม่ต้องรันใหม่ แต่ audio/mix.py ยังต้องใช้ vo/)

# 2) อัดหน้าจอเดโม (มือถือ 390x844 @3x, เดสก์ท็อป 1440x900 @1.5x) ราว 230 MB จึงไม่ได้ใส่ไว้
node rec_demo.js rec                   # → rec/<ช็อต>/*.jpg + rec/log.json

# 3) เสียง
cd audio && python3 music.py && python3 sfx.py && python3 mix.py && cd ..   # → audio/mix.wav (-14 LUFS) + ผลเทียบเสียงพูดกับดนตรี

# 4) ผู้นำเสนอ: ทำตามขั้นตอนใน presenter/README.md → man/s1 … man/s5/0000.webp (ไฟล์รวมมีขนาดใหญ่ จึงไม่ได้ใส่ไว้)

# 5) ภาพ + รวมไฟล์ (3 ส่วนพร้อมกัน แล้วต่อกันแบบไม่บีบอัดซ้ำ)
./render_all.sh                        # → out/final.mp4

# 6) ซับและ QC
node export_srt.js out/final.srt
python3 qc_measure.py                  # เฟรมกระตุก/ค้าง + ภาพตรวจ safe zone → qc/
python3 qc_sheets.py                   # contact sheet, ราคา, ปาก, ซับ → qc/
node test_demo.js demo/index.html out/demo_test   # ทดสอบเว็บเดโม
```

ดูภาพเฉพาะบางวินาที: `node render.js web/index.html 30 --stills out/stills 12.3,40.3` → `out/stills/f_012.30.png`

## หน้าปก TikTok

```bash
node render.js web/cover.html 30 --stills out/cover 0,10   # 0 = คำถามอย่างเดียว, 10 = มีราคาโปรปีใหม่ (ใช้ภาพ rec/m_final/00083.jpg)
python3 export_cover.py                                    # → out/cover_final/*.jpg (1080x1920)
```

## ไฟล์หลัก

| ไฟล์ | หน้าที่ |
|---|---|
| `web/shots.js` | ทั้ง 8 ช็อต: เวลา กล้อง ท่าทางผู้นำเสนอ กราฟิก ราคา |
| `web/man.js`, `web/man_pts.js` | วางผู้นำเสนอ (เฟรม WebP โปร่งใส) ลงในฉาก แสง เงา และตำแหน่งฝ่ามือที่ดวงแสงลอยตาม |
| `presenter/` | สคริปต์สร้างผู้นำเสนอจากภาพหน้าปก: ท่าทาง → แยกชั้น → ปากและหัวตามเสียง → ประกอบทีละเฟรม (อ่าน `presenter/README.md`) |
| `web/chars.js` | ผู้นำเสนอแบบวาดด้วยโค้ดของ v1 (ตอนนี้ใช้กับหน้าปกใน `cover.js` เท่านั้น) |
| `web/ui.js` | ซับ, การ์ด, ไอคอน, กรอบโทรศัพท์/โน้ตบุ๊ก, พลุ, ช่องคอมเมนต์ |
| `web/cover.html`, `web/cover.js` | หน้าปก TikTok 2 แบบ (ตัวเลือก `clean` ใน `chars.js` ใช้กับหน้าปกเท่านั้น) |
| `web/lib.js`, `web/main.js` | ฟังก์ชันวาดพื้นฐาน, ลำดับการวาดแต่ละเฟรม |
| `audio/music.py`, `audio/sfx.py`, `audio/mix.py` | ดนตรี, เอฟเฟกต์, มิกซ์และมาสเตอร์ |
| `render.js` | เปิดหน้าเว็บแบบ headless แล้วส่งเฟรมเข้า ffmpeg (H.264 CRF 17) |
