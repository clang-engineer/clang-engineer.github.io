import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("audit", Path(__file__).with_name("audit-tool-coverage.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class CoverageTest(unittest.TestCase):
    def test_repo_normalization(self):
        self.assertEqual(audit.repo_id("https://github.com/Owner/Repo.git"), "owner/repo")
        self.assertEqual(audit.repo_id("https://github.com/Owner/Repo/wiki"), "owner/repo")
        self.assertIsNone(audit.repo_id("https://github.com/topics/cli"))
        self.assertIsNone(audit.repo_id("https://example.com/owner/repo"))

    def test_coverage(self):
        catalog = {"tool_map": {"categories": [
            {"id": "a", "commands": [{"name": "rg"}, {"name": "grep"}, {"name": "other", "url": "https://github.com/o/other"}],
             "relations": [{"to": "rg", "url": "https://github.com/O/RG"}]},
            {"id": "b", "commands": [{"name": "rg", "url": "https://github.com/o/rg"}]}
        ]}}
        def item(name, stars):
            return {"url": "https://github.com/o/" + name, "stars": stars}
        rankings = {"categories": [
            {"id": "x", "items": [item("rg", 2000), item("new", 3000), item("small", 99)]},
            {"id": "y", "items": [item("rg", 2000)]},
        ]}
        result = audit.audit(catalog, rankings)
        self.assertEqual(result["matched"][0]["devkit_categories"], ["a", "b"])
        self.assertEqual(result["devkit_only"][0]["repo"], "o/other")
        self.assertEqual([x["repo"] for x in result["ranking_only_candidates"]], ["o/new"])
        self.assertEqual(result["unresolved_devkit"], [{"category": "a", "name": "grep"}])
        self.assertEqual(len(result["multi_category_rankings"]), 1)
        self.assertFalse(result["duplicate_entries"])
        rankings["categories"][0]["items"].append(item("rg", 2000))
        self.assertEqual(len(audit.audit(catalog, rankings)["duplicate_entries"]), 1)


if __name__ == "__main__":
    unittest.main()
