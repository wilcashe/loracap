"""How a capacity is read off the DER curve (design item 50).

Three behaviours the methods section of the LoRaCAP article describes, and
that no test pinned before: the first downward crossing of a curve that is
not monotone, bootstrap replicates without a crossing left out of the
interval, and a missing crossing told apart by its cause. A curve already
below the threshold at the smallest node count used to get the note that
says to widen the range, which sends the user the wrong way.
"""
import unittest

from tests import helpers  # noqa: F401  (puts the package on sys.path)

from loracap import analysis


def _row(n, runs, scenario="X"):
    return {"scenario": scenario, "n_nodes": n,
            "der_mean": sum(runs) / len(runs), "der_runs": list(runs)}


class TestFirstDownwardCrossing(unittest.TestCase):

    def test_a_later_crossing_is_ignored(self):
        # Down through 0.9 between 10 and 20, back up, down again 30 to 40.
        self.assertAlmostEqual(
            analysis.crossing([10, 20, 30, 40], [0.95, 0.85, 0.95, 0.80], 0.9),
            15.0, places=9)

    def test_an_upward_crossing_is_ignored(self):
        # Up through 0.9 between 10 and 20, down between 20 and 30.
        self.assertAlmostEqual(
            analysis.crossing([10, 20, 30], [0.85, 0.95, 0.80], 0.9),
            20 + (0.95 - 0.9) / (0.95 - 0.80) * 10, places=9)

    def test_a_point_on_the_threshold_is_the_crossing(self):
        self.assertEqual(analysis.crossing([10, 20, 30], [0.95, 0.9, 0.85], 0.9),
                         20.0)

    def test_interpolation_is_linear_in_n(self):
        # On a log-spaced grid a log-N interpolation would give about 31.6.
        self.assertAlmostEqual(
            analysis.crossing([10, 100], [0.95, 0.85], 0.9), 55.0, places=9)


class TestReplicatesWithoutACrossing(unittest.TestCase):
    """At 20 nodes the three runs are 0.70, 0.98 and 0.98. A replicate that
    draws no 0.70 averages 0.98, does not cross, and must be left out: that
    happens with probability (2/3)^3 = 8/27. The ones that cross land on
    three values only, one per number of 0.70s drawn."""

    ROWS = [_row(10, [0.95, 0.95, 0.95]), _row(20, [0.70, 0.98, 0.98])]

    @staticmethod
    def _at(mean20):
        return 10 + (0.95 - 0.9) / (0.95 - mean20) * 10

    def setUp(self):
        self.cap = analysis.capacity_with_ci(self.ROWS, threshold=0.9,
                                             n_boot=2000)["X"]

    def test_they_are_counted_out(self):
        kept = self.cap["n_bootstrap"]
        expected, sd = 2000 * 19 / 27, (2000 * 19 / 27 * 8 / 27) ** 0.5
        self.assertLess(kept, 2000)
        self.assertLess(abs(kept - expected), 5 * sd, kept)

    def test_the_interval_holds_only_crossings(self):
        # 2.5 %: three 0.70s drawn (1 in 19 of the kept). 97.5 %: one.
        self.assertAlmostEqual(self.cap["ci_low"], self._at(0.70), places=9)
        self.assertAlmostEqual(self.cap["ci_high"],
                               self._at((0.70 + 0.98 + 0.98) / 3), places=9)

    def test_the_point_estimate_is_the_mean_curves_crossing(self):
        self.assertAlmostEqual(self.cap["capacity"],
                               self._at((0.70 + 0.98 + 0.98) / 3), places=9)

    def test_none_are_left_out_when_every_replicate_crosses(self):
        rows = [_row(10, [0.95, 0.96, 0.94]), _row(20, [0.80, 0.82, 0.78])]
        cap = analysis.capacity_with_ci(rows, threshold=0.9, n_boot=500)["X"]
        self.assertEqual(cap["n_bootstrap"], 500)


class TestTheNoteNamesTheCause(unittest.TestCase):

    def _cap(self, ders):
        rows = [_row(n, [d, d]) for n, d in zip((3, 10, 30, 100), ders)]
        return analysis.capacity_with_ci(rows, threshold=0.9, n_boot=50)["X"]

    def test_a_curve_that_stays_above_keeps_the_note_it_always_had(self):
        cap = self._cap([0.99, 0.97, 0.95, 0.92])
        self.assertIsNone(cap["capacity"])
        self.assertEqual(cap["note"], "DER never crosses the threshold over "
                                      "the simulated node range; widen node_counts.")
        # Absent, not False, so saved files for this case read as before.
        self.assertNotIn("below_range", cap)

    def test_a_curve_already_below_says_so(self):
        cap = self._cap([0.62, 0.60, 0.55, 0.40])
        self.assertIsNone(cap["capacity"])
        self.assertIs(cap["below_range"], True)
        self.assertIn("already below the threshold at the smallest simulated "
                      "node count (3)", cap["note"])
        self.assertIn("Check coverage first", cap["note"])
        self.assertNotIn("widen node_counts", cap["note"])

    def test_below_at_the_start_then_above_is_still_below_range(self):
        cap = self._cap([0.85, 0.92, 0.95, 0.97])
        self.assertIs(cap["below_range"], True)

    def test_the_fleet_capacity_gets_the_same_note(self):
        # reproduce and run derive the fleet capacity with the same call.
        rows = [dict(_row(n, [d, d]), der_fleet_mean=d, der_fleet_runs=[d, d])
                for n, d in zip((3, 10), (0.6, 0.5))]
        fleet = analysis.capacity_with_ci(
            [dict(r, der_mean=r["der_fleet_mean"], der_runs=r["der_fleet_runs"])
             for r in rows], threshold=0.9, n_boot=50)["X"]
        self.assertIs(fleet["below_range"], True)


class TestTablesTellTheCasesApart(unittest.TestCase):

    BELOW = {"capacity": None, "ci_low": None, "ci_high": None,
             "note": "n", "below_range": True}
    ABOVE = {"capacity": None, "ci_low": None, "ci_high": None, "note": "n"}

    def test_the_cell(self):
        self.assertEqual(analysis.capacity_cell(self.BELOW), "below range")
        self.assertEqual(analysis.capacity_cell(self.ABOVE), "no crossing")
        self.assertEqual(analysis.capacity_cell(
            {"capacity": 49.94, "ci_low": 49.3, "ci_high": 50.5}), "49.9")

    def test_markdown_and_latex(self):
        from loracap.study import Study
        study = Study(name="t", site="t", region="US915", der_threshold=0.9)
        cap = {"SF7": self.BELOW, "SF8": self.ABOVE}
        md = analysis.capacity_table_markdown(study, cap)
        tex = analysis.capacity_table_latex(study, cap)
        self.assertIn("| SF7 | below range | - |", md)
        self.assertIn("| SF8 | no crossing | - |", md)
        self.assertIn(r"SF7 & below range & -- \\", tex)
        self.assertIn(r"SF8 & no crossing & -- \\", tex)

    def test_the_experiment_tables_use_the_same_cell(self):
        import inspect
        from loracap import reproduce
        src = inspect.getsource(reproduce)
        self.assertNotIn('_fmt(c["capacity"])', src)
        self.assertNotIn("_fmt(c['capacity'])", src)
        self.assertGreaterEqual(src.count("analysis.capacity_cell("), 6)


if __name__ == "__main__":
    unittest.main()
