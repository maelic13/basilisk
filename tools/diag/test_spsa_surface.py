from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import math
import pathlib
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[2]


def load(name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


surface = load("surface", ROOT / "tools" / "generate_spsa_surface.py")
# The clock's surface is a finished fit's: it classes the options as they were then.
D1_HEADER = ROOT / "tools" / "spsa_configs" / "d1_clock_options.h"


class SurfaceTests(unittest.TestCase):
    def test_source_table_is_complete_and_ordered(self):
        parameters = surface.parse_parameters(surface.HEADER.read_text(encoding="utf-8"))
        generated = json.loads(surface.CONFIG.read_text(encoding="utf-8"))
        self.assertEqual([item[0] for item in parameters], list(generated))
        # The root table alone.
        self.assertEqual(len(parameters), 11)
        self.assertEqual(parameters[-1][0], "TmInstability")

    def test_core_arm_table_is_not_on_the_registered_surface(self):
        text = (
            "#define BASILISK_LEGACY_KERNEL_PARAMS(X) \\\n"
            "    X(a_field, Alpha, 5, 0, 10)\n"
            "#define BASILISK_CORE_KERNEL_PARAMS(X) \\\n"
            "    BASILISK_LEGACY_KERNEL_PARAMS(X) \\\n"
            "    X(b_field, Beta, 5, 0, 10)\n"
            "#define BASILISK_ROOT_PARAMS(X) \\\n"
            "    X(c_field, Gamma, 5, 0, 10)\n"
            "    S(d_field, Delta, 1, 0, 1)\n"
        )
        names = [item[0] for item in surface.parse_parameters(text)]
        self.assertEqual(names, ["Alpha", "Gamma"])
        # The core surface is the core table's own lines: neither the legacy
        # group it splices in, nor the tables around it, nor a switch.
        core = [item[0] for item in surface.parse_parameters(text, core=True)]
        self.assertEqual(core, ["Beta"])

    def test_fixed_lines_stay_off_the_core_surface(self):
        text = (
            "#define BASILISK_CORE_KERNEL_PARAMS(X, F) \\\n"
            "    X(b_field, Beta, 5, 0, 10) \\\n"
            "    F(e_field, Epsilon, 5, 0, 10) \\\n"
            "    X(g_field, Eta, 5, 0, 10)\n"
            "#define BASILISK_ROOT_PARAMS(X) \\\n"
            "    X(c_field, Gamma, 5, 0, 10)\n"
        )
        core = [item[0] for item in surface.parse_parameters(text, core=True)]
        self.assertEqual(core, ["Beta", "Eta"])
        self.assertEqual([item[0] for item in surface.parse_parameters(text)], ["Gamma"])

    def test_core_surface_is_the_clusters_coordinates(self):
        text = surface.HEADER.read_text(encoding="utf-8")
        parameters = surface.parse_parameters(text, core=True)
        generated = json.loads(surface.CORE_CONFIG.read_text(encoding="utf-8"))
        self.assertEqual([item[0] for item in parameters], list(generated))
        # The core table's X lines; its F line (CoreQuietSeeCoeff) stays off.
        # B.8.2 removed CoreResearchShallower (B-63): 47.
        self.assertEqual(len(parameters), 47)
        self.assertNotIn("CoreQuietSeeCoeff", generated)
        self.assertTrue(all(name.startswith("Core") for name in generated))
        self.assertFalse(set(generated) & {"NullBase", "ProbCutMargin", "LmrSingularQuiet"})

    def test_b3_table_is_its_own_surface(self):
        text = (
            "#define BASILISK_CORE_KERNEL_PARAMS(X, F) \\\n"
            "    X(b_field, Beta, 5, 0, 10)\n"
            "#define BASILISK_B3_PARAMS(X, F, S) \\\n"
            "    S(s_field, Sigma, 1, 0, 1) \\\n"
            "    X(t_field, Tau, 5, 0, 10) \\\n"
            "    F(u_field, Upsilon, 5, 0, 10)\n"
            "#define BASILISK_ROOT_PARAMS(X) \\\n"
            "    X(c_field, Gamma, 5, 0, 10)\n"
        )
        self.assertEqual([item[0] for item in surface.parse_parameters(text)], ["Gamma"])
        self.assertEqual([item[0] for item in surface.parse_parameters(text, core=True)], ["Beta"])
        self.assertEqual([item[0] for item in surface.parse_parameters(text, b3=True)], ["Tau"])

    def test_b3_surface_is_the_clusters_coordinates(self):
        text = surface.HEADER.read_text(encoding="utf-8")
        parameters = surface.parse_parameters(text, b3=True)
        generated = json.loads(surface.B3_CONFIG.read_text(encoding="utf-8"))
        self.assertEqual([item[0] for item in parameters], list(generated))
        self.assertTrue(all(name.startswith("B3") for name in generated))
        # F lines and switches stay off it.
        self.assertFalse(set(generated) & {"B3NmpBetaFloor", "B3NmpVerifyDepth", "B3SeekMateDepth"})

    def test_b4_surface_is_the_clusters_coordinates(self):
        text = surface.HEADER.read_text(encoding="utf-8")
        parameters = surface.parse_parameters(text, b4=True)
        generated = json.loads(surface.B4_CONFIG.read_text(encoding="utf-8"))
        self.assertEqual([item[0] for item in parameters], list(generated))
        self.assertEqual(list(generated),
                         ["B4QsFutBase", "B4QsStandPatBlend", "B4QsFailHighBlend"])
        # Its table stays off every other surface.
        for other in (surface.parse_parameters(text), surface.parse_parameters(text, core=True),
                      surface.parse_parameters(text, b3=True)):
            self.assertFalse({item[0] for item in other} & set(generated))

    def test_b5_surface_is_the_clusters_coordinates(self):
        text = surface.HEADER.read_text(encoding="utf-8")
        parameters = surface.parse_parameters(text, b5=True)
        generated = json.loads(surface.B5_CONFIG.read_text(encoding="utf-8"))
        self.assertEqual([item[0] for item in parameters], list(generated))
        self.assertEqual(list(generated), ["B5AspBase", "B5AspMsqDiv", "B5AspGrowth"])
        # The base counts thousandths of a unit: seeded at the donor's 5 x 282,
        # fitted to 2202 (B.5.4), 2139 (B.6.7) and 2391 (C.8.6), on a range
        # whose every point the window's growth can leave.
        base = generated["B5AspBase"]
        self.assertEqual((base["value"], base["min_value"], base["max_value"]), (2391, 500, 40000))
        # Its table stays off every other surface.
        for other in (surface.parse_parameters(text), surface.parse_parameters(text, core=True),
                      surface.parse_parameters(text, b3=True), surface.parse_parameters(text, b4=True)):
            self.assertFalse({item[0] for item in other} & set(generated))

    def test_the_second_clock_stays_off_every_surface(self):
        text = surface.HEADER.read_text(encoding="utf-8")
        lines = [surface.LINE_RE.match(line) for line in surface.split_tables(text)[surface.CLOCK_TABLE]]
        clock = {m.group(2) for m in lines if m}
        self.assertEqual(clock, {"TmForm", "TmFallAverage", "TmFallScore", "TmFallBase", "TmFallMost",
                                 "TmSettleFrom", "TmSettleTo", "TmChanges", "TmBehind", "TmDeepen"})
        for arm in ({}, {"core": True}, {"b3": True}, {"b4": True}, {"b5": True}):
            self.assertFalse({item[0] for item in surface.parse_parameters(text, **arm)} & clock)

    def test_b3_sweep_notes_are_checked_against_the_table(self):
        text = (
            "#define BASILISK_B3_PARAMS(X, F, S) \\\n"
            "    X(t_field, Tau, 5, 0, 10) \\\n"
            "    F(u_field, Upsilon, 3, 0, 4) \\\n"
            "    S(s_field, Sigma, 1, 0, 1)\n"
        )
        notes = surface.sweep_notes(text, {"Upsilon": (0, 1, 3)}, {"Tau": (2, 9)})
        self.assertEqual(notes, [
            "# sweep coordinate Upsilon: 0, 1, 3 (default 3; never fitted by SPSA)",
            "# sweep extra points Tau: 2, 9 (beside the default 5)",
        ])
        for coordinates, extra in (({"Tau": (0, 5)}, {}),          # an X line
                                   ({"Sigma": (0, 1)}, {}),        # a switch
                                   ({"Upsilon": (0, 1)}, {}),      # default missing
                                   ({"Upsilon": (3, 5)}, {}),      # out of range
                                   ({}, {"Upsilon": (1,)}),        # an F line
                                   ({}, {"Tau": (5, 9)}),          # the default
                                   ({}, {"Tau": (11,)})):          # out of range
            with self.assertRaises(ValueError):
                surface.sweep_notes(text, coordinates, extra)

    def test_b3_tune_file_carries_the_registered_sweep(self):
        tune = surface.B3_TUNE.read_text(encoding="utf-8")
        self.assertIn("# sweep coordinate B3SeekMateDepth: 8, 12, 16", tune)
        self.assertIn("# sweep coordinate B3SingNegative: 0, 1, 3", tune)
        self.assertIn("# sweep extra points B3SingMargin: 17, 126", tune)

    def test_b33_surface_is_the_b3_lines_and_the_admissions(self):
        text = surface.HEADER.read_text(encoding="utf-8")
        b3 = [item[0] for item in surface.parse_parameters(text, b3=True)]
        generated = json.loads(surface.B33_CONFIG.read_text(encoding="utf-8"))
        self.assertEqual(list(generated),
                         b3 + list(surface.B33_ADMITTED_CORE))
        self.assertEqual(len(generated), 29)
        # The core coordinates are the core surface's: its lines' defaults,
        # ranges and steps.
        core = json.loads(surface.CORE_CONFIG.read_text(encoding="utf-8"))
        for name in surface.B33_ADMITTED_CORE:
            self.assertEqual(generated[name], core[name])

    def test_b33_surface_rejects_a_name_with_no_x_line(self):
        text = surface.HEADER.read_text(encoding="utf-8")
        saved = surface.B33_ADMITTED_CORE
        try:
            surface.B33_ADMITTED_CORE = saved + ("CoreNoSuchCoordinate",)
            with self.assertRaises(ValueError):
                surface.b33_parameters(text)
        finally:
            surface.B33_ADMITTED_CORE = saved

    def test_b46_surface_is_the_b4_lines_and_the_admissions(self):
        text = surface.HEADER.read_text(encoding="utf-8")
        b4 = [item[0] for item in surface.parse_parameters(text, b4=True)]
        generated = json.loads(surface.B46_CONFIG.read_text(encoding="utf-8"))
        self.assertEqual(list(generated), b4 + list(surface.B46_ADMITTED))
        self.assertEqual(len(generated), 15)
        # The admitted coordinates are their own surfaces': the lines'
        # defaults, ranges and steps.
        core = json.loads(surface.CORE_CONFIG.read_text(encoding="utf-8"))
        b3 = json.loads(surface.B3_CONFIG.read_text(encoding="utf-8"))
        for name in surface.B46_ADMITTED:
            self.assertEqual(generated[name], core[name] if name in core else b3[name])

    def test_b46_surface_rejects_a_name_with_no_x_line(self):
        text = surface.HEADER.read_text(encoding="utf-8")
        saved = surface.B46_ADMITTED
        try:
            surface.B46_ADMITTED = saved + ("CoreNoSuchCoordinate",)
            with self.assertRaises(ValueError):
                surface.b46_parameters(text)
        finally:
            surface.B46_ADMITTED = saved

    def test_b54_surface_is_the_b5_lines_and_the_joiners(self):
        # BAS-S54: Cluster 4's X lines, then the five coordinates section 5.8's
        # median rule admitted (analysis/b54_sweep_2026-11-10.md), each at its
        # line's default, range and step.
        text = surface.HEADER.read_text(encoding="utf-8")
        b5 = [item[0] for item in surface.parse_parameters(text, b5=True)]
        generated = json.loads(surface.B54_CONFIG.read_text(encoding="utf-8"))
        self.assertEqual(list(generated), b5 + ["CoreContHistPruneSlope", "CoreCorrUpdateScale",
                                                "B3NmpPerPly", "B3SingMargin", "B3IirMinDepth"])
        core = json.loads(surface.CORE_CONFIG.read_text(encoding="utf-8"))
        b3 = json.loads(surface.B3_CONFIG.read_text(encoding="utf-8"))
        b5_config = json.loads(surface.B5_CONFIG.read_text(encoding="utf-8"))
        for name in b5:
            self.assertEqual(generated[name], b5_config[name])
        for name in surface.B54_ADMITTED:
            self.assertEqual(generated[name], core[name] if name in core else b3[name])

    def test_b54_surface_rejects_a_name_with_no_x_line(self):
        text = surface.HEADER.read_text(encoding="utf-8")
        saved = surface.B54_ADMITTED
        try:
            surface.B54_ADMITTED = saved + ("CoreNoSuchCoordinate",)
            with self.assertRaises(ValueError):
                surface.b54_parameters(text)
        finally:
            surface.B54_ADMITTED = saved

    def test_the_window_base_steps_at_most_half_its_start(self):
        # Research amendment 2 (B.5 packet section A2.5): B5AspBase's step is
        # the smaller of the generator's and half the start value, so the low
        # perturbation does not clamp at the seed. The other two keep theirs.
        generated = json.loads(surface.B5_CONFIG.read_text(encoding="utf-8"))
        self.assertEqual(generated["B5AspBase"]["step"], 1196)
        self.assertEqual(generated["B5AspMsqDiv"]["step"], surface.perturbation(1000, 12000))
        self.assertEqual(generated["B5AspGrowth"]["step"], surface.perturbation(32, 96))
        for start, step in ((1410, 705), (2820, 1410), (4938, 2469), (19000, 2469), (1411, 706)):
            self.assertEqual(surface.step_of("B5AspBase", start, 500, 40000), step)
        self.assertEqual(surface.step_of("B5AspMsqDiv", 1000, 1000, 12000), 688)

    def test_steps_are_half_up_range_sixteenths_with_floor(self):
        self.assertEqual(surface.perturbation(0, 40), 3)
        self.assertEqual(surface.perturbation(0, 24), 2)
        self.assertEqual(surface.perturbation(2, 6), 2)

    def test_parser_rejects_default_outside_range(self):
        with self.assertRaisesRegex(ValueError, "outside"):
            surface.parse_parameters("X(field, Name, 11, 0, 10)")

    def test_rule7c_grades_the_perturbation_by_room(self):
        # Two steps where the seed has the room, else the largest from one to
        # two that stays inside the range, never under one step.
        self.assertEqual(surface.graded_perturbation(10, 0, 100, 4), (2.0, 2.5))
        self.assertEqual(surface.graded_perturbation(8, 0, 100, 4), (2.0, 2.0))
        self.assertEqual(surface.graded_perturbation(6, 0, 100, 4), (1.5, 1.5))
        self.assertEqual(surface.graded_perturbation(94, 0, 100, 4), (1.5, 1.5))
        self.assertEqual(surface.graded_perturbation(2, 0, 100, 4), (1.0, 0.5))

    def test_rule7c_tune_file_scales_c_end_by_the_graded_steps(self):
        parameters = [("Wide", 50, 0, 100), ("Edge", 9, 0, 100), ("Tight", 1, 0, 100)]
        tune, report = surface.render_rule7c(parameters, 6000, "test")
        decay = 6000 ** -surface.GAMMA
        values = {}
        for block_text in tune.split("[[parameters]]")[1:]:
            fields = dict(line.split(" = ", 1) for line in block_text.strip().splitlines()
                          if " = " in line and not line.startswith("#"))
            values[fields["name"].strip('"')] = float(fields["c_end"])
        step = surface.perturbation(0, 100)
        down = lambda value: math.floor(value * 1e4) / 1e4  # noqa: E731
        self.assertAlmostEqual(values["Wide"], down(2 * step * decay))
        self.assertAlmostEqual(values["Edge"], down(9 / step * step * decay))
        self.assertAlmostEqual(values["Tight"], down(step * decay))
        # The runner's c0 never exceeds the room, so no first arm is clamped.
        self.assertLessEqual(values["Edge"] * 6000 ** surface.GAMMA, 9.0)
        self.assertIn("N = 6000", tune)
        self.assertEqual(len(report), 2)
        self.assertIn("under one step of room", report[1])

    def test_b67_surface_reads_x_lines_and_literals(self):
        header = surface.HEADER.read_text(encoding="utf-8")
        literals = surface.LITERALS.read_text(encoding="utf-8")
        chosen = surface.b67_parameters(
            header, literals, "B3SingMargin\n# a comment\n\nLitLmrBase  # inline\nLitBoundCont 24000 32767\n"
                              "B5AspBase 500 6000\n")
        head = {p[0]: p for p in surface.head_parameters(header)}
        # The literals' values are read from the table, which a bake moves.
        base = surface.kernel_literals(literals)["LitLmrBase"]
        bound = surface.kernel_literals(literals)["LitBoundCont"]
        self.assertEqual(chosen, [head["B3SingMargin"],
                                  ("LitLmrBase", base, surface.literal_min(base), surface.literal_max(base)),
                                  ("LitBoundCont", bound, 24000, 32767),
                                  ("B5AspBase", head["B5AspBase"][1], 500, 6000)])
        self.assertEqual(len(surface.kernel_literals(literals)), 128)

    def test_b67_literal_ranges_are_the_screen_options(self):
        # src/kernel_literals.h's kernel_literal_min and kernel_literal_max, as
        # the screen build advertises them (C++ division truncates toward 0).
        cases = {697: (348, 1396), 1: (0, 4), 2: (1, 6), 3: (1, 8), -64: (-130, -32),
                 -4: (-10, -2), -2210: (-4422, -1105), -81: (-164, -41)}
        for value, (low, high) in cases.items():
            self.assertEqual((surface.literal_min(value), surface.literal_max(value)), (low, high), value)

    def test_b67_surface_rejects_what_it_cannot_place(self):
        header = surface.HEADER.read_text(encoding="utf-8")
        literals = surface.LITERALS.read_text(encoding="utf-8")
        for text in ("NoSuchName\n", "B3SingMargin 12 378\n", "B3SingMargin 250 378\n",
                     "B3SingMargin 13\n", "LitLmrBase 100 700\n",
                     "LitLmrBase 700 800\n", "LitLmrBase 1\n", "LitLmrBase\nLitLmrBase\n"):
            with self.assertRaises(ValueError, msg=text):
                surface.b67_parameters(header, literals, text)

    def c85(self, text):
        return surface.c85_parameters(surface.HEADER.read_text(encoding="utf-8"),
                                      surface.LITERALS.read_text(encoding="utf-8"),
                                      surface.EVAL_STRUCTURE.read_text(encoding="utf-8"),
                                      surface.EVAL_PARAMS_HEADER.read_text(encoding="utf-8"), text)

    def test_c85_surface_takes_fixed_and_evaluation_lines_by_name(self):
        chosen = self.c85("B3SingMargin\nF B3SingCorrCap 50 200\nEVAL EvalTempo\nEVAL EvalScale\nLitLmrBase\n")
        self.assertEqual([p[0] for p in chosen],
                         ["B3SingMargin", "B3SingCorrCap", "EvalTempo", "EvalScale", "LitLmrBase"])
        for name, seed, low, high in chosen:
            self.assertTrue(low < seed < high, name)
        self.assertEqual(chosen[1][2:], (50, 200))
        params = surface.EVAL_PARAMS_HEADER.read_text(encoding="utf-8")
        self.assertEqual(chosen[2][1], surface.member_default(params, "tempo", None))

    def test_c85_surface_rejects_what_it_cannot_place(self):
        for text in ("B3SingCorrCap\n",              # a fixed line, not asked for as one
                     "F B3SingCorrCap\n", "F B3SingCorrCap 50 400\n", "F B3SingCorrCap 150 200\n",
                     "F B3SingMargin 100 200\n",      # an X line is no fixed line
                     "EvalTempo\n", "EVAL EvalTempo 8 72\n", "EVAL EvalKdOffset\n",
                     "EVAL EvalTempo\nEVAL EvalTempo\n"):
            with self.assertRaises(ValueError, msg=text):
                self.c85(text)

    def test_c85_surface_is_the_registered_one(self):
        # C.8.5's surface and tune file are BAS-S69's frozen pre-bake record;
        # baking moved LitBoundCont (30169 -> 30573), so its narrowed lower
        # bound no longer fits inside the new literal range, as B.6.7's did.
        raw_lines = [line.split("#", 1)[0].split() for line in
                     surface.C85_SURFACE.read_text(encoding="utf-8").splitlines()
                     if line.split("#", 1)[0].split()]
        names = {parts[1] if parts[0] in ("F", "EVAL") else parts[0] for parts in raw_lines}
        b67 = [line.split("#", 1)[0].split()[0] for line in
               surface.B67_SURFACE.read_text(encoding="utf-8").splitlines() if line.split("#", 1)[0].split()]
        self.assertEqual(len(b67), 170)
        # One coordinate of each exactly flat direction is held: a history whose
        # increments, bound and reader are all on the surface scales freely.
        self.assertEqual(sorted(set(b67) - names), ["LitPickLowPlyScale", "LitSingTmhDen"])
        self.assertEqual(len(raw_lines), 177)
        self.assertEqual(len(names), 177)
        self.assertEqual(sorted(names - set(b67)),
                         ["B3NmpBetaFloor", "B3SingCorrCap", "B3SingCorrDiv", "B3SingDoubleDeep", "B3SingMcCorr",
                          "B3SingMcTmhBase", "B3SingMcTmhSlope", "B3SingTripleQuiet", "EvalTempo"])

    def d1(self, old: str = "", new: str = ""):
        """The clock's surface, with one exact replacement in its file."""
        text = surface.D1_SURFACE.read_text(encoding="utf-8")
        if old:
            self.assertEqual(text.count(old), 1, old)
            text = text.replace(old, new)
        return surface.d1_parameters(D1_HEADER.read_text(encoding="utf-8"), text)

    def test_d1_surface_is_the_registered_one(self):
        chosen, held = self.d1()
        self.assertEqual(chosen, [("TmOptMult", 110, 50, 200), ("TmFallAverage", 301, 0, 1500),
                                  ("TmFallMost", 1728, 1000, 3000), ("TmSettleTo", 1879, 900, 2900),
                                  ("TmChanges", 223, 50, 500), ("TmBehind", 90, 0, 100), ("TmDeepen", 50, 20, 100)])
        self.assertEqual(held, [("TmForm", 1), ("TmFallScore", 144), ("TmFallBase", 2165)])

    def test_d1_classes_every_clock_option_of_the_header(self):
        names = set(surface.clock_options(D1_HEADER.read_text(encoding="utf-8")))
        self.assertEqual(len(names), 20)
        self.assertIn("TmForm", names)       # a switch
        self.assertIn("TmInstability", names)  # the root table's last line

    def test_d1_files_are_current_and_carry_the_registered_values(self):
        outputs, report, size = surface.render_d1(
            D1_HEADER.read_text(encoding="utf-8"), surface.D1_SURFACE.read_text(encoding="utf-8"),
            6000, surface.COLOSSEUM)
        self.assertEqual(size, 7)
        for path, wanted in outputs.items():
            self.assertEqual(path.read_text(encoding="utf-8"), wanted, path.name)
        tune = tomllib.loads(outputs[surface.COLOSSEUM / "d1.rule7c.tune.toml"])
        self.assertEqual({p["name"]: p["c_end"] for p in tune["parameters"]},
                         {"TmOptMult": 7.4114, "TmFallAverage": 77.4081, "TmFallMost": 102.9363,
                          "TmSettleTo": 102.9363, "TmChanges": 23.0577, "TmBehind": 4.1174, "TmDeepen": 4.1174})
        run = tomllib.loads(outputs[surface.COLOSSEUM / "d1.run.toml"])
        self.assertEqual(run["extend"], "../../colosseum/spsa-tune.toml")
        self.assertEqual(run["options"], {"tune": "d1.rule7c.tune.toml",
                                          "option": ["Hash=64", "Threads=1", "TmForm=1", "TmFallScore=144",
                                                     "TmFallBase=2165"]})
        self.assertEqual(len(report), 1)
        self.assertIn("TmBehind", report[0])
        self.assertIn("room 1.67 steps", report[0])

    def test_d1_surface_refuses_each_planted_fault(self):
        cases = {
            "unclassified": ("FIXED TmInstability ", "# "),
            "unknown": ("FIXED TmInstability ", "FIXED TmInstabilities "),
            "listed twice": ("FIXED TmSettleFrom ", "FIXED TmMaxMult "),
            "seed 310 outside": ("TmOptMult      110    50   200", "TmOptMult      310    50   200"),
            "not a range inside the header's": ("TmDeepen        50    20   100", "TmDeepen        50    10   100"),
            "SET value 900 outside": ("TmFallScore  144", "TmFallScore  900"),
            "is the header's default": ("TmFallScore  144", "TmFallScore  244"),
            "a FIXED line a name alone": ("FIXED TmMaxMult ", "FIXED TmMaxMult 100 "),
        }
        for message, (old, new) in cases.items():
            with self.subTest(message), self.assertRaisesRegex(ValueError, message):
                self.d1(old, new)

    def test_d1_refuses_a_clock_option_the_header_gains(self):
        header = D1_HEADER.read_text(encoding="utf-8")
        text = surface.D1_SURFACE.read_text(encoding="utf-8")
        for kind in "XSF":
            grown = header + f"\n    {kind}(tm_new, TmNew, 1, 0, 9)\n"
            with self.assertRaisesRegex(ValueError, "unclassified.*TmNew"):
                surface.d1_parameters(grown, text)

    def test_d1_check_fails_on_either_stale_file(self):
        script = str(ROOT / "tools" / "generate_spsa_surface.py")
        with tempfile.TemporaryDirectory() as scratch:
            def run(*extra):
                arguments = ["--rule7c", "d1", "--ceiling", "60", "--output-dir", scratch, *extra]
                with mock.patch.object(surface, "HEADER", D1_HEADER), mock.patch.object(sys, "argv", [script, *arguments]), \
                        contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    return surface.main()
            self.assertEqual(run("--check"), 1)
            self.assertEqual(run(), 0)
            self.assertEqual(run("--check"), 0)
            for name in ("d1.rule7c.tune.toml", "d1.run.toml"):
                path = pathlib.Path(scratch) / name
                kept = path.read_text(encoding="utf-8")
                path.write_text(kept.replace("1", "2", 1), encoding="utf-8")
                self.assertEqual(run("--check"), 1, name)
                path.write_text(kept, encoding="utf-8", newline="")
            self.assertEqual(run("--check"), 0)
        # A short ceiling never replaces the committed pair.
        refused = subprocess.run([sys.executable, script, "--rule7c", "d1", "--ceiling", "60"], capture_output=True)
        self.assertEqual(refused.returncode, 2)

    def test_c6_surface_is_the_registered_53(self):
        parameters = surface.c6_parameters(surface.EVAL_STRUCTURE.read_text(encoding="utf-8"),
                                           surface.EVAL_PARAMS_HEADER.read_text(encoding="utf-8"))
        self.assertEqual(len(parameters), 53)
        by_name = {p[0]: p[1:] for p in parameters}
        # The packet's Amendment 1 ranges, at C.6's baked theta (BAS-E69).
        self.assertEqual(by_name["EvalMidgameLimit"], (15205, 9000, 16604))
        self.assertEqual(by_name["EvalCxOffset"], (838, 440, 1760))
        self.assertEqual(by_name["EvalSfQueenBase"], (288, 144, 512))
        self.assertEqual(by_name["EvalPawnlessLow"], (15, 4, 32))
        self.assertEqual(by_name["EvalKingAttackWeight4"], (10, 5, 20))
        self.assertEqual(by_name["EvalKdFlankAttack"], (31, 0, 64))
        self.assertEqual(by_name["EvalKdShelter"], (84, 0, 128))
        self.assertEqual(by_name["EvalKdOffset"], (106, -100, 200))
        self.assertEqual(by_name["EvalSpaceWeight"], (14, 7, 30))

    def test_c6_room_names_kdblockers_alone(self):
        parameters = surface.c6_parameters(surface.EVAL_STRUCTURE.read_text(encoding="utf-8"),
                                           surface.EVAL_PARAMS_HEADER.read_text(encoding="utf-8"))
        _, report = surface.render_rule7c(parameters, 6000, "c6")
        self.assertEqual(len(report), 1)
        self.assertIn("EvalKdBlockers", report[0])
        self.assertIn("under one step", report[0])

    def test_c6_surface_rejects_a_seed_outside_its_range(self):
        structure = "    E(midgame_limit, EvalMidgameLimit, 20000, 9000, 16604)\n"
        with self.assertRaises(ValueError):
            surface.c6_parameters(structure, "")
        knob = "    KS(EvalKdOffset, kd_offset, -100, 200)\n"
        with self.assertRaises(ValueError):
            surface.c6_parameters(knob, "    int kd_offset = 250;\n")

    def test_rule7c_head_room_matches_the_recorded_count(self):
        # BAS-S57 counted 10 of the head's 74 coordinates short of two steps of
        # room at their seeds, 3 of them of one. B.6.7's rails (BAS-S61 section 5)
        # widened four ranges and floored two at their switch boundaries: 7
        # short, 4 of them of one. Its bake moved the seeds: 9 short, the same 4
        # of one. B.8.2 removed B3ProbCutTtMargin, which only the deleted
        # small ProbCut read: 73, the same 9 short. B-63 removed
        # CoreResearchShallower, one of the four under one step: 72, 8 short.
        # C.8.6's rails widened five ranges: 3 short, 2 of them of one. C.8.6's
        # bake moved the seeds: 8 short, 2 of them of one (CoreCaptFutDepthCap
        # and CoreLmrAlphaEvalScale).
        text = surface.HEADER.read_text(encoding="utf-8")
        parameters = surface.head_parameters(text)
        _, report = surface.render_rule7c(parameters, 6000, "head")
        self.assertEqual(len(parameters), 72)
        self.assertEqual(len(report), 8)
        self.assertEqual(sum("under one step" in line for line in report), 2)
        names = {line.split(":")[0] for line in report if "under one step" in line}
        self.assertEqual(names, {"CoreCaptFutDepthCap", "CoreLmrAlphaEvalScale"})

    def test_rule7c_seeds_are_the_values_the_head_runs(self):
        # The head's seeds are its tables' lines, whose defaults the engine runs.
        text = surface.HEADER.read_text(encoding="utf-8")
        lines = [*surface.parse_parameters(text, core=True), *surface.parse_parameters(text, b3=True),
                 *surface.parse_parameters(text, b4=True), *surface.parse_parameters(text, b5=True)]
        self.assertEqual(surface.head_parameters(text), lines)


if __name__ == "__main__":
    unittest.main()
