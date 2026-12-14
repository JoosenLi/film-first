"""deckkit — describe a deck as slides and click states cut from the film's slide-variant renders (render.sh d).

A project's deck/spec.py imports this, defines META and plan(), and is read by gen.py.

    from deckkit import *
    m1 = marks('S1')
    META = dict(title='My talk', author='Me', title_runs=[('Film', 'accent2'), (' first', 'text1')])
    def plan():
        return [
          dict(layout='Title', title=True, subtitle='One line under the title', states=[dict(note='Opening line.')]),
          dict(chapter='I · The idea', refs='Author et al., Venue 2025', states=[
              dict(head='A build that changes the layout', note='Spoken line 1.', pic=gif('S1', m1['b0'], m1['h0'])),
              dict(head='Then something that moves in place', note='Spoken line 2.', pic=gif('S1', m1['b1'], m1['k1'], settle=loop_of(m1, 'osc'))),
          ]),
        ]

The one rule about motion:  a clip that CHANGES THE LAYOUT (things fly in, move, leave) plays once and then stays;
only motion that stays IN PLACE (a curve breathing, a clip playing in its frame) may loop.
"""
import os, json
W = os.environ.get('FILM_DIR', os.getcwd())
SLIDE_W, SLIDE_H = 13.333, 7.5
FRAME_W, FRAME_H = 14.2222, 8.0          # manim frame, in film units; 135 px per unit at 1080p
STAGE_Y = 1.2                            # top of the film stage on the slide, in inches (below chapter line and headline)
STAGE = (-7.1111, 7.1111, -2.6, 3.4)     # the part of the frame that goes on the slide: x0, x1, y0, y1 (captions live below y = -2.6)
FULL = STAGE

def marks(scene):
    return json.load(open(f'{W}/marks_{scene}_deck.json'))

def region_in(reg):
    """film region -> slide box in inches, at the same scale as the full stage"""
    x0, x1, y0, y1 = reg
    sx = SLIDE_W / FRAME_W
    return dict(x=(x0 + FRAME_W / 2) * sx, y=STAGE_Y + (STAGE[3] - y1) * sx, w=(x1 - x0) * sx, h=(y1 - y0) * sx)

def gif(scene, a, b, reg=FULL, loop=False, photo=False, settle=None):
    """A clip of the deck render of `scene` between times a and b (seconds, from marks()).
    loop=True      in-place motion: a seamless loop (a and b must show the same frame).
    loop=False     a build that changes the layout: plays ONCE, then is replaced by `settle`:
                     None            the finished layout as a still (default)
                     loop_of(m, k)   the finished layout with its in-place motion looping (marks k0, k1 from Talk.settle)
    photo=True     the region contains photographs or film frames (more colours, dithering)."""
    return dict(kind='gif', scene=scene, a=a, b=b, reg=reg, seamless=loop, photo=photo, settle=None if loop else (settle or ('still',)))

def loop_of(m, name):
    return ('loop', m[name + '0'], m[name + '1'])

def still(scene, t, reg=FULL):
    return dict(kind='still', scene=scene, t=t, reg=reg)

def clip(video, ss, t, box, vf='null', w=1400, h=None, loop=True):
    """a clip cut from any other video file (path), shown in `box` (inches); for in-place loops of existing footage"""
    return dict(kind='clip', video=video, ss=ss, t=t, vf=vf, w=w, h=h, box=box, seamless=loop)

def picture(path, box):
    return dict(kind='file', path=path, box=box)

def fit(path, box):
    """shrink `box` to the picture's aspect ratio, centred"""
    from PIL import Image
    w, h = Image.open(path).size
    s = min(box['w'] / w, box['h'] / h)
    return dict(x=box['x'] + (box['w'] - w * s) / 2, y=box['y'] + (box['h'] - h * s) / 2, w=w * s, h=h * s)

# ---- native, editable elements
def text_at(text, y, size=22, color='text1', h=0.6, until=None, x=0.9, w=None, align='center', mono=False):
    return dict(text=text, x=x, y=y, w=w or SLIDE_W - 2 * x, h=h, size=size, color=color, chip=False, until=until, align=align, mono=mono)

def chips_row(texts, y, size=18, h=0.5, until=None, gap=0.28):
    """a centred row of rounded labels; `until=k` removes them at click state k"""
    ws = [0.5 + len(t) * 0.135 * size / 18 for t in texts]
    x = (SLIDE_W - (sum(ws) + gap * (len(ws) - 1))) / 2
    out = []
    for t, w in zip(texts, ws):
        out.append(dict(text=t, x=x, y=y, w=w, h=h, size=size, chip=True, until=until)); x += w + gap
    return out
