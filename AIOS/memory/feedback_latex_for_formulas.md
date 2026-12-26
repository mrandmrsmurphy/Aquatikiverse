---
name: feedback-latex-for-formulas
description: Write formulas as LaTeX, not plain-text math; Obsidian and GitHub both render it without a plugin.
metadata:
  type: feedback
---

On 2026-12-26 the user said the math on the Encyclopedia articles looked poor and asked for LaTeX. The three articles were converted.

**Why:** plain-text formulas such as `r_H = a (m / 3M)^(1/3)` are hard to read.
**How to apply:** key laws go on their own line as `$$...$$`; variables and short formulas go inline as `$...$`. Keep reaction equations, chemical formulas and plain values with units (1.3 M☉, −17 kJ) as Unicode text. Avoid backslash-punctuation commands such as `\,`, `\!` or `\%`, which GitHub's Markdown can strip. No space just inside a single `$`. System and world pages were converted the same day (about 50 pages now hold LaTeX). Powers of ten in values are Unicode superscripts (10²¹, never `10^21`), and Jupiter units are M♃ and R♃ (never `M_J`). Use `\lvert \rvert` instead of `|`, which breaks tables.
