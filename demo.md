# Mosaic Flat Demo

## Getting Started
<!-- style: GREEN; style.bg: BLACK -->
Quick intro to mosaic.
---
# Getting Started

Install with the one-liner and point at any `.md` file.

```bash
mosaic demo.md
```

Navigate with arrow keys, Enter to drill in, Esc to go back.

## Reference
<!-- style: MAGENTA; style.bg: BLACK; style.border: double -->
Frontmatter and style options.
---
# Reference

### style presets
RED GREEN YELLOW CYAN MAGENTA WHITE default

### style overrides
`style.fg` `style.bg` `style.fill` `style.border` `style.attrs`

### border values
single double bold none

## Nested Example
<!-- style: CYAN; style.bg: BLACK; style.border: bold -->
Shows H3 sub-tiles.

### Alpha
<!-- style: CYAN; style.bg: BLACK -->
First sub-section.
---
# Alpha

Content under the first H3.

- item one
- item two

### Beta
<!-- style: YELLOW; style.bg: BLACK -->
Second sub-section.
---
# Beta

Content under the second H3.

**Bold**, *italic*, `code`.

### Gamma
<!-- style: GREEN; style.bg: BLACK -->
Third sub-section.
---
# Gamma

> A blockquote example.

1. numbered
2. list
