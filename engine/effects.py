"""Lighting patterns. One clock per running instance, shared between all keys."""
import math
from functools import lru_cache, partial

from blade.layout import NORMALIZED_CENTERS
from .colors import clamp01, hsv, mix, multiply, palette_sample
from .effect_config import EFFECT_PARAMETER_SCHEMA

TAU = math.tau
KEYS = tuple(NORMALIZED_CENTERS.items())
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)


@lru_cache(maxsize=64)
def projection(angle):
    a = math.radians(angle)
    dx, dy = math.cos(a), math.sin(a)
    pos = {k: x*dx+y*dy for k,(x,y) in KEYS}
    low, high = min(pos.values()), max(pos.values())
    return {k: (v-low)/max(1e-9, high-low) for k,v in pos.items()}


def smooth(x):
    u = clamp01(x)
    return u*u*(3-2*u)


def pulse(cycles):
    return 0.5 + 0.5*math.cos(TAU*cycles)


def gaussian(x):
    return math.exp(-0.5*x*x)


def ramp(colors, x):
    if len(colors)==1:
        return multiply(colors[0],clamp01(x))
    return palette_sample(colors, x, False)


def distinct(palette):
    colors = []
    for color in palette:
        if not colors or color != colors[-1]:
            colors.append(color)
    if len(colors)>1 and colors[0]==colors[-1]:
        colors.pop()
    return colors or [BLACK]


class Clock:
    """Carry fractional phase through speed changes. Never scale system uptime."""
    def __init__(self):
        self.previous = None
        self.position = 0.0

    def advance(self, now, rate):
        if self.previous is not None:
            self.position += max(0.0,now-self.previous)*rate
        self.previous = now
        return self.position


class Effect:
    def __init__(self, name, draw):
        self.name = name
        self.draw = draw
        self.clock = Clock()

    def close(self):
        pass

    def render(self, t, palette, p):
        phase = self.clock.advance(t,max(0.01,p["speed"]))
        return self.draw(phase, palette or [BLACK], p)

    def frame(self, now, palette, p):
        return self.render(now, palette, p)


class Timed(Effect):
    """For these patterns the user sets hold and fade separately in seconds."""
    def __init__(self):
        self.clock = Clock()

    def render(self, t, palette, p):
        colors = distinct(palette)
        hold = max(0, p.get("palette_delay",0))
        fade = max(0.05,p.get("palette_transition",0.6))/max(0.05,p["speed"])
        interval = hold+fade
        phase = round(self.clock.advance(t,1/interval), 10)
        return self.paint(phase, colors, p, interval/fade)


class WaveEffect(Timed):
    name = "Wave"

    def paint(self, phase, colors, p, ratio):
        if len(colors)==1:
            colors.append(multiply(colors[0],0.05))
        count = len(colors)
        phase %= count
        span = p.get("wave_span",1)
        reverse = p.get("wave_reverse",0)>=0.5
        softness = p.get("wave_smooth",0.85)
        depth = p.get("wave_depth",0)
        out = {}
        for k,x in projection(p["angle"]).items():
            position = round(phase-(1-x if reverse else x)*span*count, 10)
            i = math.floor(position)
            u = clamp01(1-(1-(position-i))*ratio)
            color = mix(colors[i%count],colors[(i+1)%count],u+(smooth(u)-u)*softness)
            out[k] = multiply(color,1-depth*(1-pulse(position/count)))
        return out


class SweepEffect(Timed):
    name = "Color Sweep"

    def paint(self, phase, colors, p, ratio):
        i = math.floor(phase)
        progress = clamp01(1-(1-(phase-i))*ratio)
        a,b = colors[i%len(colors)], colors[(i+1)%len(colors)]
        width = max(0.025,p.get("wave_width",0.45))
        reverse = p.get("wave_bounce",0)>=0.5 and i%2
        out = {}
        for k,x in projection(p["angle"]).items():
            u = clamp01((progress*(1+width)-(1-x if reverse else x))/width)
            blend = u+(smooth(u)-u)*p.get("wave_softness",1)
            crest = 4*blend*(1-blend)
            color = mix(a,b,blend) if len(colors)>1 else multiply(a,0.1+0.9*crest)
            out[k] = mix(color,WHITE,crest*p.get("wave_highlight",0))
        return out


