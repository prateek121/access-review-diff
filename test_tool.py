import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class CommandTests(unittest.TestCase):
    def invoke(self, *files):
        with tempfile.TemporaryDirectory() as temp:
            paths = []
            for index, content in enumerate(files):
                path = Path(temp) / str(index)
                path.write_text(content, encoding="utf-8")
                paths.append(str(path))
            return subprocess.run([sys.executable, str(Path(__file__).with_name("tool.py")),
                                   *paths, *self.flags], capture_output=True, text=True, timeout=10)

    def result(self, code, *files):
        run = self.invoke(*files)
        self.assertEqual(run.returncode, code, run.stderr + run.stdout)
        if code == 2:
            self.assertTrue(run.stderr)
            self.assertFalse(run.stdout)
        else:
            return json.loads(run.stdout)

    flags = []
    header = "user,role\n"

    def test_changes(self):
        old = self.header + "sam,writer\nzoe,admin\n"
        new = self.header + "sam,reader\nabe,reader\n"
        self.assertEqual(self.result(1, old, new), {
            "added": [["abe", "reader"], ["sam", "reader"]],
            "removed": [["sam", "writer"], ["zoe", "admin"]]})

    def test_duplicate_and_quoted_values(self):
        row = '"Smith, Jane",reader\n'
        self.result(0, self.header + row, self.header + row * 2)

    def test_bad_csv(self):
        for value in ("user,user\n", self.header + "a,\n", self.header + "a,b,c\n"):
            with self.subTest(value=value):
                self.result(2, value, self.header)

    def test_count_only_changes_are_distinct_grants(self):
        self.flags = ["--counts-only"]
        old = self.header + "private,old-role\n"
        new = self.header + "private,new-role\n" * 2 + "private,other-role\n"
        self.assertEqual(self.result(1, old, new), {"added": 2, "removed": 1})
        self.assertEqual(self.result(0, old, old), {"added": 0, "removed": 0})

    def test_count_only_suppresses_error_details(self):
        self.flags = ["--counts-only"]
        result = self.invoke(self.header + "private,\n", self.header)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "error: unreadable or invalid access export\n")

    def test_quarterly_review_contract(self):
        examples = Path(__file__).parent / "examples"
        before, after = [(examples / filename).read_text() for filename in ("before.csv", "after.csv")]
        self.assertEqual(self.result(1, before, after), {"added": [["lee", "editor"]], "removed": []})
        self.flags = ["--counts-only"]
        self.assertEqual(self.result(1, before, after), {"added": 1, "removed": 0})


if __name__ == "__main__":
    unittest.main()
