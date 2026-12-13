import unittest
from unittest.mock import patch

from engine.reactive import ReactiveInput


class HoldTests(unittest.TestCase):
    def test_altgr(self):
        for prefix in ([], [{"LCTRL"}], [{"RALT"}]):
            keys = ReactiveInput()
            for frame in prefix + [{"RALT","LCTRL"}, {"RALT","LCTRL","A"}, {"LCTRL"}, set()]:
                keys._poll_keys(frame)
                self.assertNotIn("LCTRL", keys._held)
            self.assertEqual([k for k,_ in keys.events], ["RALT","A"])
            self.assertNotIn("LCTRL", keys._released)
            self.assertFalse(keys._held)

    def test_real_control_chord_and_short_tap(self):
        keys = ReactiveInput()
        for frame in [{"LCTRL"}, {"LCTRL"}, {"LCTRL","RALT"}]:
            keys._poll_keys(frame)
        self.assertEqual(keys._held, {"LCTRL","RALT"})
        keys._poll_keys(set())
        keys._poll_keys({"LCTRL"})
        keys._poll_keys(set())
        self.assertEqual([k for k,_ in keys.events],["LCTRL","RALT","LCTRL"])
        self.assertFalse(keys._held)

    @patch("engine.reactive.time.perf_counter")
    def test_chord(self, clock):
        for mode in ("Key Flash", "Glow", "Ripple"):
            with self.subTest(mode=mode):
                keys = ReactiveInput()
                base = {"A": (0, 0, 0), "S": (0, 0, 0)}

                def frame(t, hold=True):
                    return keys.apply(base, t, color=(200, 0, 0), strength=0.8,
                                      decay=1, mode=mode, hold=hold)

                clock.return_value = 1
                keys.press("A")
                keys.press("A")
                keys.press("S")
                self.assertEqual(keys.total_events, 2)
                self.assertEqual(frame(5, False)["A"], base["A"])
                self.assertEqual(frame(5)["A"][0], 160)
                clock.return_value = 5
                keys.release("A")
                self.assertEqual(frame(5.5)["A"][0], 80)
                self.assertEqual(frame(5.5)["S"][0], 160)
                self.assertEqual(frame(6)["A"], base["A"])
                clock.return_value = 7
                keys.press("A")
                clock.return_value = 7.125
                keys.release("A")
                self.assertEqual(frame(7.625)["A"][0], 80)
                keys.stop()
                self.assertEqual(frame(8), base)


if __name__ == "__main__":
    unittest.main()
