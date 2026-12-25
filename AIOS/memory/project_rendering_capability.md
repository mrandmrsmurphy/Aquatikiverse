---
name: project-rendering-capability
description: Star images can be rendered in this environment with a standard-library Python script (no numpy, PIL or matplotlib installed); tested 2026-12-25.
metadata:
  type: project
---

On 2026-12-25 the user asked whether a star could be rendered as an image. Python 3 here (`/usr/bin/python3`) has no numpy, PIL or matplotlib, so the working approach is a standard-library script that computes pixels and writes the PNG directly with `zlib` and `struct`. `AIOS/scripts/2026-12-25_render_star_disk.py` does this for Thrírlitir A and runs in about 3–5 seconds at 800×800.

**How to apply:** for a new star or system render, copy that script into a new date-prefixed file in `AIOS/scripts/`, take the parameters from the system's stellar page, and put the output in `images/`. Install packages only if the user asks. Colour is approximate (no white balance), so state that when presenting a render. Renders are tests until the user chooses to embed one on a page.
