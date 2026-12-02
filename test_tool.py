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


if __name__ == "__main__":
    unittest.main()
