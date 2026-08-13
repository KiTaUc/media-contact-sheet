# Media Contact Sheet

**Media Contact Sheet** создаёт одну обзорную картинку из изображений выбранной папки. На листе видны миниатюры и имена файлов — это удобно для отбора кадров, передачи материалов клиенту и быстрой навигации по съёмке.

## Запуск

```bash
python -m pip install -r requirements.txt
python src/media_contact_sheet.py ./photos ./output/contact-sheet.jpg --columns 4
```

Исходные изображения не изменяются. Поддерживаются JPG, PNG и WebP.
