# ก่อนมีระบบ vs หลังมีระบบ — shot list (AI video)

ฉากที่มีคนทุกช็อตเป็นวิดีโอที่สร้างด้วย AI แบบ image-to-video (Wan 2.2 TI2V-5B สร้างในเครื่อง) ตัวละครขยับจริงในคลิป
ไม่มีช็อตไหนเป็นภาพนิ่งแล้วขยับกล้อง ทุกช็อตถอดรหัสภาพด้วยตัวถอดรหัสเต็มของโมเดล (Wan VAE)

| ช็อต | เวลาในคลิป | ยาว | ช่วง | การเคลื่อนไหวที่วางไว้ | สิ่งที่เห็นในเทคที่ใช้ | ความยาวที่สร้าง / ช่วงที่ใช้ (24 fps) | เทค (seed) | speed |
|---|---|---|---|---|---|---|---|---|
| B01 | 00.00–01.41 | 1.41 s | BEFORE | โทรถามงาน มืออีกข้างปิดหู คิ้วขมวด แล้วลดมือลงทำท่าประกอบ | เทค 7: มือซ้ายถือโทรศัพท์แนบหูตลอดช็อต มือขวาปิดหูอีกข้าง แล้วลดลงมาขยับประกอบตอนอธิบาย ก้มมองเอกสาร กล้องแพนตามเล็กน้อย (เทค 42 ตัดทิ้ง: ปล่อยมือจากโทรศัพท์แล้วโทรศัพท์ยังค้างอยู่ที่หูเอง) | 41 fr, ใช้ f6–f39 | s7 | 1.00 |
| B02 | 01.41–02.81 | 1.41 s | BEFORE | ก้มดูโทรศัพท์ในมือ พิมพ์แชตเร็ว ๆ หยุด ขมวดคิ้ว ถอนหายใจ แล้วพิมพ์ต่อ | สองมือถือโทรศัพท์พิมพ์แชต ขมวดคิ้ว ปากขยับบ่นเบา ๆ | 41 fr, ใช้ f6–f39 | s42 | 1.00 |
| B03 | 02.81–04.22 | 1.41 s | BEFORE | พิมพ์บนแล็ปท็อป หยุด คลิก เอนเข้าไปไล่ดูหน้าจอ แล้วพิมพ์ต่อ | เทค 7: พิมพ์บนแล็ปท็อป หยุด ยกมือขึ้นประสานไว้ที่คาง ขมวดคิ้วเครียด (เทค 42 ตัดทิ้ง: ยิ้มแล้วเอาปากกาเข้าปาก) | 41 fr, ใช้ f6–f40 | s7 | 1.00 |
| B04 | 04.22–05.62 | 1.41 s | BEFORE | พิมพ์ หยุด เลื่อนทัชแพดหาไฟล์ หรี่ตา ขมวดคิ้ว ถอนหายใจ | พิมพ์และเลื่อนทัชแพด ก้มเข้าหาจอ แล้วอ้าปากถอนหายใจตอนค้นไม่เจอ (ใช้ f0–f33 ตัดช่วงท้ายที่มุมปากเริ่มยิ้ม) | 41 fr, ใช้ f0–f33 | s42 | 1.00 |
| B05 | 05.62–07.03 | 1.41 s | BEFORE | มุมมองพระเอกเดินเข้าไปถามเพื่อนที่โต๊ะ เพื่อนเงยหน้าคิด แล้วส่ายหัว ยักไหล่ ไม่รู้คำตอบ | กล้องมุมมองพระเอกอยู่ที่โต๊ะเพื่อนแล้ว (ขยับเล็กน้อย ไม่เห็นการเดิน) เพื่อนเอานิ้วแตะขมับ หลับตาคิด พูดตอบสั้น ๆ แล้ววางมือลงบนโต๊ะ (ไม่ได้ส่ายหัว/ยักไหล่ชัด) | 41 fr, ใช้ f6–f39 | s42 | 1.00 |
| B06 | 07.03–08.44 | 1.41 s | BEFORE | มือถือโทรศัพท์ จอสว่างขึ้นพร้อมแจ้งเตือน ยกขึ้นมาใกล้ แล้วนิ้วโป้งแตะเลื่อนเร็ว ๆ | ภาพตั้งต้นครอปใกล้มือพระเอกจากภาพ B02: มือซ้ายที่ใส่นาฬิกาถือโทรศัพท์ นิ้วโป้งเลื่อนจอ ยกโทรศัพท์ขึ้นเล็กน้อย (ภาพตั้งต้นเดิมถูกทิ้งเพราะโมเดลเติมมือคนอื่นเข้ามาทั้ง 2 เทค) ลบรอยขาวคล้ายโลโก้ที่โมเดลวาดไว้หลังโทรศัพท์ออกทุกเฟรม | 41 fr, ใช้ f6–f39 | s42 | 1.00 |
| B07 | 08.44–09.84 | 1.41 s | BEFORE | เท้าคางหมดแรง เงยหน้า ถอนหายใจ ขยี้ตา แล้วจ้องเอกสารรอ เคาะนิ้ว | เทค 7: เท้าคาง หลับตาถอนหายใจ เงยหน้า วางมือลง แล้วก้มจับเอกสารรอ (ไม่ได้ขยี้ตา/เคาะนิ้ว; เทค 42 ตัดทิ้ง: กำมือแล้วกลายเป็นชูนิ้วโป้ง) | 41 fr, ใช้ f6–f39 | s7 | 1.00 |
| FREEZE | 09.84–10.78 | 0.94 s | FREEZE | ทุกอย่างหยุด เสียงตัด มืด | ภาพหยุดที่เฟรมสุดท้ายของ B07 0.28 วิ แล้วมืดลง เสียงตัดเหลือแค่เสียงต่ำ ๆ | – | – | – |
| A01 | 10.78–13.00 | 2.22 s | AFTER | เดินเข้าหากล้องในออฟฟิศที่สงบ มือซ้ายล้วงกระเป๋า แขนขวาแกว่งตามธรรมชาติ หันมองด้านข้างแล้วยิ้มเล็กน้อย | ตามแผน | 65 fr, ใช้ f5–f58 | s42 | 1.00 |
| A02 | 13.00–15.20 | 2.20 s | AFTER | ยืนเท้าโต๊ะ เปิดฝาแล็ปท็อปขึ้นด้วยมือขวา มองจอ แล้วนั่งลงที่เก้าอี้อย่างสงบ | เทคใหม่จากภาพตั้งต้นใหม่ (แล็ปท็อปปิดวางตรงหน้า ไม่มีแก้วบนโต๊ะ): มือขวายกฝาขึ้น แล้วจับขอบฝาด้วยสองมือ ฐานเครื่องวางนิ่งบนโต๊ะตลอด มองจอ แล้วนั่งลงที่เก้าอี้ มองจอต่อ ลบวงกลมเรียบ ๆ ที่โมเดลวาดไว้หลังฝาออกทุกเฟรม (เทคเดิมตัดทิ้ง: ตอนหมุนแล็ปท็อปตัวเครื่องติดมือขึ้นมา และแก้วบนโต๊ะหายไปเอง) | 81 fr, ใช้ f19–f71 | s42 | 1.00 |
| A03 | 15.20–18.50 | 3.30 s | DASH | กราฟิกแดชบอร์ด TASK ✓ OWNER ✓ STATUS ✓ DEADLINE ✓ บนภาพโต๊ะของ A04 ที่เบลอ | กราฟิก (ไม่ใช่ฉากคน) | – | – | – |
| A04 | 18.50–19.30 | 0.80 s | AFTER | วางโทรศัพท์ อ่านหน้าจอครั้งเดียว พยักหน้าเบา ๆ สีหน้ามั่นใจ (ต่อจากเฟรมท้าย A02) | เทค 7 ใช้ f30–f48: อ่านจอแล็ปท็อปอย่างสงบ ขยับหัวเล็กน้อย (ไม่ได้พยักหน้าชัด) ตัดช่วง f16–f29 ทิ้ง เพราะมือขวาถือของสีดำคล้ายโทรศัพท์เครื่องที่สอง (f16–f23) และโทรศัพท์ที่วางบนโต๊ะหายไปเองที่ f29 | 49 fr, ใช้ f30–f48 | s7 | 0.97 |
| A05 | 19.30–21.10 | 1.80 s | AFTER | ดันเก้าอี้ ลุกขึ้นยืน หันตัว เดินออกไปทางด้านหลังออฟฟิศเพื่อไปประชุม (ต่อจากเฟรมท้าย A02) | ดันเก้าอี้ ลุกขึ้น หันตัว แล้วเดินออกไปทางด้านหลังออฟฟิศ (ภาพตั้งต้นคือเฟรมท้ายของ A02 เทคเดิม ตอนเขานั่งที่โต๊ะตัวเดียวกัน) | 65 fr, ใช้ f10–f57 | s42 | 1.10 |
| D01 | 21.10–23.05 | 1.95 s | DECISION | ยืนหันหลังหน้าจอใหญ่ ยกมือชี้และลากมืออธิบายข้อมูล เพื่อนที่ยืนข้าง ๆ มองจอแล้วพยักหน้า | ยืนหันหลังที่จอใหญ่ ยกแขนขึ้นชี้/แตะข้อมูล เพื่อนยืนข้าง ๆ มองตาม กล้องดันเข้าช้า ๆ 5% (กราฟบนจอใส่เพิ่มตอนตัดต่อ) | 81 fr, ใช้ f2–f48 | s42 | 1.00 |
| D1B | 23.05–25.05 | 2.00 s | DECISION | อธิบายข้อมูลให้เพื่อนร่วมทีม แล้วหันไปชี้จอทางขวา สีหน้ามั่นใจ เพื่อนพยักหน้า | อธิบายให้ทีม ขยับมือประกอบ แล้วหันไปทางจอด้านขวา สีหน้ามั่นใจ | 49 fr, ใช้ f0–f47 | s42 | 1.00 |
| D02 | 25.05–26.30 | 1.25 s | DECISION | เพื่อนร่วมทีมสองคนมองจอ พยักหน้าเห็นด้วย หันมองกัน ยิ้มอย่างมั่นใจ | ชายเสื้อโปโลฟ้าพยักหน้าเบา ๆ ขณะมองจอ หญิงเสื้อกรมท่ายิ้มกว้างขึ้นเรื่อย ๆ แล้วภาพค่อย ๆ มืดลงเข้าฉากจบ (ใช้ f2–f28 ที่ 0.88x หลัง f28 การ์ดสีฟ้าในมือผู้หญิงกลืนเป็นปกเสื้อจึงตัดทิ้ง) | 65 fr, ใช้ f2–f28 | s42 | 0.88 |
| END | 26.30–31.50 | 5.20 s | ENDING | LESS CHASING. → MORE DECIDING. → SYSTEM → CLARITY → DECISION บนพื้นกรมท่าดำ | กราฟิก | – | – | – |

