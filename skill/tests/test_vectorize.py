import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))


def make_art(path: Path) -> None:
    im = Image.new("RGB", (64, 64), (20, 24, 32))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, 56, 56], fill=(242, 127, 193))
    d.rectangle([16, 16, 48, 48], fill=(248, 228, 212))
    d.ellipse([22, 26, 30, 34], fill=(78, 127, 87))
    d.ellipse([34, 26, 42, 34], fill=(78, 127, 87))
    im.save(path)


class VectorizeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.png = self.dir / "art.png"
        make_art(self.png)

    def tearDown(self):
        self.tmp.cleanup()

    def test_pixel_mode_emits_rects(self):
        import vectorize
        svg = vectorize.pixel_svg(Image.open(self.png), 6, keep_bg=False)
        root = ET.fromstring(svg)
        rects = [e for e in root.iter() if e.tag.endswith("rect")]
        self.assertGreater(len(rects), 10)
        self.assertIn('shape-rendering="crispEdges"', svg)
        self.assertNotIn("data:image", svg)

    def test_trace_mode_layers_by_colour(self):
        try:
            import vtracer  # noqa: F401
        except ImportError:
            self.skipTest("vtracer not installed")
        import vectorize
        svg = vectorize.layer_by_colour(vectorize.trace(Image.open(self.png), "logo", 6))
        root = ET.fromstring(svg)
        self.assertTrue(any(e.tag.endswith("path") for e in root.iter()))
        self.assertIn("<title>", svg)
        self.assertIn('viewBox="0 0 64 64"', svg)

    def test_pixel_mode_drops_transparent(self):
        import vectorize
        rgba = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
        rgba.putpixel((4, 4), (255, 0, 0, 255))
        svg = vectorize.pixel_svg(rgba, 2, keep_bg=False)
        self.assertEqual(svg.count("<rect"), 1)


if __name__ == "__main__":
    unittest.main()
