---
title: Quick Start
style: CYAN
style.bg: BLACK
style.border: bold
---
Clone → run → point at your content.
Three commands to get started.
---
# Quick Start

## Run the demo

```
git clone git@github.com:macino/mosaic.git
cd mosaic
python3 mosaic.py
```

## Use your own content

```
python3 mosaic.py /path/to/your/content
```

## Minimal content structure

```
my-content/
├── index.md          ← optional: sets app title
└── my-section/
    ├── index.md      ← required per section
    └── my-tile.md
```

### index.md (section)

```
---
title: My Section
style: CYAN
order: my-tile
---
Summary shown in main grid.
```

### my-tile.md

```
---
title: My Tile
style: CYAN
style.bg: BLACK
---
Preview shown in tile.
---
# Full Content

Detail view text here.
```

> **Tip:** Run `python3 mosaic.py --help` ... actually just read the README.
