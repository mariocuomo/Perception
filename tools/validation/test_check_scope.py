import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from check_scope import changed_paths, load_policy, scope_errors


class ScopeTests(unittest.TestCase):
    def setUp(self):
        self.policy = {
            "maintainers": ["maintainer"],
            "contributors": {"contributor": ["connectors/mycustom/"]},
        }

    def test_allowed_folder_and_case_insensitive_login(self):
        self.assertEqual(scope_errors(
            self.policy, "Contributor",
            ["connectors/mycustom/README.md", "connectors/mycustom/tests/test.py"],
        ), [])

    def test_other_paths_and_prefix_lookalikes_are_rejected(self):
        paths = [
            "connectors/mycustom-other/run.py", "connectors/other/run.py",
            ".github/contributor-access.json", ".github/workflows/folder-scope.yml",
        ]
        self.assertEqual(len(scope_errors(self.policy, "contributor", paths)), 4)

    def test_unassigned_authors_fail_closed_and_maintainers_can_edit_controls(self):
        self.assertTrue(scope_errors(self.policy, "unknown", []))
        self.assertEqual(scope_errors(
            self.policy, "MAINTAINER", [".github/contributor-access.json"],
        ), [])

    def test_invalid_policies_are_rejected(self):
        invalid = [
            {"maintainers": [], "contributors": {"person": [folder]}}
            for folder in (
                "", "/connectors/", "../", "connectors/../", "connectors/*/",
                "connectors\\mycustom/", "connectors//mycustom/",
                ".github/", "tools/", "tools/validation/", ".githooks/",
                "connectors/mycustom",
            )
        ]
        invalid.extend([
            {"maintainers": [], "contributors": {"person": []}},
            {"maintainers": [], "contributors": {"person": "connectors/mycustom/"}},
            {"maintainers": ["Person"], "contributors": {"person": ["connectors/"]}},
            {"maintainers": "person", "contributors": {}},
            {},
        ])
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "policy.json"
            for data in invalid:
                with self.subTest(data=data):
                    path.write_text(json.dumps(data), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_policy(path)

    def test_valid_and_empty_policies(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "policy.json"
            for data in (self.policy, {"maintainers": [], "contributors": {}}):
                path.write_text(json.dumps(data), encoding="utf-8")
                self.assertEqual(load_policy(path), data)

    def test_diff_disables_rename_detection_and_preserves_unusual_filenames(self):
        result = subprocess.CompletedProcess(
            [], 0,
            stdout=b"connectors/mycustom/old.py\0scripts/new.py\0docs/line\nbreak.md\0",
        )
        with patch("check_scope.subprocess.run", return_value=result) as run:
            paths = changed_paths("base", "head")
        self.assertEqual(paths, [
            "connectors/mycustom/old.py", "scripts/new.py", "docs/line\nbreak.md",
        ])
        self.assertIn("--no-renames", run.call_args.args[0])
        self.assertEqual(len(scope_errors(self.policy, "contributor", paths)), 2)

    def test_real_git_diff_checks_deletions_and_both_sides_of_renames(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)

            def git(*args):
                return subprocess.run(
                    ["git", "-c", "user.name=Scope test",
                     "-c", "user.email=scope-test@example.invalid", *args],
                    cwd=root, check=True, stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                ).stdout.decode().strip()

            git("init")
            allowed = root / "connectors" / "mycustom"
            allowed.mkdir(parents=True)
            docs = root / "docs"
            docs.mkdir()
            (allowed / "original.txt").write_text("rename content", encoding="utf-8")
            (docs / "deleted.txt").write_text("delete content", encoding="utf-8")
            git("add", ".")
            git("commit", "-m", "Base fixture")
            base = git("rev-parse", "HEAD")
            (allowed / "original.txt").rename(docs / "renamed.txt")
            (docs / "deleted.txt").unlink()
            (allowed / "new.txt").write_text("new content", encoding="utf-8")
            git("add", "-A")
            git("commit", "-m", "Change fixture")
            paths = changed_paths(base, "HEAD", root)
            self.assertEqual(set(paths), {
                "connectors/mycustom/original.txt", "connectors/mycustom/new.txt",
                "docs/deleted.txt", "docs/renamed.txt",
            })
            self.assertEqual(len(scope_errors(self.policy, "contributor", paths)), 2)


if __name__ == "__main__":
    unittest.main()
