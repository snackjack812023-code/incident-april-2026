# Work Ends. Life Begins. — v2.1 shot list (AI video)

ทุกช็อตเป็นวิดีโอที่สร้างด้วย AI แบบ image-to-video (ตัวละครขยับจริง ไม่ใช่ภาพนิ่งที่ขยับกล้อง)

ช็อตที่ถอดรหัสภาพด้วยตัวถอดรหัสเต็มของโมเดล (Wan VAE) แทนตัวถอดรหัสแบบเร็ว เพื่อไม่ให้ภาพซ้อน/เบลอเป็นจังหวะ: V01, V15

| ช็อต | เวลาในคลิป | ยาว | ฉาก | การเคลื่อนไหวที่วางไว้ | สิ่งที่เห็นในเทคที่ใช้ | ความยาวที่สร้าง | เทค (seed) | speed |
|---|---|---|---|---|---|---|---|---|
| V01 | 00.00–03.70 | 3.70 s | S1 | เดินออกจากล็อบบี้ออฟฟิศ ถือโทรศัพท์ ก้มดูจอ แล้วเดินช้าลง คิ้วขมวด | ตามแผน | 105 fr (4.38 s) | s7 | 1.000 |
| V02 | 03.70–06.70 | 3.00 s | S1 | ใกล้หน้า แสงจอโทรศัพท์ส่องหน้า กะพริบตา เลื่อนจอ ถอนหายใจ ไหล่ตก แล้วเงยหน้าจากจอ | ตามแผน | 77 fr (3.21 s) | s7 | 1.000 |
| V03 | 06.70–11.95 | 5.25 s | S2 | เบาะหลังแท็กซี่ แสงไฟถนนพาดหน้า ก้มมองโทรศัพท์บนตัก เอามือนวดหน้าผาก ถอนหายใจ | เทค V03R: ก้มอ่านโทรศัพท์บนตัก หลับตา แล้วเอนหัวพิงเบาะ (เริ่มที่ 0.5 วิ ข้ามช่วงที่มองกล้อง, สโลว์ราว 0.86x) | 121 fr (5.04 s) | V03R s42 | 0.856 |
| V04 | 11.95–15.15 | 3.20 s | S2 | ใกล้หน้าด้านข้างในรถ มองออกนอกหน้าต่าง แล้วหันกลับมาก้มดูโทรศัพท์ ถอนหายใจ | ตามแผน | 77 fr (3.21 s) | s42 | 0.987 |
| V05 | 15.15–19.00 | 3.85 s | S3 | มื้อเย็นครอบครัว เขาพิมพ์โทรศัพท์ด้วยสองนิ้วโป้ง ลูกสาวกินข้าว แล้วเงยหน้ามองพ่อ | ตามแผน | 93 fr (3.88 s) | s42 | 0.994 |
| V06 | 19.00–22.20 | 3.20 s | S3 | ใกล้หน้าลูกสาว มองพ่อ รอยยิ้มเล็ก ๆ ค่อย ๆ หาย กะพริบตา ก้มหน้าลง | ตามแผน | 77 fr (3.21 s) | s42 | 0.987 |
| V07 | 22.20–25.40 | 3.20 s | S3 | ใกล้มากที่หน้าเหนื่อย แสงจอโทรศัพท์ นิ้วแตะริมฝีปาก ตาไล่อ่าน กะพริบช้า กรามเกร็ง | ตามแผน | 93 fr (3.88 s) | s42 | 1.000 |
| V08 | 25.40–28.45 | 3.05 s | S4 | หยุดพิมพ์ วางโทรศัพท์ลงบนโต๊ะ ปล่อยมือ นั่งนิ่งมองโทรศัพท์ ถอนหายใจ | ใช้ช่วง 0–2.44 วิ สโลว์ 0.8x: วางโทรศัพท์ลงข้างจาน ยกมือนวดหน้า แล้วเอามือกุมหัว (ตัดก่อนที่เขาเงยหน้ายิ้ม) | 77 fr (3.21 s) | s7 | 0.800 |
| V09 | 28.45–33.10 | 4.65 s | S4 | นั่งนิ่ง จ้องโทรศัพท์ที่ยังสั่น หายใจช้า กลืนน้ำลาย ไม่หยิบขึ้นมา | ตามแผน | 113 fr (4.71 s) | s42 | 1.000 |
| V10 | 33.10–36.10 | 3.00 s | S5 | ออฟฟิศว่างตอนกลางคืน กล้องค่อย ๆ เคลื่อนผ่านโต๊ะ จอคอมเรืองแสง (ไม่มีคน) | ตามแผน | 73 fr (3.04 s) | s42 | 0.997 |
| V11 | 36.10–39.85 | 3.75 s | S5 | ใกล้โต๊ะทำงาน จอคอมอัปเดตเอง เก้าอี้ว่าง (ไม่มีคน) | ตามแผน | 93 fr (3.88 s) | s42 | 1.000 |
| V12 | 39.85–44.55 | 4.70 s | S5 | วิวเมืองผ่านกระจกออฟฟิศ รถวิ่ง ไฟเมืองระยิบ (ไม่มีคน) | กล้องเคลื่อนผ่านโต๊ะและจอคอมเข้าหากระจก เห็นตึกสูงเปิดไฟ ไม่มีคน (รถด้านล่างแทบมองไม่เห็น) | 113 fr (4.71 s) | s7 | 0.991 |
| V13 | 44.55–49.00 | 4.45 s | S5 | กล้องเคลื่อนเข้าหาโต๊ะว่างริมหน้าต่าง จอคอมค่อย ๆ ดับ (ไม่มีคน) | เทค V13C: กล้องค่อย ๆ เคลื่อนเข้าหาโต๊ะริมหน้าต่าง เก้าอี้ว่าง ไฟรถวิ่งผ่านนอกกระจก จอคอมยังเปิดอยู่ (ไม่ได้ค่อย ๆ ดับตามแผน) | 121 fr (5.04 s) | V13C s42 | 1.000 |
| V14 | 49.00–52.15 | 3.15 s | S6 | มือหยิบโทรศัพท์ขึ้นมา คว่ำหน้าจอลงบนโต๊ะ ดันไปข้าง ๆ แล้วชักมือออก | มือที่ใส่นาฬิกาสีดำหยิบโทรศัพท์ขึ้นจากโต๊ะแล้วนำออกไป เหลือโต๊ะอาหารกับเทียน (ไม่ได้คว่ำจอ) | 85 fr (3.54 s) | s7 | 0.998 |
| V14B | 52.15–55.25 | 3.10 s | S6 | ถอนหายใจโล่ง ยิ้มเล็ก ๆ คลายแขน ดันเก้าอี้ แล้วลุกขึ้นยืนจากโต๊ะ หันไปหาครอบครัว | ตามแผน | 85 fr (3.54 s) | s42 | 1.000 |
| V15 | 55.25–58.25 | 3.00 s | S6 | หัวเราะกับภรรยาและลูก ลูกเล่าเรื่องและขยับมือ เขาเอนเข้าหาลูกแล้วพยักหน้า ภรรยาหัวเราะตาม | เทค V15N บนภาพเริ่มต้นใหม่ F2N: พ่อหัวเราะแล้วเอนตัวเข้าหาลูก ลูกหัวเราะและขยับมือไปมา ภรรยาหัวเราะอยู่ด้านหลังลูก (มีชามข้าวอยู่มุมซ้ายล่าง) | 81 fr (3.38 s) | V15N s42 | 1.000 |
| V16 | 58.25–61.30 | 3.05 s | S7 | บนโซฟา อ่านนิทานกับลูก ลูกชี้หน้าหนังสือ เงยหน้ามองพ่อ เขายิ้ม ขยับตัวเข้าหาลูก พลิกหน้า | ตามแผน | 121 fr (5.04 s) | s42 | 1.000 |
| V17 | 61.30–65.74 | 4.44 s | S7 | ระเบียงตอนกลางคืน ยืนที่ราวกับภรรยา โอบไหล่ ภรรยาซบ ลมพัดผมเบา ๆ | ตามแผน | 121 fr (5.04 s) | s42 | 1.000 |

