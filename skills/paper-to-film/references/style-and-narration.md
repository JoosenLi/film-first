# Style, narration and review: the long version

## The look

- Background `#0b0e14`, text `#ece9e2`, secondary text `#7e8590`, thin lines `#2a303b`. Accents: blue `#58c4dd`, gold `#ffd166`, coral `#ff7a90`, green `#9ade8b` (green only for "correct/done").
- One serif typeface from LaTeX for everything on screen; monospace only for code and quoted messages.
- Generous margins. One idea on screen at a time; when the next one arrives, the previous one leaves or shrinks to a corner.
- Chapter tag top-left in small caps, caption at the bottom (y = -3.22, two lines at most). The stage between them (y from -2.6 to 3.4) is what the slides will show: keep everything that matters inside it.

## Colour is meaning

Decide the mapping once: idea -> colour. Then:
- the term of an equation that stands for an idea has that idea's colour, in every equation;
- the curve, the axis label, the box and the word for the same idea share the colour;
- two ideas never share a colour, and an idea never changes colour between scenes or between film and slides.
State the mapping in the film early (a legend with real examples) and keep to it.

## Equations

- Keep the ones the argument cannot do without (typically 3 to 6 in a 10-minute film).
- Build each one in steps that match the sentence being spoken; highlight the term being discussed (a box, a brace, a colour pulse) and say what it does.
- When a parameter matters, move it: a `ValueTracker` and curves that are recomputed every frame. Show the code-level formula under the curve when the point is "this is computed".

## Real material first

Ask "what is the real thing here?" before drawing anything:
- "the paper" -> its first page; "your figures" -> crops of the figures; "the previous film" -> a clip playing in a frame (`clip_player`); "what you told the agent" -> the real message in a bubble (`bubble`); "the result" -> the real image.
- Funny, real examples (a photo, a meme the author supplies) are better than a drawn metaphor. Use them as given; do not redraw them as abstract shapes.
- Third-party images belong to their authors: credit them where known, and leave them out of anything published under an open licence.

## Narration

- Write for the ear: subject first, one claim per sentence, numbers rounded.
- Rigorous means: every sentence is true as stated. Hedge hypotheses, name assumptions, and do not let a metaphor replace the mechanism.
- When the author's notes contain an error, do not copy it and do not silently fix it: write the correct sentence and tell the author what you changed and why.
- Name tools and people accurately and give credit (manim; the authors of the paper; data sources).
- Typical pace: about 150 words per minute; film length is about 1.2 times the speech length.

## Review rounds

- Deliver the film with a narration sheet that lists every beat with its timestamp, so comments can be precise.
- A comment like "at 2:40, put the raw figures back" changes one scene: edit it, look at its frames, re-render that file, re-assemble. Do not touch the others.
- Keep a running list of the author's standing rules (wording, credits, what not to mention) and re-check all of them before every delivery; a later round must not undo an earlier one.
- Say plainly what you did not verify.
