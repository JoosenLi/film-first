"""filmkit — a small layer over manim for narrated, beat-timed scientific films.

A film project is a folder (env FILM_DIR, default: current directory) holding
    script.py        SCRIPT = {'S1': [dict(cap="caption", say="optional spoken text"), ...], ...}
    durations.json   written by tts.py: seconds of speech per beat
    scenes.py        one class per scene, subclassing Talk
Set DECK=1 to render the slide variant: no captions, no chapter tags, no headings (the deck supplies them as native text).
"""
import os, sys, json, importlib.util
import numpy as np
from manim import *

W = os.environ.get('FILM_DIR', os.getcwd())
DECK = os.environ.get('DECK', '0') == '1'

# ---- palette: one colour per idea. Rename the three accents for your own topic, then never change their meaning.
BG, TEXTC, GREY, SOFT, LINEC, PANEL = "#0b0e14", "#ece9e2", "#7e8590", "#b9bec7", "#2a303b", "#10141c"
BLUE_, GOLD_, CORAL, GREEN_ = "#58c4dd", "#ffd166", "#ff7a90", "#9ade8b"
config.background_color = BG
GAP = 0.55          # silence between two beats, in seconds

def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(W, name + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

SCRIPT = _load('script').SCRIPT
_d = os.path.join(W, 'durations.json')
DURS = json.load(open(_d)) if os.path.exists(_d) else {}


# ---------------------------------------------------------------- text
def T(s, size=30, color=TEXTC, **kw):
    return Tex(s, font_size=size, color=color, **kw)

def M(s, size=38, color=TEXTC, **kw):
    return MathTex(s, font_size=size, color=color, **kw)

def TT(s, size=24, color=TEXTC):
    """monospace, for code and quoted messages"""
    s = s.replace('_', r'\_').replace('#', r'\#').replace(' ', r'\ ')
    return Tex(r'\texttt{' + s + '}', font_size=size, color=color)

def TB(s, size, color, x, y, edge='l'):
    """text placed by its baseline, so words with and without descenders line up"""
    t = Tex('x', s, font_size=size, color=color)
    w = t[1]
    t.shift([0, y - t[0].get_bottom()[1], 0])
    ref = {'l': w.get_left, 'r': w.get_right}.get(edge, w.get_center)()[0]
    t.shift([x - ref, 0, 0])
    return w

def arrow(a, b, color=GREY, buff=0.14, sw=2.5):
    return Arrow(a, b, buff=buff, stroke_width=sw, color=color, tip_length=0.16,
                 max_tip_length_to_length_ratio=0.35, max_stroke_width_to_length_ratio=20)

def tick(size=30, color=GREEN_):
    return M(r'\checkmark', size=size, color=color)

def chip(s, size=24, color=SOFT):
    t = T(s, size, TEXTC)
    box = RoundedRectangle(corner_radius=0.16, width=t.width + 0.5, height=0.52, stroke_color=color, stroke_width=1.6, fill_color=PANEL, fill_opacity=1)
    return VGroup(box, t)

def bubble(lines, size=20, color=BLUE_, tcolor=TEXTC, pad=0.3):
    """a quoted message: use the author's real words"""
    txt = VGroup(*[TT(l, size, tcolor) for l in lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.13)
    box = RoundedRectangle(corner_radius=0.16, width=txt.width + 2 * pad, height=txt.height + 1.6 * pad, stroke_color=color, stroke_width=2.5, fill_color=PANEL, fill_opacity=1)
    txt.move_to(box)
    return VGroup(box, txt)


# ---------------------------------------------------------------- real material: prefer it to abstract icons
def img(path, width=None, height=None, pos=(0, 0, 0)):
    import PIL.Image as _P
    m = ImageMobject(np.array(_P.open(path).convert('RGBA')))
    if width is not None:
        m.width = width
    elif height is not None:
        m.height = height
    m.move_to(pos)
    return m

def framed(path, width, pos=(0, 0, 0), color=LINEC, sw=2, pad=0.0):
    im = img(path, width, pos=pos)
    fr = Rectangle(width=im.width + pad, height=im.height + pad, stroke_color=color, stroke_width=sw, fill_opacity=0).move_to(im)
    return Group(im, fr)

def clip_player(folder, width, pos, fps=30, loop_from=None):
    """plays a folder of extracted frames (f_0001.jpg ...) inside the film; set .on = True to start.
    loop_from=k makes it loop from frame k, so it can be exported later as an in-place loop."""
    from glob import glob as _g
    import PIL.Image as _P
    files = sorted(_g(os.path.join(W, folder, 'f_*.jpg')))
    def load(i):
        if i >= len(files) and loop_from is not None:
            i = loop_from + (i - loop_from) % (len(files) - loop_from)
        return np.array(_P.open(files[max(0, min(i, len(files) - 1))]).convert('RGBA'))
    m = ImageMobject(load(0)); m.width = width; m.move_to(pos)
    m.t = 0.0; m.on = False
    def up(mob, dt):
        if mob.on:
            mob.t += dt
        a = mob.pixel_array[0, 0, 3]
        arr = load(int(mob.t * fps)); arr[:, :, 3] = a
        mob.pixel_array = arr
    m.add_updater(up)
    return m


# ---------------------------------------------------------------- scene base: beats timed by the narration
class _Beat:
    def __init__(self, sc, i, extra):
        self.sc, self.i, self.extra = sc, i, extra
    def __enter__(self):
        sc = self.sc
        sc._t0 = sc.renderer.time
        sc.marks[f'b{self.i}'] = round(sc._t0, 4)
        sc.cap = None
        if not DECK:
            txt = SCRIPT[sc.sid][self.i]['cap'].replace('\n', r' \\ ')
            cap = Tex(txt, font_size=34, color=TEXTC).move_to([0, -3.22, 0]).set_opacity(0)
            cap.t = 0.0
            def up(m, dt):
                m.t += dt; m.set_opacity(min(1.0, m.t / 0.3))
            cap.add_updater(up)
            sc.add(cap); sc.cap = cap
        return self
    def __exit__(self, *a):
        sc = self.sc
        target = sc._t0 + DURS.get(f'{sc.sid}_{self.i}', 3.0) + GAP + self.extra
        rem = target - sc.renderer.time
        if rem < 0.3:
            if not DECK:
                print(f'!! OVERRUN {sc.sid}_{self.i}: the animation is {0.3 - rem:.2f}s longer than its narration', flush=True)
            rem = 0.3
        if rem - 0.25 > 0.04:
            sc.wait(rem - 0.25)
        sc.marks[f'h{self.i}'] = round(sc.renderer.time, 4)
        if sc.cap is not None:
            sc.cap.clear_updaters(); sc.cap.set_opacity(1)
            sc.play(FadeOut(sc.cap), run_time=0.25)
        else:
            sc.wait(0.25)
        sc.marks[f'e{self.i}'] = round(sc.renderer.time, 4)


class Talk(Scene):
    """One scene = one chapter. Usage:

        class S1(Talk):
            sid = 'S1'; tag = ('i', 'the key idea')
            def construct(self):
                self.open()
                with self.beat(0):          # lasts as long as narration line 0
                    self.play(...)
                    self.at(2.4)            # wait until 2.4 s into the beat (to land on a word)
                    self.play(...)
                self.close()
    """
    sid = None
    tag = None
    def setup(self):
        self.marks = {}
        self.cap = None
    def open(self):
        if self.tag and not DECK:
            n, name = self.tag
            self.tagm = Tex(r'\textsc{' + n + r'}\quad ' + name, font_size=22, color=GREY).to_corner(UL, buff=0.32)
            self.play(FadeIn(self.tagm), run_time=0.4)
        else:
            self.wait(0.4)
    def beat(self, i, extra=0.0):
        return _Beat(self, i, extra)
    def at(self, t):
        rem = self._t0 + t - self.renderer.time
        if rem > 0.04:
            self.wait(rem)
    def mark(self, name):
        """name a moment; the slide exporter cuts GIFs between marks"""
        self.marks[name] = round(self.renderer.time, 4)
    def settle(self, name, seconds=0.0, anims=None):
        """deck render only: hold the finished layout so that in-place dynamics can be exported as a seamless loop.
        Writes marks name+'0' and name+'1'. Give `seconds` (one period of whatever is moving) or `anims` (there-and-back)."""
        if not DECK:
            return
        self.marks[name + '0'] = round(self.renderer.time, 4)
        if anims:
            for a, rt in anims:
                self.play(a(), run_time=rt)
        elif seconds > 0:
            self.wait(seconds)
        self.marks[name + '1'] = round(self.renderer.time, 4)
    def fo(self, m):
        """film-only: invisible in the deck render, where native slide text replaces it"""
        if DECK:
            m.set_opacity(0)
        return m
    def heading(self, num, text):
        h = Tex(r'{\small\textsc{' + num + r'}}\quad ' + text, font_size=34, color=TEXTC).move_to([0, 2.75, 0])
        h[0][:len(num.replace(' ', ''))].set_color(GREY)
        return self.fo(h)
    def close(self, t=0.5):
        mobs = list(self.mobjects)
        if mobs:
            self.play(*[FadeOut(m) for m in mobs], run_time=t)
        self.wait(0.15)
        self.marks['end'] = round(self.renderer.time, 4)
        json.dump(self.marks, open(os.path.join(W, f"marks_{self.sid}_{'deck' if DECK else 'film'}.json"), 'w'), indent=1)
