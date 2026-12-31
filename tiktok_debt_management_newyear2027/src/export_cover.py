# 2x cover stills (out/cover/f_000.00.png, f_010.00.png) -> 1080x1920 JPG
from pathlib import Path
from PIL import Image
src, dst = Path('out/cover'), Path('out/cover_final'); dst.mkdir(parents=True, exist_ok=True)
for still, name in [('f_000.00.png', ''), ('f_010.00.png', 'price_')]:
    im = Image.open(src / still).convert('RGB').resize((1080, 1920), Image.LANCZOS)
    im.save(dst / f'DebtManagementSystem_NewYear2027_cover_{name}1080x1920.jpg', quality=95, subsampling=0)
