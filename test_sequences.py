import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from engine.sequences import Player, Sequence, factory, validate, save, step


class SequenceTests(unittest.TestCase):
    def test_repeated_keys(self):
        d = factory()[1]
        d["steps"] = [step("WAW", 0, 100, "#ff0000", 100, attack=0, fade=0)]
        seq = Sequence(d)
        self.assertEqual(seq.duration, 300)
        self.assertEqual([list(seq.draw({}, t)) for t in (20,120,220)], [["W"],["A"],["W"]])
        d["steps"][0]["order"] = 0
        self.assertEqual(len(Sequence(d).clips[0][0]), 2)

    def test_boot_handoff(self):
        from boot_intro import read_intro, play
        from boot_guard import consume, mark_played
        from unittest.mock import Mock
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            device = Mock()
            base = {"ESC": (10,20,30)}
            play(device, read_intro(path), base, iter([0,0,0.01,5]).__next__, lambda t: None)
            self.assertEqual(device.send_colors.call_count, 2)
            device.send_colors.assert_called_with(base)
            with patch("boot_guard.boot_id",return_value=111):
                mark_played(path)
                self.assertTrue(consume(path))
                self.assertFalse(consume(path))
                mark_played(path)
            with patch("boot_guard.boot_id",return_value=222):
                self.assertFalse(consume(path))
            save(path/"animations.json", [])
            self.assertIsNone(read_intro(path))

    def test_live_handoff(self):
        from boot_intro import boot_renderer, play
        from boot_guard import mark_played, take_frame
        from unittest.mock import Mock
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            scene = dict(effect="Static", palette=["#ff0000","#00ff00"],
                         params={"brightness": 0.5},
                         paint={"colors": {"W": "#0000ff"}},
                         layers=[dict(type="Static", mask="WASD", color=[0,200,0])])
            (path / "settings.json").write_text(json.dumps({"last_state":scene}))
            renderer = boot_renderer(path)
            frame = renderer.render_frame(12, desktop=False)
            self.assertEqual(frame["ESC"], (128,0,0))
            self.assertEqual(frame["W"], (0,0,128))
            self.assertEqual(frame["A"], (0,100,0))
            device = Mock()
            current = lambda t: {"W": (int(t*10), 0, 0)}
            last = play(device, Sequence(factory()[0]), current,
                        iter([0, 0, 0.01, 5, 5.01, 6]).__next__, lambda t: None,
                        waiting=iter([False,True]).__next__, deadline=10)
            self.assertEqual(last["W"], (60,0,0))
            with patch("boot_guard.boot_id", return_value=25):
                mark_played(path,last)
                renderer.resume_frame(take_frame(path))
                self.assertIsNone(take_frame(path))
            self.assertEqual(renderer.render_frame(renderer._transition_started, desktop=False)["W"],last["W"])

    def test_desktop_frame_loop(self):
        from engine.renderer import Renderer
        from unittest.mock import Mock
        device = Mock()
        renderer = Renderer(device)
        def receive(frame):
            if renderer.frame_counter >= 1:
                renderer._stop.set()
        device.send_colors.side_effect = receive
        renderer._loop()
        self.assertIsNone(renderer.last_error)
        self.assertEqual(renderer.frame_counter, 2)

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
