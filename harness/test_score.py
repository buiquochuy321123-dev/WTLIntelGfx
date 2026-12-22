#!/usr/bin/env python3
# <wtl> project: xegfx | author: watchthelight </wtl>
# Host tests for score.py: no clang, xcrun or drm-kmod tree needed. Run: python3 harness/test_score.py
import contextlib, io, os, sys, tempfile, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score


class Fresh(unittest.TestCase):
    """score.py with ROOT in an empty folder, as in a fresh checkout, and nothing to compile."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.saved = (score.ROOT, score.OBJ, score.sources, sys.argv)
        score.ROOT, score.OBJ, score.sources = self.root, None, lambda mod: []

    def tearDown(self):
        score.ROOT, score.OBJ, score.sources, sys.argv = self.saved
        self.tmp.cleanup()

    def run_main(self, *args):
        sys.argv = ["score.py", "--json", os.path.join(self.root, "out/score.json")] + list(args)
        with contextlib.redirect_stdout(io.StringIO()):
            return score.main()

    def test_json_without_out_dir(self):
        self.run_main("--mods", "shim")
        self.assertTrue(os.path.exists(os.path.join(self.root, "out/score.json")))

    def test_help_and_bad_arguments_leave_no_links(self):
        for args in (["--help"], ["--nonsense"]):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                self.run_main(*args)
            self.assertFalse(os.path.lexists(os.path.join(self.root, "shim/fbsd")), args)

    def test_normal_run_makes_the_links(self):
        self.run_main("--mods", "shim")
        self.assertTrue(os.path.islink(os.path.join(self.root, "shim/fbsd/machine")))
        self.assertTrue(os.path.islink(os.path.join(self.root, "shim/fbsd/x86")))


if __name__ == "__main__":
    unittest.main()
