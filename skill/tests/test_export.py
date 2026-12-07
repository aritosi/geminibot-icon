import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><title>x</title><rect width="100" height="100" fill="#123456"/><circle cx="50" cy="50" r="20" fill="#f0f0f0"/></svg>'


class ExportTests(unittest.TestCase):
    def setUp(self):
        import svg_export
        if not svg_export.find_rasterizer():
            self.skipTest("no rasterizer available")
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.svg = self.dir / "art.svg"
        self.svg.write_text(SVG)

    def tearDown(self):
        self.tmp.cleanup()

    def test_png_and_webp(self):
        import subprocess
        outdir = self.dir / "out"
        subprocess.run([
            sys.executable, str(ROOT / "scripts/svg_export.py"), str(self.svg),
            "--outdir", str(outdir), "--sizes", "64", "--formats", "png,webp",
        ], check=True, capture_output=True)
        png = outdir / "art-64.png"
        webp = outdir / "art-64.webp"
        self.assertTrue(png.exists())
        self.assertTrue(webp.exists())
        from PIL import Image
        with Image.open(png) as im:
            self.assertEqual(im.size, (64, 64))
        with Image.open(webp) as im:
            self.assertEqual(im.format, "WEBP")

    def test_sheet(self):
        import subprocess
        outdir = self.dir / "out"
        sheet = self.dir / "sheet.png"
        subprocess.run([
            sys.executable, str(ROOT / "scripts/svg_export.py"), str(self.svg),
            "--outdir", str(outdir), "--sizes", "48", "--sheet", str(sheet),
        ], check=True, capture_output=True)
        self.assertTrue(sheet.exists())

    def test_sizes_are_honest(self):
        import svg_export
        from PIL import Image
        raster = svg_export.find_rasterizer()
        png = self.dir / "big.png"
        svg_export.rasterize(self.svg, png, 300, raster)
        with Image.open(png) as im:
            self.assertLessEqual(max(im.size), 302)


if __name__ == "__main__":
    unittest.main()
