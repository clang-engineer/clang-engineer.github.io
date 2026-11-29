import importlib.util
import json
import pathlib
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("families", pathlib.Path(__file__).with_name("build-theme-families.py"))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def repo(name, stars):
    return {"id": name, "stars": stars}


class FamilyTests(unittest.TestCase):
    def test_family_matching_and_contract(self):
        items = [repo("rose-pine/neovim", 500), repo("rose-pine/rose-pine", 1000),
                 repo("folke/tokyonight.nvim", 800)]
        schemes = ["base16-rose-pine-dawn", "base24-tokyo-night-storm",
                   "base16-rose-pine-unrelated", "base24-rose-pine-dawn",
                   "base16-rose-pine-dawn"]
        result = module.build(items, schemes)
        self.assertEqual(result["version"], 1)
        self.assertEqual(result["families"]["rosepine"], {
            "stars": 1000, "representative": "rose-pine/rose-pine",
            "repositories": ["rose-pine/rose-pine", "rose-pine/neovim"]})
        self.assertEqual(result["schemes"]["base24-tokyo-night-storm"], "tokyonight")
        self.assertEqual(result["groups"]["base16-rose-pine-unrelated"], "rosepineunrelated")
        self.assertEqual(result["labels"]["rosepine"], "Rose Pine")
        self.assertEqual(result["labels"]["tokyonight"], "Tokyo Night")
        self.assertEqual(result["coverage"], {
            "total": 4, "matched": 3, "unmatched": ["base16-rose-pine-unrelated"]})
        self.assertEqual(set(result["groups"]), set(schemes))
        self.assertTrue(all(result["groups"][scheme] == family
                            for scheme, family in result["schemes"].items()))

    def test_unmatched_groups_keep_variants_without_claiming_stars(self):
        schemes = ["base16-arroz-con-dulce", "base16-arroz-con-dulce-dark",
                   "base24-arroz-con-dulce-dark", "base16-gruvbox-material-dark-hard",
                   "base16-gruvbox-material-light-soft", "base16-nordfox",
                   "base16-nord", "base16-black-metal-bathory",
                   "base16-black-metal-dark-funeral"]
        result = module.build([repo("nordtheme/nord", 30), repo("morhetz/gruvbox", 100),
                               repo("metalelf0/black-metal-theme-neovim", 20)], schemes)
        groups = result["groups"]
        self.assertEqual({groups[x] for x in schemes[:3]}, {"arrozcondulce"})
        self.assertEqual({groups[x] for x in schemes[3:5]}, {"gruvboxmaterial"})
        self.assertEqual(groups["base16-nordfox"], "nordfox")
        self.assertEqual(groups["base16-nord"], "nord")
        self.assertEqual({groups[x] for x in schemes[-2:]}, {"blackmetal"})
        self.assertEqual(set(result["schemes"]), {
            "base16-nord", "base16-black-metal-bathory",
            "base16-black-metal-dark-funeral"})
        self.assertEqual(result["labels"]["gruvboxmaterial"], "Gruvbox Material")
        self.assertEqual(result["coverage"]["matched"], 3)

    def test_verified_ports_and_unrelated_name_collisions(self):
        items = [repo("mxcl/Chalk", 900), repo("0x20F/paris", 800),
                 repo("huyvohcmc/atlas.vim", 750), repo("fisheva/Eva-Theme", 720),
                 repo("samrap/outrun-theme-vscode", 710),
                 repo("ayu-theme/ayu-colors", 700), repo("Shatur/neovim-ayu", 200),
                 repo("whatyouhide/vim-gotham", 600),
                 repo("sindresorhus/hyper-snazzy", 500),
                 repo("nordtheme/nord", 400), repo("nordtheme/vim", 300),
                 repo("projekt0n/github-nvim-theme", 250)]
        schemes = ["base16-chalk", "base24-paris", "base16-atlas",
                   "base16-eva", "base16-outrun-dark", "base16-ayu-dark",
                   "base24-ayu-mirage", "base16-gotham", "base16-snazzy",
                   "base16-nord-light", "base16-github-dark-colorblind",
                   "base16-github-dark-dimmed", "base16-github-unrelated"]
        result = module.build(items, schemes)
        self.assertEqual(set(result["schemes"]), set(schemes[5:-1]))
        self.assertEqual(result["families"]["ayu"]["repositories"],
                         ["ayu-theme/ayu-colors", "Shatur/neovim-ayu"])
        self.assertEqual(result["families"]["nord"]["repositories"],
                         ["nordtheme/nord", "nordtheme/vim"])
        self.assertEqual(result["coverage"]["unmatched"],
                         sorted([*schemes[:5], schemes[-1]]))
        self.assertTrue({"chalk", "paris", "atlas", "eva", "outrun"}
                        .isdisjoint(result["families"]))

    def test_cli_uses_real_base16_and_base24_file_ids(self):
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp)
            for system, names in (("base16", ("rose-pine-dawn", "unmatched-dark")),
                                  ("base24", ("rose-pine-dawn",))):
                directory = root / system
                directory.mkdir()
                for name in names:
                    (directory / f"{name}.yaml").write_text('name: "placeholder"\n')
            rankings = root / "rankings.json"
            rankings.write_text(json.dumps({"categories": [
                {"id": "developer-color-themes",
                 "items": [repo("rose-pine/rose-pine", 200)]}]}))
            output = root / "theme-families.json"
            with patch("sys.argv", ["build-theme-families.py", str(rankings),
                                    str(root), str(output)]):
                module.main()
            result = json.loads(output.read_text())
            self.assertEqual(result["groups"]["base16-rose-pine-dawn"], "rosepine")
            self.assertEqual(result["groups"]["base24-rose-pine-dawn"], "rosepine")
            self.assertEqual(result["groups"]["base16-unmatched-dark"], "unmatched")
            self.assertEqual(result["coverage"]["total"], 3)
            self.assertEqual(result["coverage"]["matched"], 2)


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
