---
title: What is Mosaic
style: GREEN
style.bg: BLACK
style.border: single
---
Terminal tile presenter.
Content drives everything — no code changes needed.
---
# What is Mosaic

Mosaic is a **terminal tile presenter** for structured markdown content.

## How it works

- Content lives in `.md` files in a directory tree
- Each subdirectory with an `index.md` becomes a **section**
- Each `.md` file in a section becomes a **tile**
- Styles, colors, and borders are declared in **YAML frontmatter**

## Browser model

The renderer has **zero domain knowledge**. It reads your content directory at startup and builds the UI entirely from what it finds. Change a frontmatter field, restart — the UI changes. No Python edits needed.

## What you can control from markdown

- Section and tile titles
- Foreground + background colors
- Border style (single, bold, double, none)
- Fill character (texture)
- Tile display order
- Preview text (shown in tile grid)
- Full content (shown in detail view)
