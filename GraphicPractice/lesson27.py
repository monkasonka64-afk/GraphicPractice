from pathlib import Path
from typing import List
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent
ICONS_DIR = BASE_DIR / "assets" / "icons"
SPRITE_PATH = BASE_DIR / "assets" / "sprite.png"
OUT_DIR = BASE_DIR / "output"
OUT_DIR.mkdir(parents=True, exist_ok=True)

ICON_NAMES: List[str] = ["home", "settings", "user", "search", "exit"]
ICON_SIZE: int = 48


# --- Задача 27.1: Склейка 5 иконок 48x48 в один спрайт 240x48 ---
def build_sprite(
    icon_names: List[str] = ICON_NAMES,
    icons_dir: Path = ICONS_DIR,
    dst: Path = SPRITE_PATH,
    size: int = ICON_SIZE,
) -> Image.Image:
    """Склеивает иконки заданного размера в горизонтальный спрайт-лист."""
    sheet = Image.new("RGBA", (size * len(icon_names), size), (0, 0, 0, 0))

    for i, name in enumerate(icon_names):
        icon_path = icons_dir / f"{name}.png"
        with Image.open(icon_path) as raw_icon:
            icon = raw_icon.convert("RGBA")
            if icon.size != (size, size):
                icon = icon.resize((size, size), Image.Resampling.LANCZOS)
            sheet.paste(icon, (i * size, 0), icon)

    dst.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dst, format="PNG")
    return sheet


# --- Задача 27.2: Вырезание нужной иконки из спрайта через crop ---
def get_icon(
    sheet: Image.Image,
    index: int,
    size: int = ICON_SIZE,
) -> Image.Image:
    """Вырезает иконку по её порядковому индексу (0, 1, 2, ...) из горизонтального спрайта."""
    max_index = sheet.width // size - 1
    if index < 0 or index > max_index:
        raise IndexError(f"Индекс {index} вне диапазона [0..{max_index}]")

    left = index * size
    box = (left, 0, left + size, size)
    return sheet.crop(box)


def main() -> None:
    # 27.1: Создание спрайта assets/sprite.png (240x48)
    sprite = build_sprite()
    print(f"[27.1] Спрайт сохранён: {SPRITE_PATH} | Размер: {sprite.size}", flush=True)

    # 27.2: Проверка извлечения иконок по индексу через get_icon()
    loaded_sheet = Image.open(SPRITE_PATH).convert("RGBA")
    for idx, name in enumerate(ICON_NAMES):
        extracted = get_icon(loaded_sheet, index=idx, size=ICON_SIZE)
        check_path = OUT_DIR / f"sprite_extracted_{idx}_{name}.png"
        extracted.save(check_path, format="PNG")
        print(f"[27.2] Извлечена иконка [{idx}] '{name}' -> {check_path}", flush=True)


if __name__ == "__main__":
    main()