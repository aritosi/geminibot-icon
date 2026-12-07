import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

VALID = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">
  <title>ok</title><rect width="10" height="10" fill="#111"/>
  <circle cx="5" cy="5" r="2" fill="#f00"/>
</svg>"""


class LintTests(unittest.TestCase):
    def setUp(self):
        import tempfile
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text):
        path = self.dir / name
        path.write_text(text)
        return path

    def test_clean_svg_passes(self):
        import svg_lint
        rep = svg_lint.lint(self.write("ok.svg", VALID), allow_script=False)
        self.assertEqual(rep["errors"], [])
        self.assertEqual(rep["checks"]["paths"], 0)

    def test_base64_raster_rejected(self):
        import svg_lint
        svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1"><image href="data:image/png;base64,AAAA"/></svg>'
        rep = svg_lint.lint(self.write("bad.svg", svg), allow_script=False)
        self.assertTrue(any("embedded raster" in e for e in rep["errors"]))

    def test_external_reference_rejected(self):
        import svg_lint
        svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1"><image href="https://x.test/a.png"/></svg>'
        rep = svg_lint.lint(self.write("ext.svg", svg), allow_script=False)
        self.assertTrue(any("external reference" in e for e in rep["errors"]))

    def test_duplicate_ids(self):
        import svg_lint
        svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1"><g id="a"/><g id="a"/></svg>'
        rep = svg_lint.lint(self.write("dup.svg", svg), allow_script=False)
        self.assertTrue(any("duplicate ids" in e for e in rep["errors"]))

    def test_script_warns_by_default(self):
        import svg_lint
        svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1"><script>1</script></svg>'
        rep = svg_lint.lint(self.write("js.svg", svg), allow_script=False)
        self.assertTrue(any("<script>" in w for w in rep["warnings"]))


if __name__ == "__main__":
    unittest.main()
