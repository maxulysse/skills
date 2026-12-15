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
            "index line without a file: gone.md", "file not in the index: b.md", "link to no memory in a.md: nope"])

    def test_pointers_to_other_folders(self):
        other = self.root / "projects" / "-q" / "memory"
        other.mkdir(parents=True)
        (other / "shared.md").write_text("x")
        self.write("MEMORY.md", f"- [S]({other}/shared.md)\n- [D]({other}/dead.md)\n- [A](./a.md)\n- [W](https://x.y/z.md)\n")
        self.write("a.md", "x")
        self.assertEqual(audit.index_problems(self.mem), [f"dead pointer to another folder: {other}/dead.md"])

    def test_links_by_name_and_fenced_code(self):
        self.write("MEMORY.md", "- [A](a.md)\n- [B](b.md)\n")
        self.write("a.md", "see [[slug]]\n```toml\n[[project]]\n```\n[[later]]")
        self.write("b.md", "---\nname: slug\n---\n")
        self.assertEqual(audit.index_problems(self.mem), ["link to no memory in a.md: later"])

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

    def test_backup_takes_nested_and_linked_files(self):
        topics = self.root / "projects" / "-nested" / "memory" / "topics"
        topics.mkdir(parents=True)
        (topics / "t.md").write_text("t")
        (self.mem / "linked").symlink_to(topics)
        dest = self.root / "backup"
        with mock.patch.object(audit, "CONFIG", self.root):
            audit.backup(self.root / "projects", dest)
        self.assertEqual((dest / "projects/-nested/memory/topics/t.md").read_text(), "t")
        self.assertEqual((dest / "projects/-p/memory/linked/t.md").read_text(), "t")

    def test_backup_stops_on_what_it_cannot_copy(self):
        for name, target in (("gone.md", "/nope/x"), ("loop", self.mem)):
            link = self.mem / name
            link.symlink_to(target)
            with self.subTest(name), mock.patch.object(audit, "CONFIG", self.root), self.assertRaises(SystemExit):
                audit.backup(self.root / "projects", self.root / f"backup-{name}")
            link.unlink()

    def test_empty_backup_fails(self):
        with mock.patch.object(audit, "CONFIG", self.root), self.assertRaises(SystemExit):
            audit.backup(self.root / "projects", self.root / "backup")


if __name__ == "__main__":
    unittest.main()