## Prompts

**B01** — โทรถามงาน มืออีกข้างปิดหู คิ้วขมวด แล้วลดมือลงทำท่าประกอบ

> Handheld close-up in a busy, noisy office. A stressed young Thai man in a light blue shirt sits at his cluttered desk talking fast on the phone held to his left ear, his right hand pressed to his other ear to hear over the noise; he frowns, lowers his right hand and gestures while he explains, shakes his head slightly and glances down at the papers, blinking and breathing naturally. Colleagues walk past behind him out of focus. Cool blue-gray light, high contrast, live-action footage.

**B02** — ก้มดูโทรศัพท์ในมือ พิมพ์แชตเร็ว ๆ หยุด ขมวดคิ้ว ถอนหายใจ แล้วพิมพ์ต่อ

> Close-up. A stressed young Thai man in a light blue shirt looks down at the phone in his hands and types a chat message fast with his thumb, his eyes reading the screen; he stops, frowns, exhales, and types again. Natural finger movement, blinking, cold screen light on his face, busy office blurred behind him. Cool blue-gray tones, live-action footage.

**B03** — พิมพ์บนแล็ปท็อป หยุด คลิก เอนเข้าไปไล่ดูหน้าจอ แล้วพิมพ์ต่อ

> Medium shot from the side. A stressed young Thai man in a light blue shirt types quickly on his laptop, stops, clicks, leans in and scans the screen, then types again with his lips pressed together, overwhelmed. Natural hand and finger movement on the keyboard, slight weight shift in his chair, papers on the desk. Cool blue-gray light, high contrast, live-action footage.

