import importlib.util
import pathlib
import unittest
import tempfile

spec = importlib.util.spec_from_file_location("families", pathlib.Path(__file__).with_name("build-theme-families.py"))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class FamilyTests(unittest.TestCase):
    def test_family_matching(self):
        items = [{"id":"rose-pine/neovim","stars":500}, {"id":"rose-pine/rose-pine","stars":1000},
                 {"id":"folke/tokyonight.nvim","stars":800}]
        result = module.build(items, ["base16-rose-pine-dawn","base24-tokyo-night-storm","base16-rose-pine-unrelated"])
        self.assertEqual(result["families"]["rosepine"]["stars"],1000)
        self.assertEqual(result["schemes"]["base24-tokyo-night-storm"],"tokyonight")
        self.assertEqual(result["coverage"]["unmatched"],["base16-rose-pine-unrelated"])

    def test_discover_systems(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            for system in ("base16", "base24", "tinted8", "future"):
                directory = root / system
                directory.mkdir()
                (directory / "rose-pine.yaml").touch()
            schemes = module.discover_schemes(root)
            self.assertEqual(len(schemes), 4)
            result = module.build([{"id": "rose-pine/rose-pine", "stars": 100}], schemes)
            self.assertEqual(result["coverage"]["matched"], 4)

if __name__ == "__main__":
    unittest.main()
