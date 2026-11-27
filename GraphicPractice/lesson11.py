from pathlib import Path
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent
SRC_PATH = BASE_DIR / "source" / "фото.jpg"
OUT_DIR = BASE_DIR / "output"
OUT_DIR.mkdir(exist_ok=True)

ALLOWED_FORMATS = {"PNG", "JPG", "JPEG", "BMP", "GIF"}


def normalize_format(fmt: str) -> str:
    fmt_clean = fmt.strip().upper()
    if fmt_clean == "JPG":
        return "JPEG"
    return fmt_clean


def convert_image(src, dst_format: str, out_dir: Path = OUT_DIR) -> Path:
    """Конвертирует изображение src в допустимый формат dst_format."""
    fmt_clean = dst_format.strip().upper()
    if fmt_clean not in ALLOWED_FORMATS:
        raise ValueError(
            f"Недопустимый формат '{dst_format}'. Разрешены: {sorted(ALLOWED_FORMATS)}"
        )

    pil_format = normalize_format(fmt_clean)
    ext = "jpg" if fmt_clean in {"JPG", "JPEG"} else fmt_clean.lower()

    src_path = Path(src)
    out_dir.mkdir(parents=True, exist_ok=True)
    dst_path = out_dir / f"{src_path.stem}_converted.{ext}"

    with Image.open(src_path) as img:
        if pil_format == "JPEG":
            # Для JPEG нужен непрозрачный режим RGB (прозрачность накладываем на белый фон)
            if img.mode in ("RGBA", "LA") or ("transparency" in img.info):
                rgba_img = img.convert("RGBA")
                white_bg = Image.new("RGBA", rgba_img.size, (255, 255, 255, 255))
                composed = Image.alpha_composite(white_bg, rgba_img).convert("RGB")
            else:
                composed = img.convert("RGB")
            composed.save(dst_path, format="JPEG", quality=90)
        elif pil_format == "GIF":
            # GIF лучше сохранять в палитровом режиме P или RGB
            if img.mode not in ("P", "L"):
                img.convert("RGB").save(dst_path, format="GIF")
            else:
                img.save(dst_path, format="GIF")
        else:
            img.save(dst_path, format=pil_format)

    return dst_path


# --- Задача 11.1: Сохранение в PNG, JPG (quality=90), BMP, GIF и замер веса ---
print("=== Задача 11.1: Сравнение веса файлов ===")
formats_11_1 = [
    ("PNG", "task11_1.png", {"format": "PNG"}),
    ("JPG (quality=90)", "task11_1.jpg", {"format": "JPEG", "quality": 90}),
    ("BMP", "task11_1.bmp", {"format": "BMP"}),
    ("GIF", "task11_1.gif", {"format": "GIF"}),
]

with Image.open(SRC_PATH) as base_img:
    rgb_img = base_img.convert("RGB")
    for label, filename, save_kwargs in formats_11_1:
        file_path = OUT_DIR / filename
        if save_kwargs["format"] == "GIF":
            rgb_img.convert("P", palette=Image.Palette.ADAPTIVE).save(file_path, **save_kwargs)
        else:
            rgb_img.save(file_path, **save_kwargs)
        size_kb = file_path.stat().st_size / 1024
        print(f"{label:16} | {size_kb:8.2f} КБ | {file_path.name}")


# --- Задача 11.2: Воспроизведение ошибки RGBA -> JPEG и исправление белым фоном ---
print("\n=== Задача 11.2: Прозрачность и конвертация в JPEG ===")
rgba_test = Image.new("RGBA", (200, 120), (0, 0, 0, 0))
rgba_test.paste((220, 50, 50, 180), (40, 20, 160, 100))
rgba_path = OUT_DIR / "test_transparent.png"
rgba_test.save(rgba_path, format="PNG")

broken_jpg_path = OUT_DIR / "broken_rgba.jpg"
try:
    rgba_test.save(broken_jpg_path, format="JPEG", quality=90)
except OSError as err:
    print("Воспроизведена ошибка при прямом сохранении RGBA в JPEG:", err)

# Исправление через белый фон и convert("RGB")
white_canvas = Image.new("RGB", rgba_test.size, (255, 255, 255))
white_canvas.paste(rgba_test, mask=rgba_test.split()[3])
fixed_jpg_path = OUT_DIR / "fixed_white_bg.jpg"
white_canvas.save(fixed_jpg_path, format="JPEG", quality=90)
print("Исправленный файл сохранён:", fixed_jpg_path.name)


# --- Задача 11.3: Проверка функции convert_image ---
print("\n=== Задача 11.3: Проверка convert_image ===")
saved_png = convert_image(SRC_PATH, "PNG")
print("Успешно конвертировано в PNG:", saved_png.name)

try:
    convert_image(SRC_PATH, "WEBP")
except ValueError as err:
    print("Проверка недопустимого формата сработала:", err)