**B04** — พิมพ์ หยุด เลื่อนทัชแพดหาไฟล์ หรี่ตา ขมวดคิ้ว ถอนหายใจ

> Close-up, three-quarter view. A frustrated young Thai man in a light blue shirt types on his laptop, stops, scrolls with two fingers on the trackpad, squints at the screen searching for a file, frowns and exhales. Natural blinking and finger movement, cold screen light on his face, cluttered desk with papers and sticky notes, blurred busy office behind. Cool blue-gray tones, live-action footage.

**B05** — มุมมองพระเอกเดินเข้าไปถามเพื่อนที่โต๊ะ เพื่อนเงยหน้าคิด แล้วส่ายหัว ยักไหล่ ไม่รู้คำตอบ

> Handheld point-of-view shot, the camera walks up to a colleague's desk in a busy office. A young Thai woman in a light blue shirt sits at her cluttered desk with one finger at her temple; she looks up at the camera as someone asks her a question, thinks for a moment, then shakes her head slowly and shrugs apologetically, lowering her hand to the desk. Natural blinking and breathing, subtle head and shoulder movement, colleagues moving in the blurred background. Cool blue-gray light, high contrast, live-action footage.

**B06** — มือถือโทรศัพท์ จอสว่างขึ้นพร้อมแจ้งเตือน ยกขึ้นมาใกล้ แล้วนิ้วโป้งแตะเลื่อนเร็ว ๆ

> Close-up on a cluttered office desk. A man's hand with a black wristwatch holds a smartphone; the phone screen lights up and the phone vibrates with incoming notifications, he lifts it closer and his thumb taps and scrolls quickly. Natural fingers and grip, papers and sticky notes around, slight handheld camera movement. Cool blue-gray light, live-action footage.

