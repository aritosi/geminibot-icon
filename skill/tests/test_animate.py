import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

BASE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
  <title>animated test</title>
  <g id="subject"><rect id="body" width="10" height="10" fill="#123456"/></g>
  <g id="eyes"><rect width="4" height="4" fill="#00ff00"/></g>
</svg>"""


class AnimateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.src = self.dir / "base.svg"
        self.src.write_text(BASE)

    def tearDown(self):
        self.tmp.cleanup()

    def run_anim(self, *presets, target="subject"):
        import subprocess
        out = self.dir / "out.svg"
        cmd = [sys.executable, str(ROOT / "scripts/svg_animate.py"), str(self.src), "--out", str(out), "--target", target]
        for p in presets:
            cmd += ["--preset", p]
        subprocess.run(cmd, check=True, capture_output=True)
        return out.read_text()

    def test_blink_targets_eyes(self):
        out = self.run_anim("blink", target="eyes")
        ET.fromstring(out)
        self.assertIn("@keyframes blink", out)
        self.assertIn("#eyes", out)
        self.assertIn("prefers-reduced-motion", out)

    def test_combo_sets_both_animations(self):
        out = self.run_anim("combo")
        self.assertIn("#eyes { animation: blink", out)
        self.assertIn("#subject { animation: float", out)

    def test_draw_sets_dash_animation(self):
        out = self.run_anim("draw", target="subject")
        self.assertIn("stroke-dasharray: 1", out)

    def test_hover_injects_guarded_js(self):
        out = self.run_anim("hover")
        self.assertIn("<script", out)
        self.assertIn("prefers-reduced-motion", out)
        ET.fromstring(out)

    def test_wrap_fill_creates_group(self):
        import subprocess
        out = self.dir / "wrapped.svg"
        subprocess.run([
            sys.executable, str(ROOT / "scripts/svg_animate.py"), str(self.src),
            "--out", str(out), "--preset", "blink", "--target", "eyes",
            "--wrap-fill", "#00ff00",
        ], check=True, capture_output=True)
        text = out.read_text()
        self.assertIn('id="eyes"', text)
        self.assertEqual(text.count('fill="#00ff00"'), 1)


if __name__ == "__main__":
    unittest.main()
