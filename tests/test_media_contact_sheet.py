import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from media_contact_sheet import create_sheet, images_in
from PIL import Image

class ContactSheetTests(unittest.TestCase):
    def test_creates_sheet_for_images_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ["a.jpg", "b.png", "c.jpg"]: Image.new("RGB", (120, 80), "teal").save(root / name)
            (root / "ignore.txt").write_text("x")
            output = root / "sheet.jpg"; size = create_sheet(images_in(root), output, columns=2, thumb_size=(60, 40))
            self.assertEqual(size, (186, 230)); self.assertTrue(output.exists())

if __name__ == "__main__": unittest.main()
