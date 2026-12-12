import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from engine.sequences import Player, Sequence, factory, validate, save, step


class SequenceTests(unittest.TestCase):
    def test_startup(self):
        seq = Sequence(validate(factory())[0])
        base = {"ESC": (240, 120, 60)}
        self.assertEqual(seq.duration, 5000)
        self.assertEqual(seq.draw(base, 0)["ESC"], (0, 0, 0))
        self.assertEqual(seq.draw(base, 550)["ESC"], (87, 249, 238))
        self.assertEqual(seq.draw(base, 4500)["ESC"], (120, 60, 30))
        self.assertEqual(seq.draw(base, 5000), base)

    def test_order_and_overlap(self):
        d = factory()[1]
        d["steps"] = [step("SA", 0, 100, "#ff0000", 100, attack=0, fade=0)]
        for order, expected in [(0,"SA"), (1,"S"), (2,"A"), (3,"S")]:
            d["steps"][0]["order"] = order
            self.assertEqual(list(Sequence(d).draw({}, 10)), list(expected))
        self.assertEqual(list(Sequence(d).draw({}, 210)), ["S"])
        self.assertEqual(list(Sequence(d).draw({}, 410)), ["A"])

    @patch("engine.sequences.time.perf_counter", return_value=0)
    def test_multiple(self, _clock):
        player = Player()
        a,b,c = factory()
        player.play("intro", Sequence(a))
        player.play("pulse", Sequence(c))
        self.assertIn("W", player.render({}, 0.5))
        player.render({}, 6)
        self.assertEqual(player.names(), ["pulse"])
        player.play("pulse", Sequence(c), toggle=True)
        self.assertFalse(player.names())

    def test_atomic_save(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "animations.json"
            items = factory()
            save(path, items)
            items[0]["hot"] = items[1]["hot"] = 2
            with self.assertRaises(ValueError):
                save(path, items)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), factory())


if __name__ == "__main__":
    unittest.main()
