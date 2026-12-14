import contextlib
import io
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_roadmap  # noqa: E402
import plan_leaf  # noqa: E402

TEXT = """# Plan

### Active workflow register

Read this note first.

| Leaf | Workflow state | Class | Current decision |
|---|---|---|---|
| D.1 | RESEARCH | R2 | Next |
| D.2.1 | RESEARCH | I1 | Not started |

## Phase D — Clock

Why this phase.

- [x] **D.0** `[M]` Closed already
  Its record.
- [ ] **D.1** `[R2]` Time management
  First detail.

  A second paragraph.
  | a table | in the step |
- [ ] **D.2** Threads
  What every sub-step shares.
    - [ ] **D.2.1** `[I1]` Helpers
      Helper detail.
    - [ ] **D.2.2** `[V]` Scaling
      Scaling detail.

### Notes after the steps

Not part of D.2.

## Phase E — Release

- [ ] **E.1** `[V]` Gate
"""


class PlanLeafTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.plan = pathlib.Path(directory.name) / "PLAN.md"
        self.plan.write_bytes(TEXT.replace("\n", "\r\n").encode("utf-8"))

    def show(self, *arguments):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = plan_leaf.main([*arguments, "--plan", str(self.plan)])
        return code, out.getvalue(), err.getvalue()

    def test_default_is_the_next_open_leaf(self):
        code, out, _ = self.show()
        self.assertEqual(code, 0)
        for wanted in ("# D.1:", "Read this note first.", "| D.1 | RESEARCH", "Why this phase.", "First detail.",
                       "A second paragraph.", "| a table | in the step |"):
            self.assertIn(wanted, out)
        for unwanted in ("D.0", "D.2", "Its record", "Phase E", "| Leaf |"):
            self.assertNotIn(unwanted, out)

    def test_a_sub_step_comes_with_its_parents_lead(self):
        _, out, _ = self.show("D.2.1")
        for wanted in ("What every sub-step shares.", "Helper detail.", "| D.2.1 |", "Why this phase."):
            self.assertIn(wanted, out)
        for unwanted in ("Scaling", "First detail", "Not part of D.2"):
            self.assertNotIn(unwanted, out)

    def test_a_parent_comes_with_its_sub_steps(self):
        _, out, _ = self.show("D.2")
        for wanted in ("What every sub-step shares.", "Helper detail.", "Scaling detail."):
            self.assertIn(wanted, out)
        self.assertNotIn("Not part of D.2", out)

    def test_where_prints_ranges_that_hold_the_text(self):
        _, out, _ = self.show("D.1", "--where")
        self.assertNotIn("First detail.", out)
        lines = TEXT.splitlines()
        first = next(i for i, line in enumerate(lines, 1) if "**D.1**" in line)
        self.assertIn(f"Step D.1 -- docs/PLAN.md:{first}-{first + 4} ", out)

    def test_an_unknown_step_fails(self):
        code, out, err = self.show("C.1")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("C.1 is not a step in PLAN", err)

    def test_the_real_plan_gives_every_open_leaf(self):
        text = plan_leaf.PLAN.read_text(encoding="utf-8")
        plan = check_roadmap.checklist(plan_leaf.PLAN)
        lines = text.splitlines()
        for key in plan.items:
            _, found = plan_leaf.parts(text, plan, key)
            step = found[-1]
            self.assertIn(f"**{key}**", lines[step.first - 1])
            others = [m.group("id") for line in lines[step.first:step.last] if (m := check_roadmap.ITEM.match(line))]
            self.assertTrue(all(o.startswith(key + ".") for o in others), (key, others))


if __name__ == "__main__":
    unittest.main()
