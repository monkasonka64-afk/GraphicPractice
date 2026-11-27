from pathlib import Path
from PIL import Image, ImageDraw

BASE_DIR = Path(__file__).resolve().parent
SRC_PATH = BASE_DIR / "source" / "логотип.png"
OUT_DIR = BASE_DIR / "output"
OUT_DIR.mkdir(exist_ok=True)


def remove_outer_white_bg(src, dst, tolerance: int = 35) -> Image.Image:
    """Удаляет внешний белый фон от краёв изображения, сохраняя белый текст внутри логотипа."""
    with Image.open(src) as img:
        rgba = img.convert("RGBA")

    w, h = rgba.size
    # Временная маска заливки: закрасим внешний фон ярким маркером
    work = rgba.convert("RGB")
    marker = (255, 0, 255)

    # Запускаем заливку из четырёх углов, если там светлый фон
    corners = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]
    for cx, cy in corners:
        r, g, b = work.getpixel((cx, cy))
        if r > 255 - tolerance and g > 255 - tolerance and b > 255 - tolerance:
            ImageDraw.floodfill(work, (cx, cy), marker, thresh=tolerance)

    orig_pixels = list(rgba.getdata())
    work_pixels = list(work.getdata())
    result_pixels = []

    for (r, g, b, a), (wr, wg, wb) in zip(orig_pixels, work_pixels):
        if (wr, wg, wb) == marker:
            result_pixels.append((r, g, b, 0))
        else:
            result_pixels.append((r, g, b, a))

    rgba.putdata(result_pixels)
    dst_path = Path(dst)
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    rgba.save(dst_path, format="PNG")
    return rgba


def overlay_on_background(logo_rgba: Image.Image, bg_color: tuple[int, int, int], dst) -> Path:
    bg = Image.new("RGB", logo_rgba.size, bg_color)
    bg.paste(logo_rgba, (0, 0), logo_rgba)
    dst_path = Path(dst)
    bg.save(dst_path, format="PNG")
    return dst_path


logo_rgba = remove_outer_white_bg(SRC_PATH, OUT_DIR / "logo_transparent.png", tolerance=45)
print("Сохранён логотип с прозрачным внешним фоном: logo_transparent.png")

for name, color in {
    "red": (220, 38, 38),
    "blue": (37, 99, 235),
    "black": (15, 15, 18),
}.items():
    out_file = OUT_DIR / f"logo_on_{name}.png"
    overlay_on_background(logo_rgba, color, out_file)
    print(f"Готово: {out_file.name}")