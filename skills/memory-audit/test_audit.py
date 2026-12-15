import os, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import audit


class Audit(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.mem = self.root / "projects" / "-p" / "memory"
        self.mem.mkdir(parents=True)

    def write(self, name, text):
        (self.mem / name).write_text(text)

    def test_index_problems(self):
        self.write("MEMORY.md", "- [A](a.md) x\n- [Gone](gone.md) x\n")
        self.write("a.md", "see [[b]] and [[nope]], TOML `[[project]]`")
        self.write("b.md", "x")
        self.assertEqual(audit.index_problems(self.mem), [
            "index line without a file: gone.md", "file not in the index: b.md", "broken link in a.md: nope"])

    def test_refs(self):
        text = "https://github.com/o/r/pull/1, o/r#2, o/r#1, #3 and https://github.com/o/r/issues/4"
        self.assertEqual(audit.refs(text), {("o/r", 1), ("o/r", 2), ("o/r", 4)})

    def test_paths(self):
        w = Path.home() / "ws"
        text = f"`~/ws/a/b.md`, {w}/c. Not ~/ws/tmp-* nor ~/ws/<repo>/x nor ~/other/d"
        self.assertEqual(audit.paths(text, w), {w / "a/b.md", w / "c"})

    def test_backup(self):
        self.write("a.md", "x")
        dest = self.root / "backup"
        with mock.patch.object(audit, "CONFIG", self.root):
            audit.backup(self.root / "projects", dest)
            self.assertEqual((dest / "projects/-p/memory/a.md").read_text(), "x")
            with self.assertRaises(FileExistsError):
                audit.backup(self.root / "projects", dest)

    def test_empty_backup_fails(self):
        with mock.patch.object(audit, "CONFIG", self.root), self.assertRaises(SystemExit):
            audit.backup(self.root / "projects", self.root / "backup")


if __name__ == "__main__":
    unittest.main()
