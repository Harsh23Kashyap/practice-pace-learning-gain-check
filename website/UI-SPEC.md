# UI spec: practice-pace-learning-gain-check

## Audience and job
A professor or student in learning analytics who knows clustering and Kruskal-Wallis. In under a minute they should learn what the paper asked, whether its cluster result held on the released data, and what our time-only comparison found. The one task: pick a grouping and a group of participants, see its size and evidence, compare the two groupings, and export a comparison card.

## Direction
- Product: an independent check of how click behaviour in a tutoring system relates to learning gain.
- Character: exact, schoolroom, unhurried.
- World: a teacher's class register. Ruled cream paper, a column per learner, pencil ticks, and blue-black ink for the one entry that matters.
- Accent: blue-black register ink #2e176d, used for the selected group and the interval mark only. The first choice, pencil orange, was dropped because the design registry already holds several oranges within CIEDE2000 15.

## Type pairing
Hoefler Text for headings and body (system serif on macOS, falls back to Georgia), Gill Sans for labels and controls (falls back to system sans), Menlo for figures with tabular numerals. Weights 400 and 600 only. Scale 1.25 from 1rem body: 1.25, 1.563, 1.953, 2.441 rem.

## Palette with contrast
Light: paper #fbf8f1, ink #22201c (text), pencil grey #5e584e (secondary text), rule #d9d2c3 (lines), accent ink #2e176d for text and marks. Dark: slate #1b1a17, chalk #ede8dd, secondary #b9b1a2, rule #4a463e, accent #b9a8f0. Every pair is listed in palette.json and checked by `prt contrast`.

## Spacing
4px base; steps 4, 8, 12, 16, 24, 32, 48. Register rows 32px tall, 8px gap inside a group, 24px between sections.

## Layout archetype
Register page split: left column holds the question, the finding with its denominator, the control result and one action; right column holds the register sheet for the default saved example. Below the first screen, disclosures for the paper, our reproduction, our extension, methods and limits, evidence, sources and licenses. One column under 60rem.

## Signature visualisation
Register strips: each group of participants is a row of small ruled boxes, one box per participant (25, 14, 9, 8, 19 for the paper's clusters; 15 in each time group), so the denominator is drawn, not just stated. The selected row is filled in register ink.

## Measured chart
One chart: the paired bootstrap interval for the difference in eta squared on a ruled number line, with the rule at zero, the point estimate, and the second-seed interval beneath it.

## Control states
Buttons: 44px minimum, hairline border, filled with the accent at 12% when pressed (aria-pressed true). Focus: 3px outline in the ink colour. Disabled is not used. Loading: status line with aria-busy. Error: plain sentence plus Retry.

## Motion
One user-started playback that ticks the register rows group by group (finite, 5 steps), pausable, stops when the tab is hidden, and replaced by the final state under reduced motion. No load animation.

## Copy tone
Plain declarative sentences, numbers with denominators, sentence case labels, no exclamation marks. Each claim sits under a heading that names its setting: the paper's log, the released code run here, or our time-group extension.

## References used
1. A printed school class register (attendance book): ruled grid and one tick per learner informed the register strips.
2. Tufte, The Visual Display of Quantitative Information, range frames: the interval chart uses a bare axis with only the values that carry meaning.
3. unslop by Damir Sokolovsky (signs.md): one accent used once or twice per screen, sentence case labels, weights 400 and 600.
4. Cleveland and McGill on position along a common scale: the interval and the two seeds share one axis instead of separate cards.
