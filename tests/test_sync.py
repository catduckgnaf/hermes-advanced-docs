"""Sync behavior against small throwaway upstream repos. Run: python3 -m unittest discover -s tests"""
import contextlib
import importlib.util
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("sync", Path(__file__).parents[1] / "scripts/sync-docs.py")
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)

SUITE = {"plugins": [
    {"id": "one", "repo": "cat/multi", "path": "one",
     "shots": [{"src": "one/assets/shot.png", "alt": "a", "caption": "c"}]},
    {"id": "two", "repo": "cat/multi", "path": "two"},
    {"id": "solo", "repo": "cat/solo", "path": "."},
]}


class SyncTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.site, self.up = Path(tmp.name, "site"), Path(tmp.name, "up")
        self.put(self.site, "docs/.vitepress/suite.json", json.dumps(SUITE))
        for pid, folder in (("one", "multi/one"), ("two", "multi/two"), ("solo", "solo")):
            self.put(self.up, f"{folder}/plugin.yaml",
                     f'name: {pid}\nlabel: Plugin {pid}\nversion: 1.2.3\nrequires_hermes: ">=0.23.5"\n')
            self.put(self.up, f"{folder}/README.md", f"![b](assets/catalog-banner.png)\n\n# Plugin {pid}\n")
            self.put(self.up, f"{folder}/CHANGELOG.md", "# Changelog\n\n## 1.2.3\n")
            self.put(self.up, f"{folder}/assets/catalog-banner.png", "banner")
        self.put(self.up, "multi/one/assets/shot.png", "shot")
        for repo in ("multi", "solo"):
            self.commit(repo, init=True)

    def put(self, root, path, text):
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, "utf-8")

    def commit(self, repo, init=False):
        if init:
            subprocess.run(["git", "init", "-q"], cwd=self.up / repo, check=True)
        subprocess.run(["git", "add", "-A"], cwd=self.up / repo, check=True)
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c",
                        "commit.gpgsign=false", "commit", "-qm", "x", "--allow-empty"],
                       cwd=self.up / repo, check=True)

    def run_sync(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = sync.main(["--site", str(self.site), "--upstream", str(self.up), *args])
        return code, out.getvalue()

    def page(self, path):
        return (self.site / "docs" / path).read_text("utf-8")

    def readme(self, text, folder="multi/one"):
        self.put(self.up, f"{folder}/README.md", text)
        self.assertEqual(self.run_sync()[0], 0)
        return self.page("one/index.md" if folder == "multi/one" else "solo/index.md")

    def test_first_sync_then_no_drift(self):
        self.assertEqual(self.run_sync()[0], 0)
        plugin = json.loads((self.site / sync.GENERATED / "plugins.json").read_text())[0]
        self.assertEqual((plugin["version"], plugin["requires_hermes"]), ("1.2.3", ">=0.23.5"))
        self.assertNotIn("catalog-banner", self.page("one/index.md"))
        self.assertIn("# Plugin one changelog", self.page("one/changelog.md"))
        self.assertEqual(len(json.loads((self.site / sync.GENERATED / "upstream.json").read_text())), 2)
        code, out = self.run_sync("--check")
        self.assertEqual(code, 0, out)
        self.assertIn("NO DRIFT", out)

    def test_docs_follow_upstream_without_a_code_change(self):
        self.run_sync()
        self.put(self.up, "multi/one/docs/All Settings.md", "# Every setting\n")
        self.put(self.up, "multi/one/README.md", "# One\n[s](docs/All%20x.md) [t](docs/extra.md#a)\n")
        self.put(self.up, "multi/one/docs/extra.md", "# Extra\n[back](../README.md) ![i](../assets/shot.png)\n")
        self.assertEqual(self.run_sync("--check")[0], 1)
        self.assertEqual(self.run_sync()[0], 0)
        self.assertIn("(/one/guide/extra.md#a)", self.page("one/index.md"))
        self.assertIn("[back](/one/index.md) ![i](../images/one-assets-shot.png)", self.page("one/guide/extra.md"))
        pages = json.loads((self.site / sync.GENERATED / "plugins.json").read_text())[0]["pages"]
        self.assertEqual([p["title"] for p in pages], ["Plugin one", "Every setting", "Extra", "Plugin one changelog"])
        (self.up / "multi/one/docs/extra.md").unlink()
        self.assertEqual(self.run_sync()[0], 0)
        self.assertFalse((self.site / "docs/one/guide/extra.md").exists())
        self.assertFalse((self.site / "docs/one/images/one-assets-shot.png").exists())
        self.assertIn("https://github.com/cat/multi/blob/main/one/docs/extra.md#a", self.page("one/index.md"))

    def test_links(self):
        text = self.readme("# One\n[a](../two/) [b](../README.md) [c](#here) [`d`](tool.py) [e](https://x.test/a.md)\n"
                           "[f](https://github.com/cat/solo/blob/main/CHANGELOG.md) [![g](assets/shot.png)](../two/CHANGELOG.md)\n"
                           "<a href=\"../two/README.md#x\">h</a> <a href=\"../two/CHANGELOG.md\">j</a> <img src=\"assets/shot.png\">\n\n[i]: ../two\n")
        for part in ("[a](/two/index.md)", "[b](https://github.com/cat/multi/blob/main/README.md)", "[c](#here)",
                     "[`d`](https://github.com/cat/multi/blob/main/one/tool.py)", "[e](https://x.test/a.md)",
                     "[f](/solo/changelog.md)", "[![g](./images/one-assets-shot.png)](/two/changelog.md)",
                     'href="/hermes-advanced-docs/two/#x"', 'href="/hermes-advanced-docs/two/changelog"', 'src="./images/one-assets-shot.png"', "[i]: /two/index.md"):
            self.assertIn(part, text)

    def test_placeholders_are_escaped_outside_code_only(self):
        text = self.readme("# One\nrun <profile> and {{x}} <https://a.test> <br>\n`<id> [x](y.md)`\n\n"
                           "  ```sh\n  hermes -p <profile> [x](y.md)\n  ```\n")
        self.assertIn("run &lt;profile> and &#123;&#123;x&#125;&#125; <https://a.test> <br>", text)
        self.assertIn("`<id> [x](y.md)`", text)
        self.assertIn("  hermes -p <profile> [x](y.md)\n", text)

    def test_hand_edit_is_drift_and_is_undone(self):
        self.run_sync()
        before = self.page("solo/index.md")
        self.put(self.site, "docs/solo/index.md", "edited")
        self.assertEqual(self.run_sync("--check")[0], 1)
        self.assertEqual(self.run_sync()[0], 0)
        self.assertEqual(self.page("solo/index.md"), before)

    def test_commit_without_docs_change_is_not_drift(self):
        self.run_sync()
        lock = (self.site / sync.GENERATED / "upstream.json").read_text()
        self.commit("solo")
        self.assertIn("NO DRIFT", self.run_sync()[1])
        self.assertEqual((self.site / sync.GENERATED / "upstream.json").read_text(), lock)

    def test_missing_files(self):
        (self.up / "multi/one/assets/shot.png").unlink()
        code, out = self.run_sync()
        self.assertEqual(code, 0)
        self.assertIn("WARNING", out)
        (self.up / "solo/CHANGELOG.md").unlink()
        self.assertEqual(self.run_sync()[0], 2)
        self.assertTrue((self.site / "docs/solo/changelog.md").exists())


if __name__ == "__main__":
    unittest.main()
