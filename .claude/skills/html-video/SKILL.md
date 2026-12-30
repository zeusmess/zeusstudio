---
name: html-video
description: 24 ready-made HTML motion-graphics templates from nexu-io/html-video (title cards, logo outros, animated charts, kinetic type, product promos, posters, glitch and light-leak frames) to fill with real content and render to MP4. Use when the user asks for an HTML video from a template, names one of these templates, or wants a quick title, chart, outro or promo frame.
---

# html-video templates

The templates come from https://github.com/nexu-io/html-video (Apache-2.0; see `LICENSE`, `ATTRIBUTIONS.md` and
`templates/NOTICE.md`). Only the templates are here, not the project's studio or CLI. This file was written for this
repository; everything else in the folder is unmodified.

## How to use one

1. Pick a template from the table. Its `template.html-video.yaml` gives the inputs, durations and licence.
   If the template has its own `SKILL.md`, read it: it holds the design brief (partly in Chinese).
2. Copy the template folder to a working folder outside `.claude/`. Never edit the original.
3. Replace all sample text and data with the user's own. Never leave placeholder copy, names or numbers.
   For Arabic, set `lang="ar" dir="rtl"`, use an Arabic font such as Cairo, and never split words into letters:
   that breaks the joins. Animate whole words or lines.
4. For another aspect ratio, change the canvas size and re-lay the frame; do not just scale it.
5. Render: `npx hyperframes render` where the page is a HyperFrames composition (`data-composition-id`), otherwise
   record the page with Playwright and encode with ffmpeg. `frame-data-rollup` is a Remotion composition.
6. Look at still frames from the start, middle and end before delivering.

## Templates

| Template | What it is | Aspects | Entry |
|---|---|---|---|
| `frame-bold-poster` | A 1970s European editorial poster, in motion. A red rule draws across under a mono kicker, a giant Shrikhand figure rotates and drops in, a three-line headline rises line-by-line each on its own tilt, an italic serif standfirst fades up, and an ink footer rule draws in. Loud, confident, unmistakably print. Distilled from the frontend-slides "Bold Poster" template. | 16:9, 9:16, 1:1 | `source/index.html` |
| `frame-bold-signal` | Bold colored card on a dark gradient — a big section number rolls in, a nav breadcrumb fades, a vibrant orange card slides in from the right and the title rises. Confident, high-impact, modern. Distilled from the frontend-slides "Bold Signal" preset. | 16:9, 9:16, 1:1 | `source/index.html` |
| `frame-build-minimal` | Luxury-minimal whitespace hero — a single word reveals letter by letter in ultra-thin Inter, a warm-gold hairline extends, thin indicators rise and breathe. Calm, premium, 70%+ whitespace. Distilled from the huashu-design "Build Studio" philosophy. | 16:9, 1:1 | `source/index.html` |
| `frame-creative-voltage` | Electric-blue / dark offset split with a hand-drawn script accent — panels slide in offset, a display title rises with one electric outlined word, and a handwritten script strokes itself in over a swept underline. Energetic, retro-modern, playful. Distilled from the frontend-slides "Creative Voltage" preset. | 16:9, 1:1 | `source/index.html` |
| `frame-data-chart-nyt` | New York Times-style animated data chart with counter animation and editorial typography. | 16:9, 9:16, 1:1 | `source/index.html` |
| `frame-data-rollup` | A native Remotion data-animation frame: bars grow from zero by real data via spring physics while the figures roll up from 0 to their target in sync. The first template that uses Remotion's frame clock directly (useCurrentFrame + interpolate + spring) rather than the HTML bridge — this is what makes numbers visibly come alive, which a static HTML chart can't. Meant to be dropped onto a single data frame inside an otherwise hyperframes video, as a user-chosen motion enhancement. | 16:9, 9:16, 1:1 | `source/entry.ts` |
| `frame-decision-tree` | Animated flowchart with branching paths | 16:9 | `index.html` |
| `frame-electric-studio` | Two-panel vertical split with a quote as the hero — white top and electric-blue bottom panels open from the center, a black accent bar grows on the seam, and the quote reveals line by line across the divide. Clean, professional, high contrast. Distilled from the frontend-slides "Electric Studio" preset. | 16:9, 1:1 | `source/index.html` |
| `frame-glitch-title` | Cyberpunk-style glitch title with RGB shift, scanline, and chromatic aberration effects. | 16:9, 9:16, 1:1 | `source/index.html` |
| `frame-kinetic-type` | Bold kinetic typography promo | 16:9 | `index.html` |
| `frame-light-leak-cinema` | Cinematic light leak frame — film grain, lens flare, and editorial 35mm warmth over a hero shot. | 16:9, 9:16, 1:1 | `source/index.html` |
| `frame-liquid-bg-hero` | Hero card over a flowing liquid mesh-gradient background — magazine-style cover with editorial typography. | 16:9, 9:16, 1:1 | `source/index.html` |
| `frame-logo-outro` | Segmented logo assembly + glow bloom + tagline reveal — perfect for video outros and brand closing frames. | 16:9, 9:16, 1:1 | `source/index.html` |
| `frame-nyt-graph` | Animated data chart in print editorial style | 16:9 | `index.html` |
| `frame-pentagram-stat` | Swiss-grid statistic anchor — a giant number bleeds off the edge while grid rules sweep in, a bar chart grows, and a black data bar slides up. Rational, editorial, high-contrast. Distilled from the huashu-design "Pentagram" design philosophy. | 16:9, 1:1 | `source/index.html` |
| `frame-play-mode` | Playful elastic animations | 16:9 | `index.html` |
| `frame-product-promo-30s` | Multi-scene 30-second product promo: problem-type intro, brand reveal, benefits flowchart, product surfaces, value pillars, foundation, CTA outro. Forked from Nate Herk's hyperframes-student-kit (linear-promo-30s); brand-specific copy + assets replaced with generic placeholders. | 16:9 | `index.html` |
| `frame-product-promo` | Multi-scene product showcase with SVG assets | 16:9 | `index.html` |
| `frame-swiss-grid` | Structured grid layout | 16:9 | `index.html` |
| `frame-takram-organic` | Soft-tech radial node graph as art — a frosted rounded card holds the message while curved links draw and eight nodes pop outward around an evolving core, then everything gently floats. Warm, natural, organic. Distilled from the huashu-design "Takram" philosophy. | 16:9, 1:1 | `source/index.html` |
| `frame-vignelli` | Bold typography with red accents | 9:16 | `index.html` |
| `frame-warm-grain` | Cream aesthetic with grain texture | 16:9 | `index.html` |
| `vfx-text-cursor` | Typewriter text effect with blinking terminal cursor — perfect for code-style reveals or tech demos. | 16:9, 9:16, 1:1 | `source/index.html` |
