from pathlib import Path
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent
image_path = BASE_DIR / "source" / "фото.jpg"

with Image.open(image_path) as img:
    print("Формат:", img.format)
    print("Размер:", img.size)
    print("Режим:", img.mode)