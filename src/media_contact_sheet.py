from __future__ import annotations

import argparse
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}

def font_for(size: int):
    try: return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError: return ImageFont.load_default()

def images_in(directory: Path) -> list[Path]:
    return [item for item in sorted(directory.iterdir()) if item.is_file() and item.suffix.lower() in IMAGE_SUFFIXES]

def create_sheet(files: list[Path], output: Path, columns: int = 4, thumb_size: tuple[int, int] = (260, 180)) -> tuple[int, int]:
    if not files: raise ValueError("В папке нет поддерживаемых изображений")
    padding, label_height = 22, 42; rows = math.ceil(len(files) / columns)
    width = padding + columns * (thumb_size[0] + padding); height = padding + rows * (thumb_size[1] + label_height + padding)
    sheet = Image.new("RGB", (width, height), "#121826"); draw = ImageDraw.Draw(sheet); font = font_for(16)
    for index, file in enumerate(files):
        with Image.open(file) as source:
            thumb = ImageOps.fit(ImageOps.exif_transpose(source).convert("RGB"), thumb_size, Image.Resampling.LANCZOS)
        col, row = index % columns, index // columns; x = padding + col * (thumb_size[0] + padding); y = padding + row * (thumb_size[1] + label_height + padding)
        sheet.paste(thumb, (x, y)); draw.text((x, y + thumb_size[1] + 10), file.name[:30], fill="#e8eef9", font=font)
    output.parent.mkdir(parents=True, exist_ok=True); sheet.save(output); return sheet.size

def main() -> None:
    parser = argparse.ArgumentParser(description="Создать контактный лист из изображений папки")
    parser.add_argument("input_dir", type=Path); parser.add_argument("output", type=Path); parser.add_argument("--columns", type=int, default=4)
    args = parser.parse_args()
    if args.columns < 1: parser.error("Число колонок должно быть больше нуля")
    size = create_sheet(images_in(args.input_dir), args.output, args.columns); print(f"Готово: {args.output} · {size[0]}×{size[1]}")

if __name__ == "__main__": main()
