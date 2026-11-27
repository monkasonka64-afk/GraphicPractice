from pathlib import Path
from PIL import Image, ImageOps

BASE_DIR = Path(__file__).resolve().parent
src_path = BASE_DIR / "source" / "фото.jpg"
out_dir = BASE_DIR / "output"
out_dir.mkdir(exist_ok=True)

targets = [
    ("logo_header.png", (200, 60), "PNG", (240, 244, 248, 255)),
    ("bg_main.jpg", (800, 600), "JPEG", (30, 34, 42)),
    ("thumb_list.png", (64, 64), "PNG", (255, 255, 255, 0)),
    ("icon_btn.png", (24, 24), "PNG", (255, 255, 255, 0)),
]

with Image.open(src_path) as src:
    for filename, size, fmt, bg_color in targets:
        mode = "RGBA" if fmt == "PNG" else "RGB"
        fitted = ImageOps.contain(src.convert(mode), size, method=Image.Resampling.LANCZOS)

        canvas = Image.new(mode, size, bg_color)
        offset_x = (size[0] - fitted.width) // 2
        offset_y = (size[1] - fitted.height) // 2

        if mode == "RGBA":
            canvas.paste(fitted, (offset_x, offset_y), fitted)
        else:
            canvas.paste(fitted, (offset_x, offset_y))

        save_path = out_dir / filename
        if fmt == "JPEG":
            canvas.save(save_path, format=fmt, quality=90)
        else:
            canvas.save(save_path, format=fmt)

        print(f"Готово: {save_path.name} -> {canvas.size}, режим {canvas.mode}")