## Prompts

**V01** — เดินออกจากล็อบบี้ออฟฟิศ ถือโทรศัพท์ ก้มดูจอ แล้วเดินช้าลง คิ้วขมวด

> Handheld tracking shot at dusk. A young Thai man in a light blue button-down shirt with rolled sleeves and a black backpack on one shoulder walks out of a modern glass office lobby toward the camera, holding his phone in his right hand. He takes several natural steps with relaxed arm swing and weight shift, looks down at the phone screen and keeps reading, his pace slows and he frowns with a tired, serious, worried expression, never smiling. The camera moves smoothly backward ahead of him. Cool blue evening light, warm lobby lights behind him, realistic natural motion, cinematic live-action footage.

**V02** — ใกล้หน้า แสงจอโทรศัพท์ส่องหน้า กะพริบตา เลื่อนจอ ถอนหายใจ ไหล่ตก แล้วเงยหน้าจากจอ

> Close-up, slow push-in. A young Thai man in a light blue shirt stands outside an office building at dusk, looking down at the phone in his hands while the cold screen light falls on his face. He blinks, scrolls once with his thumb, reads, exhales through his nose and his shoulders drop slightly, then he lifts his tired eyes from the screen and stares ahead for a moment. Subtle natural head movement and breathing. Out-of-focus office lights behind him, cool blue tones, cinematic live-action footage.

