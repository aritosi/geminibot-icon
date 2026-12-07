import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

VERBOSE = """<?xml version="1.0" encoding="UTF-8"?>
<!-- exported by a design tool -->
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100.0000 100.0000" width="100.0000" height="100.0000">
  <metadata><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"/></metadata>
  <g id="layer1" transform="translate(0.0000, 0.0000)">
    <path d="M 10.0000 10.0000 L 90.0000 10.0000 L 90.00000 90.00000 Z" fill="#ff0000" stroke-width="0.5000"/>
    <rect x="20.0000" y="20.0000" width="30.0000" height="30.0000" fill="#0000ff" opacity="1.0000"/>
  </g>
  <g></g>
  <g></g>
</svg>"""


class OptimizeTests(unittest.TestCase):
    def test_reduces_and_preserves(self):
        import svg_optimize
        out, rep = svg_optimize.optimize(VERBOSE, precision=2)
        self.assertTrue(rep["ok"])
        self.assertLess(len(out.encode()), rep["bytes_before"])
        self.assertLess(rep["bytes_after"], rep["bytes_before"])
        ET.fromstring(out)
        self.assertIn('id="layer1"', out)
        self.assertNotIn("<!--", out)
        self.assertNotIn("<metadata", out)

    def test_path_numbers_rounded(self):
        import svg_optimize
        out, _ = svg_optimize.optimize(VERBOSE, precision=1)
        self.assertIn("M 10 10", out)
        self.assertIn("L 90 90", out)
        self.assertNotIn("90.00000", out)
        self.assertIn('viewBox="0 0 100 100"', out)

    def test_keeps_text_content(self):
        import svg_optimize
        svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><text x="1.0000" y="2.0000">10.0000 / 200</text></svg>'
        out, _ = svg_optimize.optimize(svg, precision=1)
        self.assertIn("10.0000 / 200", out)
        self.assertIn('y="2"', out)


if __name__ == "__main__":
    unittest.main()
