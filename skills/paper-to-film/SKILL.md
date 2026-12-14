---
name: paper-to-film
description: Turn a scientific paper, its figures and a few lines of the author's own story into a short narrated explainer film in the style of 3Blue1Brown, built with manim, where every curve is computed from its formula and every scene is timed by the narration. Use when asked for a scientific or mathematical explainer video, an animated talk, a "3Blue1Brown-style" film of a paper or method, or animated material for slides (make the film first, then cut slides from it with the film-to-slides skill).
license: MIT
compatibility: Needs Python 3.10+, manim (Community Edition), a LaTeX installation with dvisvgm, and ffmpeg. Narration uses kokoro-onnx (optional; any text-to-speech that writes one wav per beat works).
metadata:
  version: "1.0"
---

# Paper to film

**Film first, slides second.** Asked directly for animated slides, an agent tends to produce boxes that fly in: the layout moves, the mathematics does not. Asked for a film, it writes code in which every motion is an equation. So make the film first, review it, and only then cut the slides out of it (skill `film-to-slides`).

The engine is [manim](https://www.manim.community), the animation library Grant Sanderson created for 3Blue1Brown. Credit it in the film and in the deck.

## What you need from the author

1. **The paper** (PDF or text). Read all of it before writing anything.
2. **Their figures**, and any existing video or slides. Real material beats anything you could draw.
3. **The story in their own words.** Ten lines are enough. Spoken, unpolished instructions are fine and expected: your job is to polish, revise and organize them.

If one of the three is missing, ask for it once, then start with what you have.

## The rules

Style
- Concise, neat, elegant. Never an ugly patchwork. Dark background (`#0b0e14`).
- **Set up a style, and keep it consistent in meaning.** One colour per idea (for example blue = image, gold = k-space, coral = coils), fixed before the first scene and identical in every scene, equation and later every slide. A colour that changes meaning is a bug.
- **Keep only the essential equations, and animate them** so they can be followed: build them term by term, colour each term with its idea, transform one into the next. Everything else goes in the narration or is cut.
- **Compute, do not draw.** Every curve, field and motion comes from its formula (`axes.plot(lambda x: ...)`, `always_redraw`, `ValueTracker`). The animation then obeys the physics by construction, which is the reason to make a film at all.
- **Prefer real samples to abstract symbols.** Show the real paper page, the real figure, a real clip, the author's real message. Generic icons and geometric placeholders read as filler; avoid them.

Narration
- Oral yet rigorous: sentences one can say in one breath, and nothing a specialist would wince at.
- **Polish the author's wording; flag inaccuracies instead of copying them.** When a claim in their notes is wrong, too strong, or a personal hypothesis, say so in your reply and write the hedged version ("I suspect ...", "in our experiments ...").
- One caption per beat, at most two lines on screen. Use `say` for pronunciation (acronyms, names, symbols).

Motion
- The narration sets the clock. Animation never runs longer than its sentence (the renderer prints `!! OVERRUN` when it does: shorten the animation or split the beat).
- A scene ends clean: remove what you transformed from, fade out everything before the next chapter.

Honesty
- Tell the author what you could not check: you cannot hear the voice (read the phonemes), and you see frames, not the film.

## Workflow

Work in a project folder; set `FILM_DIR` to it. `scripts/` in this skill is used in place, not copied.

1. **Storyline.** From the paper and the author's lines, write the chapters (one scene each) and, per scene, the beats (one sentence each) in `script.py`. Show the author this outline only if the request is ambiguous; otherwise go on.
2. **Palette.** Decide the colour of each idea. Write it at the top of `scenes.py` as a comment and use the names from `filmkit` (`BLUE_`, `GOLD_`, `CORAL`, `GREEN_`; text `TEXTC`, secondary `GREY`).
3. **Voice.** `python scripts/tts.py --phonemes` writes `clips/<scene>_<beat>.wav` and `durations.json`. Read the phonemes for names and acronyms; fix with `say`. To redo one line: `python scripts/tts.py S3_2`.
4. **Scenes.** In `scenes.py`, one class per scene, subclassing `Talk` from `scripts/filmkit.py`:
   ```python
   from filmkit import *
   class S1(Talk):
       sid = 'S1'; tag = ('i', 'the duality')
       def construct(self):
           self.open()
           with self.beat(0):            # lasts exactly as long as narration line 0
               self.play(Write(eq), run_time=0.9)
               self.at(2.6)              # wait until 2.6 s into the beat, to land on a word
               self.play(Create(curve))
           self.close()
   ```
   `self.mark('name')` names a moment for the slide export; `self.settle(...)` and `self.fo(...)` are explained in `film-to-slides`.
   If slides will be cut from the film, think about each beat's motion while writing it: a beat whose point is a dynamic (a parameter sweep, a propagating wave) should end on the frame it started from, or get a `self.settle(...)` hold, so the slide can loop it in place; a beat that only assembles the layout needs nothing more, because on the slide it plays once and stays.
5. **Look before you render.** `scripts/render.sh l scenes.py S1` (480p, seconds), then `python scripts/sheet.py out_l_S1.mp4 sheet.png 3 8 12` and look at the frames with the most on screen. Fix overlaps, text off screen, colours. Only then `scripts/render.sh h scenes.py S1 S2 ...` (1080p, 30 fps), one file per scene.
6. **Assemble.** `python scripts/assemble.py "Film title" S1 S2 ...` joins the scenes without re-encoding, lays each narration clip at its beat, and writes `out/<title>.mp4`, `.srt` and a timestamped narration sheet.
7. **Review by timestamp.** Send the film with the narration sheet. The author answers "at 1:49, ...". Change that scene only, re-render that file, re-assemble. Expect several rounds; keep every standing instruction from earlier rounds.

`assets/example/` is a complete 20-second project (script + two scenes) to copy from. More detail on style, narration and review: `references/style-and-narration.md`.

## Scripts

| Script | What it does |
|---|---|
| `scripts/filmkit.py` | Palette, text helpers (`T`, `M`, `TT`, `TB`), `chip`, `bubble`, real-material helpers (`img`, `framed`, `clip_player`), and `Talk`, the scene base whose beats are timed by the narration |
| `scripts/tts.py` | One wav per beat and `durations.json` (Kokoro; `--voice`, `--speed`, `--phonemes`) |
| `scripts/render.sh` | `l` quick look, `h` film, `d` slide variant (no captions or headings), one mp4 per scene |
| `scripts/assemble.py` | Concatenate, mix narration at the beat marks, write mp4, srt, narration sheet |
| `scripts/sheet.py` | Contact sheet of a video at given times |

## Pitfalls that cost time

- Never run two renders into the same media directory at once: the LaTeX cache collides and a scene fails with a missing `.svg`. `h` and `d` use different directories and can run in parallel.
- `set_opacity` on a group of stroked curves also fills them; use `set_stroke(opacity=...)`.
- After `ReplacementTransform`/`TransformFromCopy`, remove the source mobjects, or they stay under the next layout.
- Do not `import PIL.Image as PI`: it shadows manim's `PI`.
- A text-to-speech voice mispronounces acronyms and symbols; write them out in `say` and check the phonemes.
- If a caption wraps to three lines, shorten the caption, not the font.
