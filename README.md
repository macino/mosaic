# mosaic

Terminal tile presenter for structured markdown content.

Navigate a hierarchy of sections → tiles → detail views. Everything — structure, titles, colors, borders, fills — is declared in markdown files. The renderer has zero domain knowledge.

```
mosaic [content_dir | file.md]
```

---

## Screenshots

**Main view** — sections as tiles

![Main view](docs/01-main.png)

**Section view** — tiles inside a section

![Section view](docs/02-section.png)

**Detail view** — full markdown content

![Detail view](docs/03-detail.png)

---

## Install

```bash
curl -fsSL https://raw.githubusercontent.com/macino/mosaic/main/install.sh | sh
```

Installs to `~/.local/bin/mosaic`. Requires Python 3.6+, Unix/Linux/macOS.

## Quick start

```bash
mosaic                   # runs built-in demo (content/ directory)
mosaic ~/my/docs         # directory-based content
mosaic notes.md          # single flat markdown file
```

---

## Content structure

```
content/
├── index.md              ← optional: sets app title
├── section-a/
│   ├── index.md          ← required: section title, style, order, summary
│   ├── tile-one.md       ← subsection tile
│   └── tile-two.md
└── section-b/
    ├── index.md
    └── ...
```

Sections are discovered alphabetically from subdirectories. Each directory with an `index.md` becomes a section. Files without `index.md` are skipped with a warning.

### Root index.md

Optional. Sets the app title shown in the top bar.

```markdown
---
title: My App
---
```

### Section index.md

```markdown
---
title: Section Name
style: GREEN
order: tile-one, tile-two, tile-three
---
Summary text shown in the main grid view.
Can be multiple lines.
```

| field | required | description |
|-------|----------|-------------|
| `title` | no | Display name. Defaults to directory name. |
| `style` | no | Named style preset. Defaults to `default`. |
| `order` | no | Comma-separated list of subsection ids (stems). Defaults to alphabetical. |
| body | no | Summary text shown in main grid. |

### Subsection .md files

```markdown
---
title: Tile Name
style: CYAN
style.bg: BLACK
style.border: bold
---
Preview text shown in tile.
Multiple lines OK.
---
# Full content heading

Detail view content here. Supports full markdown rendering.

- Bullet list
- Another item

**Bold** and *italic* and `code` are rendered.
```

The body has two sections separated by `---`:
- Before second `---`: preview text (shown in tile grid)
- After second `---`: full content (shown in detail view)

If there's no `---` separator, all text is shown in detail but tile preview is empty.

---

## Flat-file mode

Pass a single `.md` file instead of a directory. Headings become the navigation hierarchy.

```
mosaic notes.md
```

| heading level | role |
|--------------|------|
| `# H1` | App title (not a tile) |
| `## H2` | Top-level tiles |
| `### H3` | Sub-tiles under the H2 above |
| `#### H4+` | Further nesting, as deep as needed |

Leaf nodes (headings with no sub-headings) open as detail views. Non-leaf nodes drill into the next level.

### Per-heading style

Add an HTML comment on the **first line after the heading**:

```markdown
## Alerts
<!-- style: RED; style.bg: BLACK; style.border: bold -->
Preview text shown in tile.
---
Full detail content here.
```

The comment accepts the same fields as frontmatter: `style`, `style.fg`, `style.bg`, `style.fill`, `style.border`, `style.attrs`.

### Preview vs detail

Same separator as directory mode: `---` on its own line. Text before = tile preview; text after = detail view.

### Example

```markdown
# My Notes

## Projects
<!-- style: CYAN; style.bg: BLACK -->
Active work.

### Website Redesign
<!-- style: CYAN; style.bg: BLACK; style.border: bold -->
Due next month.
---
# Website Redesign

- wireframes done
- awaiting content from marketing

### API Migration
<!-- style: YELLOW; style.bg: BLACK -->
In progress.
---
# API Migration

Migrating from v2 to v3 endpoints.

## Reference
<!-- style: MAGENTA; style.bg: BLACK; style.border: double -->
Docs and links.
---
# Reference

...
```

---

## Frontmatter reference

### `title`
Display name for the section or tile.

### `style`
Named preset from the built-in `STYLES` dict. Available presets:

