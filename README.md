# Film first, slides second

Two [Agent Skills](https://agentskills.io) for making scientific talks that move.

Ask an agent directly for animated slides and you tend to get boxes that fly in. Ask it for a film first, where every motion is code computed from a formula, then cut the slides out of the film, and the mathematics itself moves.

## The 3-minute film

<!-- Drag film-first-intro.mp4 into this line on github.com (Edit README); GitHub replaces it with an inline player. -->

The film introduces the method and was itself made with these two skills, as was the deck cut from it.

## The skills

| Skill | What it does |
|---|---|
| [`paper-to-film`](skills/paper-to-film) | Paper + figures + ten lines of your own story → a narrated explainer film in the style of 3Blue1Brown, built with [manim](https://www.manim.community) |
| [`film-to-slides`](skills/film-to-slides) | The film → an editable PowerPoint deck: one slide per chapter, one click per beat, motion as GIFs, native text, click animations |

## Install

Each skill is a folder with a `SKILL.md`. Copy `skills/paper-to-film` and `skills/film-to-slides` into the skills directory of your agent (for example `~/.claude/skills/`, or `.claude/skills/` inside a project; see your agent's documentation), or upload the packaged `.skill` files from the Releases page where your app lets you add skills.

Tools the scripts call:

```
pip install manim kokoro-onnx soundfile pillow      # + a LaTeX installation with dvisvgm
npm install pptxgenjs
# ffmpeg, gifsicle; LibreOffice and poppler-utils for the visual check
```

The narration voice uses the Kokoro model files (`kokoro-v1.0.onnx`, `voices-v1.0.bin`), downloaded separately; any other text-to-speech works too.

## Use

Give the agent your paper, your figures and a few lines of story, and say: *"Make a short explainer film of this paper, 3Blue1Brown style."* Review the film by timestamp. Then: *"Now cut it into slides."*

A 20-second example project lives in `skills/paper-to-film/assets/example` and `skills/film-to-slides/assets/example`.

## The rules, in short

- Set up a style and keep it consistent in meaning: one colour per idea, everywhere.
- Only the essential equations, animated, and computed from their formulas.
- Real material before abstract symbols.
- Just talk: the agent polishes, revises and organizes, and flags what is inaccurate instead of copying it.
- One click per beat; motion as GIF; native, editable text.
- A clip that changes the layout plays once and stays. Only motion in place loops.
- Every click changes something; the last click turns the page.

## Credits

The two programming memes in the film were found online; their original authors are unknown. The film is not covered by the MIT licence of the code.

manim was created by Grant Sanderson for 3Blue1Brown; these skills use Manim Community Edition. Narration: Kokoro-82M. Video: FFmpeg. Slides: PptxGenJS.

## Licence

MIT. See [LICENSE](LICENSE).
