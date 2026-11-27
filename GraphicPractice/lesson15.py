from pathlib import Path
from PIL import Image, ImageOps

BASE_DIR = Path(__file__).resolve().parent
# Используем уже готовый логотип с прозрачным фоном из output или исходник из source
CANDIDATE_SOURCES = [
    BASE_DIR / "output" / "logo_transparent.png",
    BASE_DIR / "source" / "logo.png",
    BASE_DIR / "source" / "логотип.png",
]

SRC_PATH = next((p for p in CANDIDATE_SOURCES if p.exists()), CANDIDATE_SOURCES[0])
ASSETS_DIR = BASE_DIR / "assets"
ASSETS_DIR.mkdir(exist_ok=True)
ICO_PATH = ASSETS_DIR / "app.ico"

SIZES = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]


def make_square_with_alpha(img: Image.Image) -> Image.Image:
    """Вписывает изображение в квадрат со стороной max(w, h) и прозрачными полями."""
    rgba = img.convert("RGBA")
    side = max(rgba.width, rgba.height)
    fitted = ImageOps.contain(rgba, (side, side), method=Image.Resampling.LANCZOS)

    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    offset_x = (side - fitted.width) // 2
    offset_y = (side - fitted.height) // 2
    square.paste(fitted, (offset_x, offset_y), fitted)
    return square


# Задачи 15.1 и 15.2: квадратный холст с прозрачными полями и сохранение в ICO
with Image.open(SRC_PATH) as raw_img:
    square_logo = make_square_with_alpha(raw_img)
    # Масштабируем до максимального размера (256x256) перед упаковкой в ICO
    base_icon = square_logo.resize((256, 256), Image.Resampling.LANCZOS)
    base_icon.save(ICO_PATH, format="ICO", sizes=SIZES)

print(f"Иконка сохранена: {ICO_PATH}")

# Задача 15.3: открытие ICO и вывод доступных размеров
with Image.open(ICO_PATH) as ico_img:
    print("Формат файла:", ico_img.format)
    print("Размер по умолчанию:", ico_img.size)
    print("Доступные размеры (img.info['sizes']):", sorted(ico_img.info.get("sizes", [])))