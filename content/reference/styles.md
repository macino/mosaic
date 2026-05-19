---
title: Styles & Borders
style: YELLOW
style.bg: BLACK
style.fill: ▒
---
Built-in STYLES presets and BORDERS.
Override any field via style.* frontmatter.
---
# Styles & Borders

## Built-in STYLES presets

| preset | fg | bg | fill | border | attrs |
|--------|----|----|------|--------|-------|
| `RED` | red | default | space | bold | BOLD |
| `GREEN` | green | default | space | single | BOLD |
| `YELLOW` | yellow | default | space | single | BOLD |
| `CYAN` | cyan | default | space | single | BOLD |
| `MAGENTA` | magenta | default | space | double | BOLD |
| `WHITE` | white | default | space | single | BOLD |
| `default` | white | default | space | single | — |

## BORDERS presets

```
single    ┌──┬──┐      bold     ┏━━┳━━┓      double    ╔══╦══╗
          │  │  │               ┃  ┃  ┃                ║  ║  ║
          ├──┼──┤               ┣━━╋━━┫                ╠══╬══╣
          └──┴──┘               ┗━━┻━━┛                ╚══╩══╝
```

`none` = no border drawn.

## Cascade order

1. `STYLES['default']` — baseline
2. `style: NAME` — named preset overrides default
3. `style.field: value` — individual field overrides preset

## Example: white text on red background

```
---
title: Alert
style: RED
style.fg: WHITE
style.bg: RED
style.fill: ▒
---
```

## Example: clean dark tile

```
---
title: Info
style: CYAN
style.bg: BLACK
style.border: single
---
```
