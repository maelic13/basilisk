"""check_comments.py finds each kind of fault where it stands, and passes what only looks like one."""

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from check_comments import check_text, shared_runs  # noqa: E402

FILES = {"src/board.h", "tests/test_board.cpp"}


def faults(text: str, name: str = "src/a.cpp") -> list[str]:
    return [p.split(": ", 1)[1] for p in check_text(name, text, FILES)]


class Faults(unittest.TestCase):
    def test_each_kind_is_found(self):
        for text, kind in (("// as Stockfish does\n", "names another engine"),
                           ('const char* s = "Rarog";\n', "names another engine"),
                           ("int x;  // the cut of B.2.4\n", "cites a plan"),
                           ("/* measured\n   in BAS-E54 */\n", "cites a plan"),
                           ("// see docs/PLAN.md\n", "cites a plan"),
                           ("// the donor's form\n", "says where code came from"),
                           ("// as in SF\n", "says where code came from"),
                           ("// see gone.h\n", "names a file")):
            found = faults(text)
            self.assertTrue(found and all(kind in f for f in found[:1]), (text, found))

    def test_the_line_is_the_faults(self):
        self.assertIn("src/a.cpp:3:", check_text("src/a.cpp", "int a;\n/* one\n   donor */\n", FILES)[0])

    def test_scripts_and_workflows_are_read_too(self):
        self.assertTrue(faults("x: 1  # Phase C\n", "a.yml"))
        self.assertTrue(faults("# as in B.9.1\n", "a.py"))

    def test_what_is_no_fault(self):
        for text in ("int sf = 64;  // the scale factor\n", 'auto s = "B.2";\n', "// see board.h\n",
                     "// squares A1 to H8, 1.13 times\n", "#include \"gone.h\"\n", "// ranks 1.5 apart\n",
                     'R"(// Stock)" "fish";\n'):
            self.assertEqual(faults(text), [], text)

    def test_a_shared_run_of_words(self):
        theirs = ["// the quick brown fox jumps over the lazy dog today\n"]
        self.assertEqual(shared_runs({"a.h": "// quick brown fox jumps over the lazy cat\n"}, theirs)[0][0], 7)
        self.assertEqual(shared_runs({"a.h": "// nothing here is shared with anyone else\n"}, theirs), [])


if __name__ == "__main__":
    unittest.main()
