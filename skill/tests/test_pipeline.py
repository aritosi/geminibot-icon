import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_style_analyze_palette(self):
        import style_analyze
        from PIL import Image, ImageDraw
        img = Image.new("RGB", (80, 80), (15, 18, 24))
        d = ImageDraw.Draw(img)
        d.rectangle([10, 10, 70, 70], fill=(240, 220, 180))
        d.ellipse([30, 30, 50, 50], fill=(80, 130, 90))
        path = self.dir / "ref.png"
        img.save(path)
        rep = style_analyze.analyze_image(path, 6)
        self.assertEqual(rep["size"], [80, 80])
        self.assertGreaterEqual(len(rep["palette"]), 2)
        self.assertIn("assessment", rep)
        self.assertRegex(rep["background"], r"^#[0-9a-f]{6}$")

    def test_variants_from_spec(self):
        spec = {
            "name": "Test", "index": 1, "total": 10, "mood": "ice",
            "grid": {"cols": 4, "rows": 4},
            "palette": {"A": "#f27fc2", "B": "#09090f"},
            "rows": ["AAAA"] * 4,
        }
        spec_path = self.dir / "spec.json"
        spec_path.write_text(__import__("json").dumps(spec))
        outdir = self.dir / "variants"
        subprocess.run([
            sys.executable, str(ROOT / "scripts/variants.py"), "--spec", str(spec_path),
            "--moods", "ice,ember", "--outdir", str(outdir),
        ], check=True, capture_output=True)
        made = sorted(outdir.glob("*.svg"))
        self.assertEqual(len(made), 2)
        for path in made:
            ET.fromstring(path.read_text())

    def test_qa_pass_and_blank_fail(self):
        good = self.dir / "good.svg"
        good.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><title>g</title><rect width="20" height="20" fill="#123456"/><circle cx="10" cy="10" r="6" fill="#fff"/></svg>')
        blank = self.dir / "blank.svg"
        blank.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><title>b</title><rect width="20" height="20" fill="#123456"/></svg>')
        import svg_export
        if not svg_export.find_rasterizer():
            self.skipTest("no rasterizer")
        p = subprocess.run([sys.executable, str(ROOT / "scripts/qa_check.py"), str(good), "--strict"],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        p = subprocess.run([sys.executable, str(ROOT / "scripts/qa_check.py"), str(blank), "--strict"],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("blank", p.stdout.lower())


if __name__ == "__main__":
    unittest.main()