**V03** (V03R) — เบาะหลังแท็กซี่ แสงไฟถนนพาดหน้า ก้มมองโทรศัพท์บนตัก เอามือนวดหน้าผาก ถอนหายใจ

> Inside the back seat of a taxi at night. A tired young Thai man in a light blue shirt sits leaning back as the car sways gently. Streetlights sweep across his face. He looks down at the phone in his lap, reads, blinks, sighs and lets his head rest back against the seat, closing his eyes for a moment. Natural breathing, cinematic live-action footage.

**V04** — ใกล้หน้าด้านข้างในรถ มองออกนอกหน้าต่าง แล้วหันกลับมาก้มดูโทรศัพท์ ถอนหายใจ

> Close-up profile inside a moving taxi at night. A young Thai man in a light blue shirt gazes out of the side window at the passing city lights, blinking slowly, then turns his head down toward the phone in his lap and sighs, his shoulders sinking. Reflections of street lights slide across his face and the background bokeh drifts past. Natural subtle motion, cinematic live-action footage.

**V05** — มื้อเย็นครอบครัว เขาพิมพ์โทรศัพท์ด้วยสองนิ้วโป้ง ลูกสาวกินข้าว แล้วเงยหน้ามองพ่อ

> Warm family dinner at home, medium shot, slow dolly-in. A young Thai father in a light blue shirt sits at the wooden dining table typing on his phone with both thumbs, his eyes fixed on the screen. Beside him his 6-year-old daughter in a yellow t-shirt eats with a spoon, then looks up at him, waiting for him to notice her, and goes back to her food. Natural hand movements and chewing, soft pendant-lamp light, cinematic live-action footage.

**V06** — ใกล้หน้าลูกสาว มองพ่อ รอยยิ้มเล็ก ๆ ค่อย ๆ หาย กะพริบตา ก้มหน้าลง

> Close-up of a 6-year-old Thai girl in a yellow t-shirt at the dinner table. She looks toward her father off-screen with a small hopeful smile that slowly fades; she blinks, her lips press together and she looks down at her bowl. Subtle natural child micro-expressions and breathing, warm home lighting, shallow depth of field, live-action footage.

**V07** — ใกล้มากที่หน้าเหนื่อย แสงจอโทรศัพท์ นิ้วแตะริมฝีปาก ตาไล่อ่าน กะพริบช้า กรามเกร็ง

> Extreme close-up of a tired young Thai man's face in a dim room, lit by the cold glow of a phone screen below. His fingers rest against his lips; his eyes move as he reads, he blinks slowly, his jaw tightens and he lets out a quiet breath through his nose. Warm bokeh lights behind him, realistic skin texture, live-action footage.

**V08** — หยุดพิมพ์ วางโทรศัพท์ลงบนโต๊ะ ปล่อยมือ นั่งนิ่งมองโทรศัพท์ ถอนหายใจ

> Medium shot at the dinner table, warm pendant light. A tired young Thai man in a light blue shirt sitting at the table stops typing on his phone, slowly lowers it and lays it face up on the wooden table beside his plate, lets go of it and rests his hands on the table, then sits still, looking down at the phone with a tired, empty expression, and exhales. The phone stays on the table. Natural hand and arm movement, realistic weight, cinematic live-action footage.

**V09** — นั่งนิ่ง จ้องโทรศัพท์ที่ยังสั่น หายใจช้า กลืนน้ำลาย ไม่หยิบขึ้นมา

