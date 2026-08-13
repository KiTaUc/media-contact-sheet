from __future__ import annotations

import argparse
import json
import math
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}
VIDEO_SUFFIXES = {".mp4", ".mov", ".mkv", ".webm"}


def font_for(size: int):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default()


def media_in(directory: Path) -> list[Path]:
    supported = IMAGE_SUFFIXES | VIDEO_SUFFIXES
    return [item for item in sorted(directory.iterdir()) if item.is_file() and item.suffix.lower() in supported]


def images_in(directory: Path) -> list[Path]:
    """Совместимый помощник для скриптов, которым нужны только изображения."""
    return [item for item in media_in(directory) if item.suffix.lower() in IMAGE_SUFFIXES]


def video_metadata(source: Path, ffprobe: str = "ffprobe") -> dict[str, str]:
    command = [ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "json", str(source)]
    completed = subprocess.run(command, check=True, text=True, capture_output=True, timeout=20)
    data = json.loads(completed.stdout)
    stream = (data.get("streams") or [{}])[0]
    duration = float((data.get("format") or {}).get("duration") or 0)
    return {"width": str(stream.get("width") or "?"), "height": str(stream.get("height") or "?"), "duration": f"{duration:.1f}s"}


def video_frame(source: Path, target: Path, ffmpeg: str = "ffmpeg") -> Path:
    command = [ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-ss", "00:00:01", "-i", str(source), "-frames:v", "1", "-y", str(target)]
    subprocess.run(command, check=True, text=True, capture_output=True, timeout=30)
    if not target.exists():
        raise RuntimeError("FFmpeg не создал кадр превью")
    return target


def thumbnail_and_label(source: Path, temporary: Path, thumb_size: tuple[int, int], ffmpeg: str, ffprobe: str) -> tuple[Image.Image, str]:
    if source.suffix.lower() in IMAGE_SUFFIXES:
        with Image.open(source) as opened:
            image = ImageOps.exif_transpose(opened).convert("RGB")
            label = f"изображение · {image.width}×{image.height}"
            return ImageOps.fit(image, thumb_size, Image.Resampling.LANCZOS), label
    metadata = video_metadata(source, ffprobe)
    frame = video_frame(source, temporary / f"{source.stem}.jpg", ffmpeg)
    with Image.open(frame) as opened:
        image = ImageOps.exif_transpose(opened).convert("RGB")
        label = f"видео · {metadata['width']}×{metadata['height']} · {metadata['duration']}"
        return ImageOps.fit(image, thumb_size, Image.Resampling.LANCZOS), label


def create_sheet(files: list[Path], output: Path, columns: int = 4, thumb_size: tuple[int, int] = (260, 180), ffmpeg: str = "ffmpeg", ffprobe: str = "ffprobe") -> tuple[int, int]:
    if not files:
        raise ValueError("В папке нет поддерживаемых изображений или видео")
    padding, label_height = 22, 66
    rows = math.ceil(len(files) / columns)
    width = padding + columns * (thumb_size[0] + padding)
    height = padding + rows * (thumb_size[1] + label_height + padding)
    sheet = Image.new("RGB", (width, height), "#121826")
    draw, font, metadata_font = ImageDraw.Draw(sheet), font_for(16), font_for(13)
    with tempfile.TemporaryDirectory(prefix="media-contact-sheet-") as temporary_dir:
        temporary = Path(temporary_dir)
        for index, file in enumerate(files):
            thumb, metadata = thumbnail_and_label(file, temporary, thumb_size, ffmpeg, ffprobe)
            col, row = index % columns, index // columns
            x = padding + col * (thumb_size[0] + padding)
            y = padding + row * (thumb_size[1] + label_height + padding)
            sheet.paste(thumb, (x, y))
            draw.text((x, y + thumb_size[1] + 8), file.name[:30], fill="#e8eef9", font=font)
            draw.text((x, y + thumb_size[1] + 31), metadata, fill="#9ab0cf", font=metadata_font)
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output)
    return sheet.size


def main() -> None:
    parser = argparse.ArgumentParser(description="Создать контактный лист из изображений и видео выбранной папки")
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--columns", type=int, default=4)
    parser.add_argument("--ffmpeg", default="ffmpeg", help="Путь к исполняемому файлу FFmpeg")
    parser.add_argument("--ffprobe", default="ffprobe", help="Путь к исполняемому файлу FFprobe")
    args = parser.parse_args()
    if args.columns < 1:
        parser.error("Число колонок должно быть больше нуля")
    size = create_sheet(media_in(args.input_dir), args.output, args.columns, ffmpeg=args.ffmpeg, ffprobe=args.ffprobe)
    print(f"Готово: {args.output} · {size[0]}×{size[1]}")


if __name__ == "__main__":
    main()
