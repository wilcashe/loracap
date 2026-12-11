"""The airtime of each spreading factor in a result file (design item 51).

A paper that says one node occupies the air for 0.616 % of the time at SF7
needs that number in a file the simulator wrote, not worked out by hand from
the formula. The experiment that asks for the "airtime" table gets an
`airtime` block in its capacity.json and a table in its tables.md.

What the tests pin: the airtime of a LoRaWAN frame at SF7 to SF9, worked by
hand from the Semtech formula for the IoT4Cows frame of 45 bytes. That the
block reads the frame and not the application payload, which is the mistake
design item 33 fixed. That the numbers are core.airtime_ms with the study's
own SimConfig and not a second copy of the formula. The parameters the block
names, the definition that says the share is per node, and that only an
experiment that lists the table carries the block, so the capacity files of
all the others keep their keys.
"""
import json
import os
import unittest

from tests import helpers
from tests.test_reproduce import TempStudy, run_exp

from loracap import analysis, core, reproduce
from loracap.reproduce import ManifestError

# Worked by hand: T = (8 + 4.25 + n_payload) * 2^SF / BW, with
# n_payload = 8 + ceil((8 PL - 4 SF + 28 + 16) / (4 (SF - 2 DE))) * (CR + 4),
# explicit header, CRC on, CR 4/5, DE only at SF11 and SF12 at 125 kHz,
# and PL = 32 + 13 = 45 bytes on air.
#   SF7:  ceil(376 / 28) = 14, n = 78, 86.25 * 1.024 ms  =   92.416 ms
#   SF8:  ceil(372 / 32) = 12, n = 68, 80.25 * 2.048 ms  =  164.352 ms
#   SF9:  ceil(368 / 36) = 11, n = 63, 75.25 * 4.096 ms  =  308.224 ms
#   SF11: ceil(360 / 36) = 10, n = 58, 70.25 * 16.384 ms = 1150.976 ms (DE on)
#   SF12: ceil(356 / 40) = 9,  n = 53, 65.25 * 32.768 ms = 2138.112 ms (DE on)
# Over the 15 s send interval of the IoT4Cows collars.
HAND_WORKED_MS = {7: 92.416, 8: 164.352, 9: 308.224, 11: 1150.976, 12: 2138.112}
HAND_WORKED_PERCENT = {7: 0.616, 8: 1.096, 9: 2.055}


def iot4cows_like(**overrides):
    fields = dict(payload_bytes=32, send_interval_s=15.0,
                  scenarios=("SF7", "SF8", "SF9"))
    fields.update(overrides)
    return helpers.study(**fields)


class TestAirtimeOfEachSF(unittest.TestCase):

    def setUp(self):
        self.block = analysis.airtime_table(iot4cows_like())

    def test_one_entry_per_simulated_sf(self):
        self.assertEqual(list(self.block["per_sf"]), ["SF7", "SF8", "SF9"])

    def test_the_airtimes_are_the_hand_worked_ones(self):
        for sf in (7, 8, 9):
            with self.subTest(sf=sf):
                self.assertAlmostEqual(
                    self.block["per_sf"][f"SF{sf}"]["airtime_ms"],
                    HAND_WORKED_MS[sf], places=9)

    def test_the_frame_is_timed_and_not_the_application_payload(self):
        # 133.632 ms is SF8 with the 32 bytes alone, the figure the published
        # article gives. The frame of 45 bytes must not collapse back to it.
        self.assertNotAlmostEqual(
            self.block["per_sf"]["SF8"]["airtime_ms"], 133.632, places=3)

    def test_the_occupancy_is_the_airtime_over_the_send_interval(self):
        for sf, percent in HAND_WORKED_PERCENT.items():
            row = self.block["per_sf"][f"SF{sf}"]
            with self.subTest(sf=sf):
                self.assertAlmostEqual(row["occupancy_fraction"],
                                       HAND_WORKED_MS[sf] / 15000.0, places=12)
                self.assertEqual(f"{100 * row['occupancy_fraction']:.3f}",
                                 f"{percent:.3f}")

    def test_the_numbers_are_the_engines_own(self):
        s = iot4cows_like()
        cfg = s.to_sim_config()
        for sf in (7, 8, 9):
            self.assertEqual(self.block["per_sf"][f"SF{sf}"]["airtime_ms"],
                             core.airtime_ms(cfg, sf))

    def test_a_longer_send_interval_lowers_the_occupancy_not_the_airtime(self):
        slow = analysis.airtime_table(iot4cows_like(send_interval_s=60.0))
        fast = self.block["per_sf"]["SF9"]
        self.assertEqual(slow["per_sf"]["SF9"]["airtime_ms"], fast["airtime_ms"])
        self.assertAlmostEqual(slow["per_sf"]["SF9"]["occupancy_fraction"],
                               fast["occupancy_fraction"] / 4.0, places=12)

    def test_low_data_rate_optimisation_is_reported_where_it_applies(self):
        block = analysis.airtime_table(helpers.study(
            payload_bytes=32, send_interval_s=15.0,
            scenarios=("SF9", "SF11", "SF12"),
            spreading_factors=(7, 8, 9, 10, 11, 12)))
        flags = {k: v["low_data_rate_optimisation"]
                 for k, v in block["per_sf"].items()}
        self.assertEqual(flags, {"SF9": False, "SF11": True, "SF12": True})
        self.assertAlmostEqual(block["per_sf"]["SF11"]["airtime_ms"],
                               HAND_WORKED_MS[11], places=9)
        self.assertAlmostEqual(block["per_sf"]["SF12"]["airtime_ms"],
                               HAND_WORKED_MS[12], places=9)

    def test_an_adaptive_scenario_lists_every_sf_it_may_assign(self):
        s = helpers.study(payload_bytes=32, send_interval_s=15.0,
                          scenarios=("MULTI",))
        block = analysis.airtime_table(s)
        allowed = core.parse_scenario("MULTI", s.to_sim_config())[1]
        self.assertEqual(list(block["per_sf"]), [f"SF{sf}" for sf in allowed])