> Medium close-up, very slow push-in. A young Thai man in a light blue shirt sits at the dinner table with his forearms resting on it, staring at his phone on the table in front of him as it keeps buzzing. He does not pick it up; he breathes slowly, swallows, his shoulders rise and fall and his fingers tense slightly. A tense, quiet moment, dim warm lamp light behind him, live-action footage.

**V10** — ออฟฟิศว่างตอนกลางคืน กล้องค่อย ๆ เคลื่อนผ่านโต๊ะ จอคอมเรืองแสง (ไม่มีคน)

> Empty modern office at night, slow dolly forward past dark desks and empty office chairs. Computer monitors glow softly, the city skyline twinkles through floor-to-ceiling windows and car lights move far below. No people. Cool blue tones, cinematic footage.

**V11** — ใกล้โต๊ะทำงาน จอคอมอัปเดตเอง เก้าอี้ว่าง (ไม่มีคน)

> Close-up of an empty desk with computer monitors at night, slow lateral camera move. The monitor screens glow and quietly refresh, reflections of the city lights drift across the windows behind. No people. Cool blue tones, cinematic footage.

**V12** — วิวเมืองผ่านกระจกออฟฟิศ รถวิ่ง ไฟเมืองระยิบ (ไม่มีคน)

> Night city seen through tall office windows, slow push-in. Cars stream along the streets far below, windows in the towers flicker, thin clouds drift across the sky. No people. Deep blue night tones, cinematic footage.

**V13** (V13C) — กล้องเคลื่อนเข้าหาโต๊ะว่างริมหน้าต่าง จอคอมค่อย ๆ ดับ (ไม่มีคน)

> Night city seen through tall office windows, slow push-in. Cars stream along the streets far below, windows in the towers flicker, thin clouds drift across the sky. No people. Deep blue night tones, cinematic footage.

**V14** — มือหยิบโทรศัพท์ขึ้นมา คว่ำหน้าจอลงบนโต๊ะ ดันไปข้าง ๆ แล้วชักมือออก

> Close-up of a smartphone lying face-up on a wooden dinner table in warm candlelight. A man's hand with a black leather strap wristwatch reaches in from the right, picks up the phone, turns it face down on the table, gently pushes it aside and withdraws. Relaxed natural hand motion, warm amber light, shallow depth of field, live-action footage.

**V14B** — ถอนหายใจโล่ง ยิ้มเล็ก ๆ คลายแขน ดันเก้าอี้ แล้วลุกขึ้นยืนจากโต๊ะ หันไปหาครอบครัว

> Medium shot at the dinner table in warm lamp light. A young Thai man in a light blue shirt sits with his arms folded on the wooden table. He lets out a long relieved breath and his face softens into a small smile, he unfolds his arms, puts both hands on the table, pushes his chair back and stands up from the table, the camera tilting up with him as he rises, and he turns toward his family. Natural body motion and weight shift, realistic hands, cinematic live-action footage.

**V15** (V15N) — หัวเราะกับภรรยาและลูก ลูกเล่าเรื่องและขยับมือ เขาเอนเข้าหาลูกแล้วพยักหน้า ภรรยาหัวเราะตาม

> Warm family dinner, handheld. A young Thai father in a light blue shirt sits at the dinner table beside his 6-year-old daughter in a yellow t-shirt, with his wife sitting just behind her. The girl giggles and tells a story, moving one hand as she talks; the father laughs genuinely, leans toward her and nods; the wife laughs along, her shoulders shaking. Natural laughter with real facial movement, blinking and breathing, warm amber light, live-action footage.

**V16** — บนโซฟา อ่านนิทานกับลูก ลูกชี้หน้าหนังสือ เงยหน้ามองพ่อ เขายิ้ม ขยับตัวเข้าหาลูก พลิกหน้า

> Cozy living room in the evening. A young Thai father in a light blue shirt sits on the sofa reading a picture book with his 6-year-old daughter. She points at the page and looks up at him, he smiles, shifts closer to her, turns the page with his hand and laughs softly. Warm lamp light, slight handheld drift, live-action footage.

**V17** — ระเบียงตอนกลางคืน ยืนที่ราวกับภรรยา โอบไหล่ ภรรยาซบ ลมพัดผมเบา ๆ

> High-rise balcony at night. A young Thai man in a light blue shirt and his wife in a cream knit sweater stand at the railing looking out over the glittering city. He slowly puts his arm around her shoulders and she leans her head against him; a light breeze moves her hair. Slow cinematic pull-back, warm golden light, city bokeh, live-action footage.
