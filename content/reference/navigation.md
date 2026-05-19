---
title: Navigation
style: CYAN
style.bg: BLACK
style.border: bold
---
Keyboard and mouse controls for all three views.
Main grid → section grid → detail view.
---
# Navigation

Three views: **main grid** → **section grid** → **detail**.

## Keyboard

### All views
| key | action |
|-----|--------|
| `?` | Help overlay (any key to close) |
| `q` | Quit |

### Main grid
| key | action |
|-----|--------|
| `←` `→` | Select section |
| `Enter` | Expand selected section |

### Section grid (tile view)
| key | action |
|-----|--------|
| `←` `→` `↑` `↓` | Navigate tiles |
| `Enter` | Open tile detail |
| `Esc` | Back to main grid |

### Detail view
| key | action |
|-----|--------|
| `↑` `↓` | Scroll content (3 lines) |
| `←` `→` | Previous / next tile |
| `Esc` | Back to section grid |

## Mouse

| action | effect |
|--------|--------|
| Click section tile | Open that section |
| Click subsection tile | Open tile detail |
| Scroll wheel up/down | Scroll in detail view |

## Scroll indicator

When content overflows, detail view shows position in nav bar:

```
[↑↓] scroll  [←→] subsection  [Esc] back  [?] help  [q] quit  (1–20/47)
```
