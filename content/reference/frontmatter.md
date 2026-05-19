---
title: Frontmatter
style: MAGENTA
style.bg: BLACK
style.border: double
---
All frontmatter fields with types and examples.
title · style · style.fg/bg/fill/border · order
---
# Frontmatter Reference

All fields are optional. Missing fields fall back to defaults.

## title

Display name for the section or tile.

```
title: My Section
```

## style

Named preset. Sets fg, bg, fill, border, attrs as a group.

```
style: RED
```

Available: `RED GREEN YELLOW CYAN MAGENTA WHITE default`

## style.fg / style.bg

Override foreground or background color independently.

```
style.fg: WHITE
style.bg: RED
```

Available colors: `RED GREEN YELLOW CYAN MAGENTA WHITE BLACK BLUE`

Use `BLACK` for explicit dark background. Omit `style.bg` for terminal default.

## style.fill

Fill character for tile interior texture.

```
style.fill: ▒
```

Common: `(space)` `·` `░` `▒` `▓` `▪`

## style.border

Border preset name.

```
style.border: bold
```

Available: `single double bold none`

## style.attrs

Text attribute.

```
style.attrs: BOLD
```

## order

Comma-separated subsection ids (file stems, no `.md`).

```
order: intro, details, faq, appendix
```

Controls display order in tile grid. Alphabetical if omitted.
