from engine.palette_timing import (
    automatic_palette_phase,
    palette_cycle_position,
)


def close(a, b, eps=1e-6):
    assert abs(a - b) <= eps, (a, b)


# 2s hold + 1s transition.
i, n, blend = palette_cycle_position(0.0, 3, 2.0, 1.0)
assert (i, n) == (0, 1)
close(blend, 0.0)

i, n, blend = palette_cycle_position(1.999, 3, 2.0, 1.0)
assert (i, n) == (0, 1)
close(blend, 0.0)

i, n, blend = palette_cycle_position(2.5, 3, 2.0, 1.0)
assert (i, n) == (0, 1)
close(blend, 0.5)

i, n, blend = palette_cycle_position(3.0, 3, 2.0, 1.0)
assert (i, n) == (1, 2)
close(blend, 0.0)

i, n, blend = palette_cycle_position(6.0, 3, 2.0, 1.0)
assert (i, n) == (2, 0)
close(blend, 0.0)

# An enabled palette hold disables a second, effect-local color clock.
assert automatic_palette_phase(12.5, {"palette_delay": 2.0}) == 0.0
assert automatic_palette_phase(12.5, {"palette_delay": 0.0}) == 12.5

from engine.renderer import Renderer, DEFAULT_PARAMS
from engine.effects import WaveEffect, EFFECTS, projection
from blade.layout import NORMALIZED_CENTERS

red, green, blue = (255,0,0), (0,255,0), (0,0,255)
r = Renderer(None)
r.set_effect("Wave")
r._previous_colors = None
r.update_params(angle=0, brightness=1, speed=1, palette_transition=1, palette_delay=2)
r.set_palette([red,green,blue]+[blue]*5)
for i in range(15):
    t = 100 + i*3
    expected = [red,green,blue][i%3]
    for moment in (t,t+1,t+2):
        frame = r.render_frame(moment,desktop=False)
        assert set(frame.values()) == {expected}, (moment,expected)
    middle = r.render_frame(t+2.5,desktop=False)
    assert len(set(middle.values()))>2
    order = sorted(middle,key=lambda k:NORMALIZED_CENTERS[k][0])
    values = [middle[k][i%3] for k in order]
    assert values==sorted(values), "front reversed or doubled"
assert not r._palette_cycle_states

p = dict(DEFAULT_PARAMS, angle=180, speed=2, palette_transition=1, palette_delay=0)
wave = WaveEffect()
assert set(wave.render(0,[red,green],p).values())=={red}
assert set(wave.render(0.5,[red,green],p).values())=={green}
assert set(wave.render(1,[red,green],p).values())=={red}
for a in (0,45,90,180,225,270):
    coords = projection(a)
    assert min(coords.values())==0 and max(coords.values())==1
for name,cls in EFFECTS.items():
    if name.startswith("Screen"): continue
    for pal in ([red], [red,green], [red,green]*8):
        frame=cls().render(123.0,pal,p)
        assert frame, name
print("palette timing and effects tests: OK")