**B07** — เท้าคางหมดแรง เงยหน้า ถอนหายใจ ขยี้ตา แล้วจ้องเอกสารรอ เคาะนิ้ว

> Medium close-up. An exhausted young Thai man in a light blue shirt sits at his cluttered desk resting his head on his fist; he lifts his head, exhales heavily, rubs his eyes with his hand, then stares down at the papers on his desk, waiting, drumming his fingers on the desk. Natural blinking and breathing, his shoulders drop, cold light, blurred office. Cool blue-gray tones, high contrast, live-action footage.

**A01** — เดินเข้าหากล้องในออฟฟิศที่สงบ มือซ้ายล้วงกระเป๋า แขนขวาแกว่งตามธรรมชาติ หันมองด้านข้างแล้วยิ้มเล็กน้อย

> Smooth gimbal shot moving backward. A calm young Thai man in a light blue shirt walks through a bright, tidy modern office toward the camera, his left hand in his trouser pocket and his right arm swinging naturally, relaxed confident posture, natural stride and weight shift; he glances to the side and smiles slightly, then looks ahead. Soft natural daylight, clean white and navy tones, calm, live-action footage.

**A02** — ยืนเท้าโต๊ะ เปิดฝาแล็ปท็อปขึ้นด้วยมือขวา มองจอ แล้วนั่งลงที่เก้าอี้อย่างสงบ

> Medium shot, smooth camera. In a bright, tidy modern office, a calm young Thai man in a light blue shirt stands at his desk leaning on it with both hands, then lifts the lid of his laptop open with his right hand, glances at the screen and sits down on his chair, relaxed. Natural blinking and breathing, natural body motion and weight shift, realistic hands. Bright soft daylight, white and navy tones, live-action footage.

**A04** — วางโทรศัพท์ อ่านหน้าจอครั้งเดียว พยักหน้าเบา ๆ สีหน้ามั่นใจ (ต่อจากเฟรมท้าย A02)

> Medium shot, smooth slow push-in. In a bright loft office with large windows and green plants, a calm young Thai man in a light blue shirt sits behind his open laptop at a wooden table. He sets his phone down on the table, reads the laptop screen once, then nods slightly with a calm, confident expression, breathing easily. Natural blinking, subtle facial expressions, realistic hands. Bright soft daylight, clean white and navy tones, live-action footage.

**A05** — ดันเก้าอี้ ลุกขึ้นยืน หันตัว เดินออกไปทางด้านหลังออฟฟิศเพื่อไปประชุม (ต่อจากเฟรมท้าย A02)

> Medium shot, steady camera. In a bright loft office with large windows and green plants, a calm young Thai man in a light blue shirt sitting behind his open laptop at a wooden table pushes back his chair and stands up, then turns and walks away toward the back of the office with a relaxed, confident stride. Natural weight shift as he rises, relaxed arm swing, realistic hands. Bright soft daylight, clean white and navy tones, live-action footage.

**D01** — ยืนหันหลังหน้าจอใหญ่ ยกมือชี้และลากมืออธิบายข้อมูล เพื่อนที่ยืนข้าง ๆ มองจอแล้วพยักหน้า

> Static camera on a tripod. In a bright meeting room, two colleagues stand in front of a large blank wall screen; the young man in the middle, seen from behind in a light blue shirt with rolled-up sleeves, raises his right hand and points at the screen, moving his hand across it while he explains; the colleague beside him, in profile, looks at the screen and nods. Natural weight shift and hand gestures, relaxed confident body language. Soft daylight, clean white and navy tones, live-action footage.

**D1B** — อธิบายข้อมูลให้เพื่อนร่วมทีม แล้วหันไปชี้จอทางขวา สีหน้ามั่นใจ เพื่อนพยักหน้า

> Medium shot, slow steady push-in. In a bright glass meeting room, a confident young Thai man in a light blue shirt stands at the table and explains something to his colleague, then turns and points with his left hand toward the wall screen to the right, calm and clear; the colleague in the soft-focus foreground listens and nods. Natural blinking and breathing, natural hand gestures and weight shift. Soft daylight, clean white and navy tones, live-action footage.

**D02** — เพื่อนร่วมทีมสองคนมองจอ พยักหน้าเห็นด้วย หันมองกัน ยิ้มอย่างมั่นใจ

> Medium close shot, slow steady push-in. Two colleagues in a bright glass meeting room look at a screen off camera to the right; the man nods slowly in agreement with a calm, confident expression, the woman looks at the screen, then at him, smiles and nods. Natural blinking and breathing, subtle head and shoulder movement. Soft daylight, clean white and navy tones with cyan accents, live-action footage.

