import json, os, subprocess, sys, tempfile, unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import survey


def git(repo, *a):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=repo,
                          capture_output=True, text=True, check=True).stdout.strip()


class BranchStatus(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp()
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "commit", "-q", "--allow-empty", "-m", "base")
        git(self.repo, "update-ref", "refs/remotes/origin/main", "HEAD")
        git(self.repo, "switch", "-q", "-c", "feat")
        git(self.repo, "commit", "-q", "--allow-empty", "-m", "pr work")
        self.pr_head = git(self.repo, "rev-parse", "HEAD")

    def status(self, base="main"):
        pr = [{"number": 1, "state": "MERGED", "headRefOid": self.pr_head, "baseRefName": base, "url": "u"}]
        real = survey.sh
        fake = lambda *a, cwd=None: json.dumps(pr) if a[0] == "gh" else real(*a, cwd=cwd)
        with mock.patch.object(survey, "sh", fake):
            return survey.branch_status(self.repo, "feat", {"origin": "o/r"})

    def test_merged(self):
        self.assertEqual(self.status(), "MERGED-OK u")

    def test_extra_commit(self):
        git(self.repo, "commit", "-q", "--allow-empty", "-m", "after merge")
        self.assertEqual(self.status(), "MERGED-EXTRA(1) u")

    def test_missing_base_is_not_safe(self):
        self.assertEqual(self.status(base="gone"), "UNKNOWN u")


class TestOutput(unittest.TestCase):
    def test_generic_names_need_nextflow(self):
        d = tempfile.mkdtemp()
        self.assertTrue(survey.is_test_output(d, ".nf-test"))
        self.assertFalse(survey.is_test_output(d, "work"))
        open(os.path.join(d, "nextflow.config"), "w").close()
        self.assertTrue(survey.is_test_output(d, "work"))


if __name__ == "__main__":
    unittest.main()