class ColorCycleEffect(Timed):
    name = "Color Cycle"

    def paint(self, phase, colors, p, ratio):
        i = math.floor(phase)
        u = smooth(1-(1-(phase-i))*ratio)
        color = mix(colors[i%len(colors)],colors[(i+1)%len(colors)],u)
        return dict.fromkeys(NORMALIZED_CENTERS,color)


def solid(t,c,p):
    return dict.fromkeys(NORMALIZED_CENTERS,c[0])


def gradient(t,c,p):
    repeat = p["gradient_repeat"]
    offset = p["gradient_offset"]
    return {k: palette_sample(c,x*repeat+offset-t/8)
            for k,x in projection(p["angle"]).items()}


def rainbow(t,c,p):
    return {k: hsv(x*p["rainbow_width"]+p["hue_shift"]-t/8,p["rainbow_saturation"],1)
            for k,x in projection(p["angle"]).items()}


def breathe(t,c,p):
    light = (1-pulse(t/4))**p["breathing_curve"]
    gain = p["breathing_min"]+(1-p["breathing_min"])*light
    return dict.fromkeys(NORMALIZED_CENTERS,multiply(palette_sample(c,t/(4*len(c))),gain))


def sine(t,c,p):
    a = math.radians(p["angle"])
    dx,dy = math.cos(a),math.sin(a)
    f = TAU*p["wave_frequency"]
    return {k:ramp(c,(0.5+0.5*math.sin((x*dx+y*dy)*f-t*2.1))**p["wave_sharpness"])
            for k,(x,y) in KEYS}


def crossing(t,c,p):
    along = projection(p["angle"])
    across = projection(p["angle"]+90)
    f = p["wave_frequency"]
    m = p["dual_mix"]
    out = {}
    for k,_ in KEYS:
        intensity = (1-m)*pulse(f*along[k]-t/4)+m*pulse(f*across[k]+t/5)
        out[k] = ramp(c,intensity**p["wave_sharpness"])
    return out


def scanner(t,c,p):
    center = 1-pulse(t/6)
    width = max(0.005,p["scanner_width"])
    base = multiply(c[0],p["scanner_floor"])
    out = {}
    for k,x in projection(p["angle"]).items():
        d = (x-center)/width
        core = gaussian(d)
        light = core+(1-core)*p["scanner_halo"]*gaussian(d/3)
        out[k] = mix(base,c[-1],light*p["scanner_glow"])
    return out


def comet(t,c,p):
    along = projection(p["angle"])
    across = projection(p["angle"]+90)
    width = max(0.01,p["comet_width"])
    length = max(0.02,p["comet_tail"])
    # Let the tail fade out before the next pass.
    center = (t/4%1)*(1+length+6*width)-3*width
    out = {}
    for k,_ in KEYS:
        d = center-along[k]
        y = across[k]-p["comet_lane"]
        core = gaussian(d/width)*gaussian(y/max(0.1,width*2))
        trail = smooth(1-max(0,d)/length)*gaussian(y/0.19)
        if d<0:
            trail *= gaussian(d/width)
        power = core+(1-core)*trail*0.65
        out[k] = mix(multiply(c[0],0.04),ramp(c,power),power)
    return out


def rings(t,c,p,beams=False):
    out = {}
    for k,(x,y) in KEYS:
        radius = math.hypot(x-p["center_x"],(y-p["center_y"])*0.42)
        if beams:
            phase = radius*p["ring_count"]-t/2
            glow = gaussian(((phase+0.5)%1-0.5)/max(0.01,p["ring_width"]))
            out[k] = multiply(palette_sample(c,radius-t/12),0.08+0.92*glow)
        else:
            phase = radius*p["radial_density"]-t/5
            out[k] = palette_sample(c,phase) if len(c)>1 else multiply(c[0],pulse(phase))
    return out


def stars(t,c,p):
    out = {}
    for i,(k,_) in enumerate(KEYS):
        rate = 0.17+0.31*((i*0.75487766)%1)
        phase = t*rate+i*0.61803399
        light = pulse(phase)**(p["twinkle_sharpness"]/p["twinkle_density"])
        floor = p["twinkle_floor"]
        out[k] = multiply(palette_sample(c,i*0.381966+t/24),floor+(1-floor)*light)
    return out


