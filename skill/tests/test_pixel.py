import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))


class PixelRegressionTests(unittest.TestCase):
    def test_femi_spec_still_renders(self):
        import json
        import pixel_avatar_svg
        spec = json.loads((ROOT / "assets/avatars/femi.json").read_text())
        tokens = json.loads(pixel_avatar_svg.TOKENS_PATH.read_text())
        svg = pixel_avatar_svg.render(spec, tokens)
        root = ET.fromstring(svg)
        self.assertIn("045 / 200", svg)
        self.assertIn("Femi", svg)
        rects = [e for e in root.iter() if e.tag.endswith("rect")]
        self.assertGreater(len(rects), 50)
        self.assertNotIn("data:image", svg)
        self.assertIn('shape-rendering="crispEdges"', svg)

    def test_deterministic_output(self):
        import json
        import pixel_avatar_svg
        spec = json.loads((ROOT / "assets/avatars/mika.json").read_text())
        tokens = json.loads(pixel_avatar_svg.TOKENS_PATH.read_text())
        self.assertEqual(pixel_avatar_svg.render(spec, tokens), pixel_avatar_svg.render(spec, tokens))

    def test_sheet_mode(self):
        import json
        import pixel_avatar_svg
        specs = [json.loads((ROOT / f"assets/avatars/{n}.json").read_text())
                 for n in ("femi", "sapa")]
        tokens = json.loads(pixel_avatar_svg.TOKENS_PATH.read_text())
        svg = pixel_avatar_svg.render_sheet(specs, tokens)
        ET.fromstring(svg)
        self.assertEqual(svg.count("</g>"), svg.count("<g"))

    def test_all_example_svgs_are_valid(self):
        for path in sorted((ROOT / "assets/examples").glob("*.svg")):
            with self.subTest(path=path.name):
                ET.fromstring(path.read_text())


if __name__ == "__main__":
    unittest.main()