class TestParametersAndDefinition(unittest.TestCase):

    def setUp(self):
        self.block = analysis.airtime_table(iot4cows_like())

    def test_the_parameters_the_airtime_depends_on(self):
        p = self.block["parameters"]
        self.assertEqual(
            (p["payload_bytes"], p["lorawan_overhead_bytes"], p["frame_bytes"]),
            (32, 13, 45))
        self.assertEqual((p["bandwidth_khz"], p["coding_rate"],
                          p["coding_rate_index"]), (125, "4/5", 1))
        self.assertEqual(p["preamble_symbols"], 8)
        self.assertIs(p["explicit_header"], True)
        self.assertIs(p["crc"], True)
        self.assertEqual(p["mean_send_interval_s"], 15.0)

    def test_the_overhead_is_the_studys_own(self):
        p = analysis.airtime_table(
            iot4cows_like(lorawan_overhead_bytes=0))["parameters"]
        self.assertEqual((p["frame_bytes"], p["lorawan_overhead_bytes"]), (32, 0))

    def test_the_definition_says_it_is_per_node(self):
        text = self.block["definition"]
        self.assertIn("one node", text)
        self.assertIn("per node", text)
        self.assertIn("not the offered load", text)
        self.assertIn("the whole frame", text)

    def test_the_constants_the_block_reports_are_the_formula_s(self):
        self.assertEqual(core.AIRTIME_PREAMBLE_SYMBOLS, 8)
        self.assertTrue(core.AIRTIME_CRC_ON)
        self.assertTrue(core.AIRTIME_EXPLICIT_HEADER)
        self.assertFalse(core.low_data_rate_optimisation(125, 10))
        self.assertTrue(core.low_data_rate_optimisation(125, 11))
        self.assertFalse(core.low_data_rate_optimisation(250, 11))


class TestWrittenAndRendered(TempStudy):

    def run_it(self, **kw):
        exp = run_exp(name="headline", scenarios=("SF7", "SF8", "SF9"), **kw)
        reproduce.run_experiment("tiny", exp, root=self.root, plot=False,
                                 log=lambda *_: None)
        return exp

    def capacity_json(self):
        path = os.path.join(self.root, "tiny", "outputs", "headline",
                            "capacity.json")
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    def test_the_experiment_that_asks_gets_the_block(self):
        self.run_it(tables=("capacity", "airtime"))
        doc = self.capacity_json()
        self.assertEqual(list(doc["airtime"]["per_sf"]), ["SF7", "SF8", "SF9"])
        self.assertAlmostEqual(doc["airtime"]["per_sf"]["SF8"]["airtime_ms"],
                               164.352, places=9)
        self.assertIn("capacity", doc)

    def test_every_other_experiment_keeps_its_keys(self):
        self.run_it()
        self.assertNotIn("airtime", self.capacity_json())

    def test_the_table_quotes_the_saved_numbers(self):
        exp = self.run_it(tables=("capacity", "airtime"))
        text = reproduce.render_tables("tiny", exp, root=self.root)
        for ms in ("92.416", "164.352", "308.224"):
            self.assertIn(ms, text)
        for pct in ("0.616%", "1.096%", "2.055%"):
            self.assertIn(pct, text)
        self.assertIn("Frame of 45 bytes: 32 of application payload plus 13 "
                      "of LoRaWAN header", text)
        self.assertIn("coding rate 4/5, 8 preamble symbols, explicit header, "
                      "CRC on", text)
        self.assertIn("Mean send interval 15 s", text)
        self.assertIn("per node", text)
        # The capacity table is still there, ahead of it.
        self.assertLess(text.index("Capacity"), text.index("92.416"))

    def test_the_table_needs_the_block(self):
        self.run_it()
        exp = run_exp(name="headline", scenarios=("SF7", "SF8", "SF9"),
                      tables=("airtime",))
        with self.assertRaises(ManifestError) as caught:
            reproduce.render_tables("tiny", exp, root=self.root)
        self.assertIn("no airtime block", str(caught.exception))


class TestManifestCheck(unittest.TestCase):

    def test_airtime_is_a_table_of_a_run(self):
        reproduce.check_manifest([run_exp(tables=("airtime",))])
        with self.assertRaises(ManifestError) as caught:
            reproduce.check_manifest([Experiment_sweep()])
        self.assertIn("airtime table is written by a run", str(caught.exception))

    def test_the_headline_of_iot4cows_asks_for_it(self):
        exps = reproduce.load_manifest("iot4cows")
        headline = next(e for e in exps if e.name == "headline")
        self.assertIn("airtime", headline.tables)
        self.assertIn("capacity", headline.tables)


def Experiment_sweep():
    return reproduce.Experiment(
        name="s", kind="sweep", description="t", n_runs=3, sim_time_s=300.0,
        base_seed=7, options=dict(scenario="SF8", low=2.0, high=3.0, steps=3),
        tables=("airtime",))


if __name__ == "__main__":
    unittest.main()
