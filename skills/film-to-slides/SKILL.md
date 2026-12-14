---
name: film-to-slides
description: Cut a manim film (made with the paper-to-film skill) into an editable PowerPoint deck - one slide per chapter, one click per narration beat, motion as GIFs, all text native, click animations and transitions added. Use when asked to turn an explainer film or animation into slides, to make animated scientific slides, or to build a PowerPoint deck whose animations follow the mathematics.
license: MIT
compatibility: Needs Python 3.10+ with Pillow, ffmpeg, gifsicle, Node.js with the pptxgenjs package; LibreOffice and poppler (pdftoppm) for the visual check. The film must have been rendered with paper-to-film's render.sh in mode d.
metadata:
  version: "1.0"
---

# Film to slides

The film already holds every animation, computed from its formulas and timed to its sentences. The deck is cut out of it: **each chapter becomes a slide, each beat becomes a click.**

Why GIFs: an agent is not yet accurate at cutting video (clips come out a little long or short), and embedded video brings players, codecs and click-to-play. A GIF exported between two named marks of the render is exactly the beat, plays by itself, and loops when it should. (Animated SVG is not an alternative: PowerPoint shows it as a still image.)

## The rules

Motion
- **A clip that changes the layout does not loop.** Things that fly in, move, grow a diagram or leave: play once, then stay as the finished layout. A build that repeats looks broken.
- **Only motion that stays in place may loop**: a curve breathing with its parameter, a clip playing inside its frame. After a build, the picture is replaced by the same layout with only that in-place motion looping.
- **Decide per click state, from what the beat is about**, not from what happens to move. Read the narration line and ask what the audience should watch:
  - the *arrival* of the content (a diagram assembling, a list growing, panels sliding into place): it plays once and stays;
  - the *dynamics themselves* (a width changing with its parameter, a wave propagating, a reconstruction converging): they loop, at a fixed position;
  - both (the scene assembles, then something meaningful keeps moving): build once, then loop only the moving part in place (`settle=loop_of(...)`);
  - motion that is only decoration or a transition: it plays once, or becomes a still.
  When the meaning is not clear from the narration, it plays once: a missing loop is harmless, a repeating build looks broken. Tell the author which states you made loop, so they can overrule you.
- **Never a still picture under a moving one.** When a new picture enters, the old one leaves in the same click.
- Motion is GIF, not MP4. Every GIF is composited on exactly the slide's background colour, so no rectangle or border shows.

Clicks
- **Every click changes something** (the build refuses a click that does not).
- **The last click of a slide goes to the next slide**, and the transition plays by itself.
- Speaker notes carry the narration, one line per click, marked `[click]`.

Text and layout
- **Native PowerPoint text wherever possible**: chapter line, headline of each click state, lists, labels, chips, links, references. It must stay editable. Hide the film's own captions and headings in the slide render (`DECK=1`, `self.fo(...)`), do not bake them into GIFs.
- Same colours, same meaning as the film (theme colours: text1, text2, accent1 = blue, accent2 = gold, accent3 = coral, accent4 = green).
- Page numbers large enough to read from the back (16 pt, bottom right). References as a tiny footnote (9 pt italic) at the bottom of the slide they belong to.
- No stray fragments, frames or borders. Deck under about 100 MB (lower `gif_width` or `gif_fps` in `META`).

## Workflow

`FILM_DIR` is the film project. Scripts are used in place.

1. **Mark the film.** In the scenes, name the moments where a slide state starts and ends with `self.mark('name')` (every beat already has `b<i>` start, `h<i>` end of hold, `e<i>` end). For a state that should end in an in-place loop, add after the build:
   ```python
   self.mark('built')
   self.settle('breathe', anims=[(lambda: sig.animate.set_value(1.6), 1.4), (lambda: sig.animate.set_value(1.0), 1.4)])
   # or: self.settle('clip', 15.5)   -> hold for one period of whatever is already moving
   ```
   `settle` runs only in the slide render and writes marks `breathe0`/`breathe1`; it must end on the frame it started from. Wrap film-only headings in `self.fo(...)`.
2. **Render the slide variant**: `paper-to-film/scripts/render.sh d scenes.py S1 S2 ...` (1080p, 20 fps, no captions) -> `out_d_<scene>.mp4`, `marks_<scene>_deck.json`.
3. **Plan the deck** in `deck/spec.py` with `scripts/deckkit.py` (see `assets/example/deck/spec.py`):
   - `gif(scene, a, b)` a build: plays once, then a still of the finished layout;
   - `gif(scene, a, b, settle=loop_of(m, 'breathe'))` a build, then the in-place loop;
   - `gif(scene, a, b, loop=True)` pure in-place motion: loops (a and b must show the same frame);
   - `reg=(x0, x1, y0, y1)` crops a region of the stage (film units); `photo=True` for regions with photographs or film frames;
   - `clip(video, ss, t, box)` an in-place loop from other footage; `picture(path, box)` a static image; `'keep'` keeps the previous picture; `None` removes it;
   - `head=` the native headline of the state, `note=` its spoken line, `natives=` native text and chips (`text_at`, `chips_row`), `bullet=` a checklist line, `refs=` the footnote.
   For every state, apply the motion rules above (layout change: once; dynamics in place: loop; both: build then in-place loop) and list your choices for the author.
4. **Build**: `python scripts/gen.py` (cuts GIFs and stills into `deck/build/`), `node scripts/build.js` (pptxgenjs; `npm install pptxgenjs` once), `python scripts/post.py "Deck name"` (theme colours, fade transitions, click animations, the build-to-settled swaps) -> `out/<Deck name>.pptx`.
5. **Look at every click state**: `python scripts/qa.py` renders each state of each slide (`deck/qa/sheet*.png`, one row per slide, one column per click) and checks the machine-checkable rules. Look at every tile: overflowing headlines, leftovers from the previous state, anything under or over a picture.
6. **Deliver, and say what is unverified.** LibreOffice renders states, not playback: GIF timing and click behaviour must be tried once in PowerPoint itself (see below).

## To check in PowerPoint itself

- A build GIF is followed by an automatic "After Previous" swap to the finished layout, delayed by the build's length. Whether PowerPoint starts a GIF when the slide opens or when the picture appears differs between versions; either way the state ends on the finished layout and nothing loops, but in the first case a build revealed by a click shows only its last frame.
- Clicking while a build is still playing should jump to the finished layout; confirm on the presenting machine.
- Fonts: the deck uses a font that ships with Office (Cambria by default); change `font` in `META` if needed.

## Be honest about the result

On screen the deck plays smoothly; in edit view a slide is a stack of pictures and text boxes, one set per click state. That is the price of this method. Keep the stack tidy (named shapes: `Pic k`, `Settled k`, `Head k`), never hide leftovers behind other shapes, and tell the author what the edit view looks like.

More detail, including how the animation XML is written: `references/powerpoint-rules.md`.

## Scripts

| Script | What it does |
|---|---|
| `scripts/deckkit.py` | The vocabulary for `deck/spec.py`: regions, marks, `gif`, `loop_of`, `still`, `clip`, `picture`, `text_at`, `chips_row` |
| `scripts/gen.py` | Cuts every picture from the slide-variant renders; play-once GIFs have no loop block; writes `deck/spec.json` |
| `scripts/build.js` | Builds `deck/stage1.pptx` with native text, named shapes, notes, sections; writes `deck/anim.json` |
| `scripts/post.py` | Theme colours, transitions, click animations and automatic swaps; writes `out/<name>.pptx` |
| `scripts/qa.py` | Renders every click state to contact sheets; checks empty clicks, GIF backgrounds, looping builds |
