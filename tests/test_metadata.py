import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

class MetadataTest(unittest.TestCase):
    def test_metadata(self):
        info = json.loads((ROOT / "mod/info.json").read_text())
        self.assertEqual(info["name"], ROOT.name)
        self.assertTrue(info["version"])
        self.assertTrue(info["factorio_version"])
        self.assertTrue((ROOT / "mod/LICENSE").is_file())

if __name__ == "__main__":
    unittest.main()
