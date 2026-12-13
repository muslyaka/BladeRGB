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
from engine.effects import WaveEffect, SweepEffect, EFFECTS, projection
from blade.layout import NORMALIZED_CENTERS

red, green, blue = (255,0,0), (0,255,0), (0,0,255)
r = Renderer(None)
r.set_effect("Color Sweep")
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
wave = SweepEffect()
assert set(wave.render(0,[red,green],p).values())=={red}
assert set(wave.render(0.5,[red,green],p).values())=={green}
assert set(wave.render(1,[red,green],p).values())=={red}
assert not any(name.startswith("Screen") for name in EFFECTS)
r.set_effect("Wave")
r._previous_colors = None
r.update_params(angle=0, brightness=1, speed=1, palette_transition=1, palette_delay=2)
r.set_palette([red,green,blue]+[blue]*5)
left = min(projection(0),key=projection(0).get)
for i in range(15):
    t = 100 + i*3
    first = r.render_frame(t, desktop=False)
    held = r.render_frame(t+1.7, desktop=False)
    assert first[left]==held[left]==[red,green,blue][i%3]
    assert first != held
    assert r.render_frame(t+2.5, desktop=False)[left] != first[left]
assert not r._palette_cycle_states
for angle in [0,90,180,270]:
    coords = projection(angle)
    clock = WaveEffect()
    settings = dict(p,angle=angle,wave_span=1)
    a = clock.render(100,[red,green,blue],settings)
    b = clock.render(101.5,[red,green,blue],settings)
    assert a==b
    assert len({tuple(round(x) for x in v) for v in a.values()})>3
    # Each key passes red just once in a full palette cycle.
    k=min(coords,key=coords.get)
    assert sum(clock.render(101.5+j/100,[red,green,blue],settings)[k][0]>254.99 for j in range(150))==1
for a in (0,45,90,180,225,270):
    coords = projection(a)
    assert min(coords.values())==0 and max(coords.values())==1
for name,cls in EFFECTS.items():
    for pal in ([red], [red,green], [red,green]*8):
        frame=cls().render(123.0,pal,p)
        assert frame, name
from engine.effect_config import DESCRIPTIONS, controls, defaults
import time

assert DESCRIPTIONS.keys() == EFFECTS.keys()
for name, factory in EFFECTS.items():
    params = dict(DEFAULT_PARAMS, **defaults(name))
    fx = factory()
    start = time.perf_counter()
    samples = set()
    for step in range(120):
        frame = fx.frame(90000+step/30,[red,green,blue],params)
        assert frame.keys() == NORMALIZED_CENTERS.keys()
        samples.add(bytes(round(v) for rgb in frame.values() for v in rgb))
    assert name == "Static" or len(samples)>10, name
    print(name, round((time.perf_counter()-start)*1000/120,3), "ms/frame including validation")
    for control in controls(name):
        assert control["key"] in DEFAULT_PARAMS
        for edge in ("min","max"):
            fx.frame(90005,[blue],dict(params, **{control["key"]:control[edge]}))
print("palette timing and effects tests: OK")
