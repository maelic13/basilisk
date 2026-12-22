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
        self.assertEqual(threads[threads.index("--threads-b") + 1], "4")
        self.assertNotIn("--tc-b", threads)
        self.assertNotIn("--dry-run", threads)
        self.assertEqual(odds[odds.index("--tc-b") + 1], "20+0.2")
        self.assertNotIn("--threads-b", odds)
        self.assertIn("--dry-run", odds)
        for command in (threads, odds):
            self.assertEqual(command[command.index("--tc") + 1], "10+0.1")
            self.assertEqual(command[command.index("--hash") + 1], "256")
            self.assertIn(launcher.REVISION, command)

    def test_the_games_queue_is_the_two_legs_the_verdict_needs(self):
        self.assertEqual([(name, launcher.MATCHES[name][1]) for name in launcher.QUEUES["games"]],
                         [("threads", 400), ("odds", 1000)])

    def test_a_single_time_loss_voids_every_match(self):
        for name in launcher.MATCHES:
            command = launcher.match_command(name, False)
            self.assertEqual(command[command.index("--max-time-loss-percent") + 1], "0", name)

    def test_the_control_is_the_reference_against_itself(self):
        command = launcher.match_command("control", False)
        self.assertEqual(command.count(launcher.SF18["sha"]), 2)
        self.assertEqual(command.count(str(launcher.SF18["path"])), 2)
        self.assertNotIn("--expect-revision", command)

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
            with mock.patch.object(launcher.subprocess, "run", side_effect=AssertionError("replayed")):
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

    def test_a_leg_whose_threads_shared_cores_stops_the_queue(self):
        with mock.patch.object(launcher, "read", return_value=launcher.VOID), \
                self.assertRaisesRegex(launcher.Failed, "void"):
            launcher.read_match("threads")

    def test_a_reader_that_fails_never_voids_a_leg(self):
        for code in (1, 2):
            with mock.patch.object(launcher, "read", return_value=code), \
                    self.assertRaisesRegex(launcher.Failed, "not judged"):
                launcher.read_match("threads")


if __name__ == "__main__":
    unittest.main()
