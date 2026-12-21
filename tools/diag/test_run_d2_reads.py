import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import run_d2_reads as launcher


def result(status="completed", games=200, **faults):
    clean = {"engine_a": 0, "engine_b": 0, "time_losses_a": 0, "time_losses_b": 0, "infrastructure": 0}
    return {"status": status, "games_completed": games, "faults": clean | faults}


class LauncherTest(unittest.TestCase):
    def test_each_leg_gives_arm_b_its_own_odds(self):
        threads, odds = launcher.match_command("threads", False), launcher.match_command("odds", True)
        self.assertIn("-Threads 1 -ThreadsB 4", threads)
        self.assertNotIn("BaseMsB", threads)
        self.assertNotIn("-DryRun", threads)
        self.assertIn("-BaseMsB 20000 -IncrementMsB 200", odds)
        self.assertNotIn("ThreadsB", odds)
        self.assertIn("-DryRun", odds)
        for text in (threads, odds):
            self.assertIn("-BaseMs 10000 -IncrementMs 100 -Hash 256", text)
            self.assertIn(launcher.REVISION, text)

    def test_the_control_is_the_reference_against_itself(self):
        text = launcher.match_command("control", False)
        self.assertIn("-ExternalB", text)
        self.assertIn("-ExpectBench @(-1,-1)", text)
        self.assertEqual(text.count(launcher.SF18["sha"]), 2)
        self.assertNotIn("ExpectRevision", text)

    def test_any_fault_or_time_loss_of_either_arm_stops_the_queue(self):
        self.assertEqual(launcher.faults_of(result(), 200), [])
        for broken in (result(time_losses_b=1, engine_b=1), result(engine_a=1), result(infrastructure=1),
                       result(games=198), result(status="faulted")):
            self.assertTrue(launcher.faults_of(broken, 200), broken)
        # A null pair of 400 games cannot pass its interval; only its faults count.
        self.assertEqual(launcher.faults_of({"status": "inconclusive", "fixed_match": result()}, 200), [])
        self.assertTrue(launcher.faults_of({"status": "pass", "fixed_match": result(time_losses_a=1, engine_a=1)}, 200))

    def test_a_stopped_match_resumes_and_a_finished_one_does_not_replay(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(launcher, "RESULTS", pathlib.Path(tmp)):
            self.assertIsNone(launcher.finished("odds"))
            launcher.run_dir("odds").mkdir()
            path = launcher.run_dir("odds") / "result.json"
            path.write_text(json.dumps(result("cancelled", 578)), encoding="utf-8")
            self.assertIsNone(launcher.finished("odds"))
            path.write_text(json.dumps(result(games=1000)), encoding="utf-8")
            with mock.patch.object(launcher, "shell", side_effect=AssertionError("replayed")):
                launcher.play_match("odds", False)
            path.write_text(json.dumps(result(games=1000, time_losses_b=1, engine_b=1)), encoding="utf-8")
            with self.assertRaises(launcher.Failed):
                launcher.play_match("odds", False)

    def test_a_partial_read_is_never_mixed_with_a_new_one(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(launcher, "RESULTS", pathlib.Path(tmp)), \
                mock.patch.object(launcher, "assert_idle", side_effect=AssertionError("started")):
            launcher.run_dir("tree").mkdir()
            (launcher.run_dir("tree") / "1t.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(launcher.Refused):
                launcher.play_zero("tree", False)
            (launcher.run_dir("tree") / "done").write_text("", encoding="utf-8")
            with self.assertRaises(launcher.Refused):
                launcher.play_zero("tree", False)


    def test_a_read_that_ends_on_a_busy_host_does_not_count(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(launcher, "RESULTS", pathlib.Path(tmp)), \
                mock.patch.object(launcher, "host_idle", side_effect=[True, False]), \
                mock.patch.object(launcher, "zero_commands") as commands:
            target = launcher.run_dir("tree") / "1t.json"
            commands.return_value = [(target, [sys.executable, "-c", f"open({str(target)!r}, 'w').close()"], [])]
            with self.assertRaisesRegex(launcher.Failed, "busy when the read ended"):
                launcher.play_zero("tree", False)
            self.assertFalse((launcher.run_dir("tree") / "done").exists())


if __name__ == "__main__":
    unittest.main()
