import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from media_contact_sheet import create_sheet, media_in, thumbnail_and_label


class ContactSheetTests(unittest.TestCase):
    def test_creates_sheet_for_images_and_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ["a.jpg", "b.png", "c.jpg"]:
                Image.new("RGB", (120, 80), "teal").save(root / name)
            (root / "ignore.txt").write_text("x")
            output = root / "sheet.jpg"
            size = create_sheet(media_in(root), output, columns=2, thumb_size=(60, 40))
            self.assertEqual(size, (186, 278))
            self.assertTrue(output.exists())

    def test_video_thumbnail_uses_frame_and_video_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, frame = root / "clip.mp4", root / "frame.jpg"
            source.write_bytes(b"placeholder")
            Image.new("RGB", (100, 50), "purple").save(frame)
            with patch("media_contact_sheet.video_metadata", return_value={"width": "100", "height": "50", "duration": "2.0s"}), patch("media_contact_sheet.video_frame", return_value=frame):
                thumb, metadata = thumbnail_and_label(source, root, (50, 50), "ffmpeg", "ffprobe")
            self.assertEqual(thumb.size, (50, 50))
            self.assertEqual(metadata, "видео · 100×50 · 2.0s")


if __name__ == "__main__":
    unittest.main()
