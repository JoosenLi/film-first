# PowerPoint rules: the long version

## Anatomy of a slide

- Layout `Content`: chapter line (title placeholder, 13 pt, top left), page number (16 pt, bottom right). Layout `Title`: the title in the middle, optional subtitle and link under it.
- Headline: one native text box per click state (22 pt, centred, y = 0.62 in). The new one fades in as the old one disappears.
- Stage: the film's stage (y from -2.6 to 3.4 film units) mapped at full slide width below the headline; `region_in(reg)` converts any film region to inches at the same scale, so a cropped GIF sits exactly where it sat in the film.
- Footnote: references, 9 pt italic, bottom left, only on the slide that uses them.
- Notes: the narration, one paragraph per click, then `[click → next slide]`.

## Which kind of motion?

| The clip... | Kind | In `spec.py` | In PowerPoint |
|---|---|---|---|
| brings elements in, moves them, grows a diagram, removes them | build | `gif(s, a, b)` | plays once, then a still takes its place |
| does the above and then something keeps moving in place | build + loop | `gif(s, a, b, settle=loop_of(m, 'k'))` | plays once, then the same layout with only the in-place motion looping |
| only moves in place (parameter sweep, clip in a frame) | loop | `gif(s, a, b, loop=True)` | loops |

Worked examples (from the talk these skills were made for):
- Code on the left, its render on the right, then the curve stretches with sigma: the code and the panel arriving is a build (once); the stretching curve is the point of the beat (loop in place).
- Three film clips side by side under a title: they sit at fixed positions and their content is the message (loop).
- A colour legend assembling term by term under an equation: arrival of content (once, then still).
- A slider sweeping sigma while both transforms change width: the dynamics are the physics (loop).
- A filmstrip that slides in and splits into four click tiles: layout change (once); the live tile that then plays inside its frame may loop in place.

A loop must be seamless: its last frame is its first. For a parameter sweep, go there and back. For something periodic, hold for a whole number of periods (make rotating markers complete whole turns in that time).

## How the animations are written

`post.py` writes a normal main sequence, visible in PowerPoint's animation pane:
- per click, one group: entrances are Fade (0.5 s), exits are Disappear, all "With Previous" so the old state leaves as the new one arrives;
- after a build, a second step in the same click, "After Previous", delay = length of the build: the settled picture Appears and the build Disappears;
- when the first picture of a slide is a build, the same swap starts by itself when the slide opens;
- every slide has a Fade transition; after the last click the next click turns the page.
A play-once GIF is a GIF without the looping extension block (ffmpeg `-loop -1`, gifsicle `--no-loopcount`); it rests on its last frame, which is also the settled still, so the swap is invisible.

## Size

Full-stage GIFs are 1600 px wide at 20 fps. Flat graphics use a 128-colour palette without dithering; regions with photographs use 255 colours with dithering and light lossy compression. Crop to the region that moves, and keep loops short. If the deck passes 100 MB, lower `gif_width` (1280) or `gif_fps` (15) in `META`.

## Known limits

- The edit view is a stack: one picture (or two, build + settled) and one headline per click state. It works; it is not pretty. Do not pretend otherwise.
- LibreOffice cannot play the deck. The contact sheets show states, not motion.
- Google Slides and Keynote import the pictures and text but not all click animations; the deck is made for PowerPoint.
