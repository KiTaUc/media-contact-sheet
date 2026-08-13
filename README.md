# Media Contact Sheet

**Media Contact Sheet** создаёт одну обзорную картинку из изображений и видео выбранной папки. На листе видны миниатюры, имена файлов и метаданные кадра: для изображений — размер, для видео — размер и длительность.

## Запуск

```bash
python -m pip install -r requirements.txt
python src/media_contact_sheet.py ./photos ./output/contact-sheet.jpg --columns 4
```

Исходные файлы не изменяются. Поддерживаются JPG, PNG, WebP, MP4, MOV, MKV и WebM. Для видео требуется установленный локально FFmpeg/FFprobe; инструмент безопасно извлекает один кадр во временную папку и удаляет его после формирования листа.