| name | fg | border | fill |
|------|----|--------|------|
| `RED` | red | bold | space |
| `GREEN` | green | single | space |
| `YELLOW` | yellow | single | space |
| `CYAN` | cyan | single | space |
| `MAGENTA` | magenta | double | space |
| `WHITE` | white | single | space |
| `default` | white | single | space |

### `style.fg`
Override foreground color. Values: `RED GREEN YELLOW CYAN MAGENTA WHITE BLACK BLUE`

### `style.bg`
Override background color. Same values as `style.fg`. Use `BLACK` for explicit dark background, or omit for terminal default (`-1`).

### `style.fill`
Override fill character used to paint tile interior. Any single character. Common choices:

```
(space)   clean / no texture
·         subtle dots
░         light shade
▒         medium shade
▓         dark shade
▪         small squares
```

### `style.border`
Override border style. Values: `single double bold none`

### `style.attrs`
Override text attributes. Values: `BOLD` or empty (normal).

### `order`
Comma-separated list of subsection file stems defining display order.

```
order: intro, quickstart, advanced, faq
```

---

## Style system

The style system follows a browser-model cascade:

1. `STYLES['default']` — baseline (white, single border, space fill)
2. Named preset from `style: NAME` — overrides default
3. Inline `style.field: value` — overrides individual fields

Example combining preset + overrides:

```markdown
---
title: Alert
style: RED
style.fg: WHITE
style.bg: RED
style.fill: ▒
---
```

Result: white text on red background, medium-shade fill, bold border (from RED preset).

---

## Border system

Four built-in presets:

```
single    ┌──┐   double    ╔══╗   bold    ┏━━┓   none   (no border)
          │  │             ║  ║           ┃  ┃
          └──┘             ╚══╝           ┗━━┛
```

Custom inline border dict (in Python, not frontmatter):

```python
{'top': '~', 'bottom': '~', 'left': '|', 'right': '|',
 'tl': '+',  'tr': '+',     'bl': '+',   'br': '+'}
```

---

## Include directive

Avoid duplicating content that belongs in multiple sections:

```markdown
---
title: Shared Topic
style: MAGENTA
---
<!-- include: ../shared-topic.md -->
```

The renderer replaces the entire body with the referenced file's content (frontmatter stripped). Only one include per file. Path is relative to the containing file.

---

## Navigation

### Keyboard

| key | action |
|-----|--------|
| `←` `→` | Select section (main) / navigate tiles (section) / prev-next subsection (detail) |
| `↑` `↓` | Navigate tile rows (section) / scroll (detail) |
| `Enter` | Expand section / open tile |
| `Esc` | Back |
| `?` | Help overlay |
| `q` | Quit |

### Mouse

| action | effect |
|--------|--------|
| Click tile | Select + open |
| Scroll wheel | Scroll in detail view |

---

## Markdown rendering (detail view)

| syntax | renders as |
|--------|-----------|
| `# H1` | Full-width reversed block |
| `## H2` | Bold, section color |
| `### H3` | Bold, indented |
| `---` / `***` / `___` | Horizontal rule `─────` |
| `- item` `* item` | `• item` bullet |
| `1. item` | Numbered list |
| `> text` | `│ text` blockquote |
| ` ```...``` ` | Indented code block |
| `` `code` `` | Inline reversed |
| `**bold**` | Bold |
| `*italic*` | Underline |

---

## Creating your own content

**Flat file** (simplest):

```bash
mosaic my-notes.md
```

Structure with `#` headings — see [Flat-file mode](#flat-file-mode) above.

**Directory** (more control):

1. Create a directory: `mkdir ~/my-mosaic`
2. Create sections: `mkdir ~/my-mosaic/section-one`
3. Add `index.md` to each section
4. Add subsection `.md` files
5. Run: `mosaic ~/my-mosaic`

Minimal example:

```
my-mosaic/
├── index.md        ← title: My Project
└── overview/
    ├── index.md    ← title: Overview, style: CYAN
    └── intro.md    ← title: Introduction
```

`overview/intro.md`:

```markdown
---
title: Introduction
style: CYAN
style.bg: BLACK
---
Short preview text.
---
# Introduction

Full content here.
```