def matrix(t,c,p):
    out = {}
    length = max(0.04,p["matrix_trail"])
    for k,(x,y) in KEYS:
        column = round(x*23)
        rate = 0.28+0.23*((column*0.618)%1)
        spacing = (1.2+length)/p["matrix_density"]
        head = (t*rate*(1.2+length)+column*0.75487766*spacing)%spacing-0.1
        d = (head-y+0.1)%spacing-0.1
        v = gaussian(d/0.056) if d<0 else smooth(1-d/length)
        out[k] = multiply(ramp(c,0.2+0.8*v),0.035+0.965*v)
    return out

def aurora(t,c,p):
    out = {}
    n = p["aurora_detail"]
    for k,(x,y) in KEYS:
        bend = math.sin(5*x+t*0.65)*0.22+math.cos(9*x-t*0.46)*0.1
        field = y-0.5-bend
        ribbon = gaussian(field*2.7)
        shimmer = 0.86+0.14*math.cos(22*n*x+field*3+t)
        amount = p["aurora_glow"]
        color = palette_sample(c,x*0.6+field*0.22-t/16)
        out[k] = multiply(color,1-amount+amount*ribbon*shimmer)
    return out


def plasma(t,c,p):
    out = {}
    f = p["plasma_detail"]*TAU
    for k,(x,y) in KEYS:
        a = math.sin(x*f+t)
        b = math.cos(y*f*0.55-t*1.37)
        z = math.sin((x+y)*f+a*b*p["plasma_warp"]-t*0.7)
        out[k] = ramp(c,0.5+(a+b+z)/6)
    return out


def flame(t,c,p):
    out = {}
    for k,(x,y) in KEYS:
        turbulence = (math.sin(x*21+t*3+y*5)+0.45*math.cos(43*x-t*4+y*9)
                      +0.25*math.sin(65*x+6*t))
        heat = 1-(1-y)/p["fire_height"]+0.15*turbulence*p["fire_turbulence"]
        out[k] = ramp(c,smooth(heat))
    return out


def ocean(t,c,p):
    out = {}
    for k,(x,y) in KEYS:
        ripple = math.sin(x*8+y*3-t)+0.4*math.cos(x*19-y*4+t*1.7)
        value = 0.68-y*0.36+0.22*p["ocean_chop"]*ripple
        out[k] = ramp(c,clamp01(value)**p["ocean_depth"])
    return out


def neon(t,c,p):
    out = {}
    for k,x in projection(p["angle"]).items():
        y = NORMALIZED_CENTERS[k][1]
        bend = math.sin(y*5+x*4+t*0.9)*0.09*p["flow_twist"]
        phase = x*p["flow_width"]+bend-t/7
        out[k] = multiply(palette_sample(c,phase),0.38+0.62*pulse(phase))
    return out


def lava(t,c,p):
    centers = [(0.5+0.42*math.sin(t*r+i*2.4),0.5+0.55*math.cos(t*r*1.4+i*3.1))
               for i,r in enumerate((0.39,0.53,0.68,0.29))]
    out = {}
    unit = 2*p["lava_blob_size"]**2
    for k,(x,y) in KEYS:
        heat = sum(math.exp(-((x-a)**2+0.18*(y-b)**2)/unit) for a,b in centers)
        out[k] = ramp(c,1-math.exp(-heat*p["lava_contrast"]))
    return out


PATTERNS = {
    "Static": solid, "Gradient": gradient, "Rainbow": rainbow,
    "Breathing": breathe, "Sine Wave": sine, "Dual Wave": crossing,
    "Scanner": scanner, "Comet": comet, "Radial": rings,
    "Pulse Rings": partial(rings,beams=True), "Twinkle": stars, "Matrix": matrix,
    "Aurora": aurora, "Plasma": plasma, "Fire": flame, "Ocean": ocean,
    "Neon Flow": neon, "Lava Lamp": lava,
}
EFFECTS = {name: partial(Effect,name,draw) for name,draw in PATTERNS.items()}
EFFECTS.update({cls.name:cls for cls in (WaveEffect,SweepEffect,ColorCycleEffect)})
assert EFFECTS.keys() == EFFECT_PARAMETER_SCHEMA.keys()
