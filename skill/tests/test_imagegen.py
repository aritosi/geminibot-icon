import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))


class ImageGenTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_detect_shape(self):
        import image_gen
        cap = image_gen.detect()
        self.assertIn("api_keys", cap)
        self.assertIn("available", cap)
        self.assertIn("fallback", cap)

    def test_prompt_builder(self):
        import image_gen
        analysis = {"file": "ref.png", "background": "#101418",
                    "palette": [{"hex": "#E7CB9C"}, {"hex": "#4E7F57"}]}
        prompt = image_gen.build_prompt("blonde character portrait", "flat", analysis, "1024x1024")
        self.assertIn("flat vector illustration", prompt["prompt"])
        self.assertIn("#E7CB9C", prompt["prompt"])
        self.assertIn("watermark", prompt["negative_prompt"])
        self.assertEqual(prompt["size"], "1024x1024")

    def test_generate_requires_consent(self):
        prompt = self.dir / "p.json"
        prompt.write_text(json.dumps({"prompt": "x", "size": "1024x1024"}))
        p = subprocess.run([
            sys.executable, str(ROOT / "scripts/image_gen.py"), "generate",
            "--prompt", str(prompt), "--out", str(self.dir / "x.png"),
        ], capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("allow-network", p.stderr + p.stdout)


if __name__ == "__main__":
    unittest.main()
