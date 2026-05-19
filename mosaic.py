#!/usr/bin/env python3
"""mosaic — terminal tile presenter for structured markdown content."""
import curses
import re
import sys
from pathlib import Path

CONTENT_DIR = Path(__file__).parent / "content"
APP_TITLE   = 'MOSAIC'

BORDERS = {
    'single': {'top': '─', 'bottom': '─', 'left': '│', 'right': '│',
               'tl': '┌', 'tr': '┐', 'bl': '└', 'br': '┘'},
    'double': {'top': '═', 'bottom': '═', 'left': '║', 'right': '║',
               'tl': '╔', 'tr': '╗', 'bl': '╚', 'br': '╝'},
    'bold':   {'top': '━', 'bottom': '━', 'left': '┃', 'right': '┃',
               'tl': '┏', 'tr': '┓', 'bl': '┗', 'br': '┛'},
    'none':   None,
}

STYLES = {
    'RED':     {'fg': curses.COLOR_RED,     'bg': -1, 'fill': ' ', 'border': 'bold',   'attrs': curses.A_BOLD},
    'GREEN':   {'fg': curses.COLOR_GREEN,   'bg': -1, 'fill': ' ', 'border': 'single', 'attrs': curses.A_BOLD},
    'YELLOW':  {'fg': curses.COLOR_YELLOW,  'bg': -1, 'fill': ' ', 'border': 'single', 'attrs': curses.A_BOLD},
    'CYAN':    {'fg': curses.COLOR_CYAN,    'bg': -1, 'fill': ' ', 'border': 'single', 'attrs': curses.A_BOLD},
    'MAGENTA': {'fg': curses.COLOR_MAGENTA, 'bg': -1, 'fill': ' ', 'border': 'double', 'attrs': curses.A_BOLD},
    'WHITE':   {'fg': curses.COLOR_WHITE,   'bg': -1, 'fill': ' ', 'border': 'single', 'attrs': curses.A_BOLD},
    'default': {'fg': curses.COLOR_WHITE,   'bg': -1, 'fill': ' ', 'border': 'single', 'attrs': 0},
}

FG_MAP = {
    'RED':     curses.COLOR_RED,     'GREEN':   curses.COLOR_GREEN,
    'YELLOW':  curses.COLOR_YELLOW,  'CYAN':    curses.COLOR_CYAN,
    'MAGENTA': curses.COLOR_MAGENTA, 'WHITE':   curses.COLOR_WHITE,
    'BLACK':   curses.COLOR_BLACK,   'BLUE':    curses.COLOR_BLUE,
}

_COLOR_PAIRS = {}
TREE = {}


HELP_TEXT = {
    'main': [
        '  KEYBOARD',
        '  ←→      select section',
        '  Enter   expand section',
        '  ?       this help',
        '  q       quit',
        '',
        '  MOUSE',
        '  click   open section',
    ],
    'section': [
        '  KEYBOARD',
        '  ↑↓←→   navigate tiles',
        '  Enter   open tile',
        '  Esc     back',
        '  ?       this help',
        '  q       quit',
        '',
        '  MOUSE',
        '  click   open tile',
    ],
    'content': [
        '  KEYBOARD',
        '  ↑↓      scroll',
        '  ←→      prev/next subsection',
        '  Esc     back',
        '  ?       this help',
        '  q       quit',
        '',
        '  MOUSE',
        '  wheel   scroll',
    ],
}


# --- frontmatter + style ---

def parse_frontmatter(text):
    """Return (fm_dict, remaining_text). Splits on first ---...--- block."""
    if not text.startswith('---'):
        return {}, text
    parts = text.split('---', 2)
    if len(parts) < 3:
        return {}, text
    fm = {}
    for line in parts[1].strip().split('\n'):
        if ':' in line:
            k, _, v = line.partition(':')
            k, v = k.strip(), v.strip()
            if k:
                fm[k] = v
    remaining = parts[2]
    if remaining.startswith('\n'):
        remaining = remaining[1:]
    return fm, remaining

def resolve_style(label):
    return STYLES.get(label, STYLES['default'])

def resolve_style_from_fm(fm):
    """Merge frontmatter style fields over named preset base."""
    base = dict(resolve_style(fm.get('style', 'default')))
    for key, val in fm.items():
        if key.startswith('style.'):
            field = key[6:]
            if field in ('fg', 'bg'):
                val = FG_MAP.get(val.upper(), base.get(field, -1))
            elif field == 'attrs':
                val = curses.A_BOLD if val.upper() == 'BOLD' else 0
            base[field] = val
    return base

def resolve_border(style):
    b = style.get('border', 'single')
    if isinstance(b, dict):
        return b
    return BORDERS.get(b)

def get_pair(fg, bg=-1):
    return curses.color_pair(_COLOR_PAIRS.get((fg, bg), 1))

def style_attr(style):
    return get_pair(style['fg'], style['bg']) | style.get('attrs', 0)

def normal_attr():
    return get_pair(curses.COLOR_WHITE, -1)


# --- filesystem discovery ---

def discover_tree(content_dir):
    """Scan content_dir subdirs, build runtime tree from index.md frontmatter."""
    tree = {}
    for section_dir in sorted(content_dir.iterdir()):
        if not section_dir.is_dir():
            continue
        index_path = section_dir / 'index.md'
        if not index_path.exists():
            print(f"Warning: {section_dir.name}: no index.md, skipped", file=sys.stderr)
            continue
        fm, body = parse_frontmatter(index_path.read_text())
        title = fm.get('title', section_dir.name)
        style = resolve_style_from_fm(fm)
        summary = [l.rstrip() for l in body.strip().split('\n')]
        order_str = fm.get('order', '')
        if order_str:
            order = [s.strip() for s in order_str.split(',') if s.strip()]
        else:
            order = sorted(p.stem for p in section_dir.glob('*.md') if p.stem != 'index')
        subsections = []
        for sub_id in order:
            sub_path = section_dir / f"{sub_id}.md"
            if not sub_path.exists():
                continue
            sub_fm, _ = parse_frontmatter(sub_path.read_text())
            subsections.append({
                'id':    sub_id,
                'title': sub_fm.get('title', sub_id),
                'style': resolve_style_from_fm(sub_fm),
            })
        tree[section_dir.name] = {
            'title':       title,
            'style':       style,
            'summary':     summary,
            'subsections': subsections,
        }
    return tree


# --- content helpers ---

def load_content(section, subsection):
    path = CONTENT_DIR / section / f"{subsection}.md"
    if not path.exists():
        return f"Content not found: {path}"
    text = path.read_text()
    _, text = parse_frontmatter(text)
    stripped = text.strip()
    if stripped.startswith('<!-- include:') and stripped.endswith('-->'):
        rel = stripped[13:-3].strip()
        target = path.parent / rel
        if target.exists():
            incl = target.read_text()
            _, incl = parse_frontmatter(incl)
            return incl
    return text

def extract_preview(text):
    parts = text.split('---')
    if len(parts) >= 3:
        return parts[1].strip()
    return ""

def md_to_lines(text):
    return text.strip().split('\n')


# --- drawing primitives ---

def init_colors(tree=None):
    curses.start_color()
    curses.use_default_colors()
    pair_idx = 1
    all_styles = list(STYLES.values())
    if tree:
        for sec in tree.values():
            all_styles.append(sec['style'])
            for sub in sec['subsections']:
                all_styles.append(sub['style'])
    for style in all_styles:
        key = (style['fg'], style['bg'])
        if key not in _COLOR_PAIRS:
            curses.init_pair(pair_idx, style['fg'], style['bg'])
            _COLOR_PAIRS[key] = pair_idx
            pair_idx += 1

def safe_addstr(win, y, x, s, attr=0):
    try:
        max_y, max_x = win.getmaxyx()
        if y < 0 or y >= max_y or x < 0 or x >= max_x:
            return
        avail = max_x - x - 1
        if avail <= 0:
            return
        win.addstr(y, x, s[:avail], attr)
    except curses.error:
        pass

def _put(win, y, x, ch, attr=0):
    try:
        max_y, max_x = win.getmaxyx()
        if y < 0 or y >= max_y or x < 0 or x >= max_x:
            return
        if isinstance(ch, int):
            win.addch(y, x, ch, attr)
        else:
            win.addstr(y, x, ch[0], attr)
    except curses.error:
        pass

def draw_box(win, y, x, h, w, bchars, attr):
    if bchars is None:
        return
    for i in range(h):
        lch = bchars['tl'] if i == 0 else (bchars['bl'] if i == h - 1 else bchars['left'])
        rch = bchars['tr'] if i == 0 else (bchars['br'] if i == h - 1 else bchars['right'])
        _put(win, y + i, x, lch, attr)
        _put(win, y + i, x + w - 1, rch, attr)
    for dx in range(1, w - 1):
        _put(win, y, x + dx, bchars['top'], attr)
        _put(win, y + h - 1, x + dx, bchars['bottom'], attr)

def fill_tile(win, y, x, h, w, fill_char, attr):
    row = (fill_char * max(0, w - 2))[:w - 2]
    for dy in range(1, h - 1):
        safe_addstr(win, y + dy, x + 1, row, attr)


# --- draw views ---

def draw_help(win, mode):
    max_y, max_x = win.getmaxyx()
    lines = HELP_TEXT.get(mode, [])
    w = max(len(l) for l in lines) + 4 if lines else 20
    h = len(lines) + 4
    y0 = max(0, (max_y - h) // 2)
    x0 = max(0, (max_x - w) // 2)
    normal = normal_attr()
    bold = normal | curses.A_BOLD

    fill_tile(win, y0, x0, h, w, ' ', bold)
    draw_box(win, y0, x0, h, w, BORDERS['bold'], bold)

    header = ' Help '
    safe_addstr(win, y0, x0 + (w - len(header)) // 2, header, bold | curses.A_REVERSE)
    for i, line in enumerate(lines):
        safe_addstr(win, y0 + 1 + i, x0 + 1, line.ljust(w - 2), normal)
    safe_addstr(win, y0 + h - 1, x0 + (w - 15) // 2, ' any key: close ', bold)
    win.refresh()

def draw_main_grid(win, selected):
    win.erase()
    max_y, max_x = win.getmaxyx()
    normal = normal_attr()

    title = f'  {APP_TITLE}  '
    keys = '[←→] select  [Enter] expand  [?] help  [q] quit'
    safe_addstr(win, 0, (max_x - len(title))//2, title, normal | curses.A_BOLD | curses.A_REVERSE)
    safe_addstr(win, 1, (max_x - len(keys))//2, keys, normal)

    sections = list(TREE.keys())
    half_w = max_x // 2
    grid_h = max_y - 3

    for s_idx, section in enumerate(sections):
        sec = TREE[section]
        x = s_idx * half_w
        style = sec['style']
        attr = style_attr(style)
        bchars = resolve_border(style)
        sel = (s_idx == selected)

        fill_tile(win, 2, x, grid_h, half_w, style['fill'], attr)
        draw_box(win, 2, x, grid_h, half_w, bchars, attr)

        title_attr = attr | (curses.A_REVERSE if sel else 0)
        safe_addstr(win, 3, x + 2, sec['title'], title_attr)
        safe_addstr(win, 4, x + 1, '─' * (half_w - 2), attr)

        for i, line in enumerate(sec.get('summary', [])[:grid_h - 7]):
            if 3 + 2 + i < grid_h + 1:
                safe_addstr(win, 5 + i, x + 2, line[:half_w - 4], normal if line else attr)

        if sel:
            safe_addstr(win, grid_h + 1, x + 2, '[Enter] expand', attr)

    win.refresh()

def draw_section_grid(win, section, selected):
    win.erase()
    max_y, max_x = win.getmaxyx()
    normal = normal_attr()

    sec = TREE[section]
    sec_attr = style_attr(sec['style'])

    title = f"  {sec['title']}  "
    keys = '[↑↓←→] navigate  [Enter] detail  [Esc] back  [?] help  [q] quit'
    safe_addstr(win, 0, (max_x - len(title))//2, title, sec_attr | curses.A_REVERSE)
    safe_addstr(win, 1, (max_x - len(keys))//2, keys, normal)

    subsections = sec['subsections']
    cols = 2
    rows = (len(subsections) + cols - 1) // cols
    h_tile = (max_y - 3) // rows
    w_tile = max_x // cols

    for idx, sub in enumerate(subsections):
        row = idx // cols
        col = idx % cols
        y = 2 + row * h_tile
        x = col * w_tile
        sel = (idx == selected)

        style = sub['style']
        attr = style_attr(style)
        bchars = resolve_border(style)
        sel_attr = attr | (curses.A_REVERSE if sel else 0)

        fill_tile(win, y, x, h_tile, w_tile, style['fill'], attr)
        draw_box(win, y, x, h_tile, w_tile, bchars, attr)

        safe_addstr(win, y + 1, x + 2, sub['title'], sel_attr)
        safe_addstr(win, y + 2, x + 1, '─' * (w_tile - 2), attr)

        plain = get_pair(style['fg'], style['bg'])
        content = load_content(section, sub['id'])
        preview = extract_preview(content)
        for i, line in enumerate(preview.split('\n')[:h_tile - 5]):
            if line.strip():
                safe_addstr(win, y + 3 + i, x + 2, line[:w_tile - 4], plain)

        if sel:
            safe_addstr(win, y + h_tile - 2, x + 2, '[Enter]', attr)

    win.refresh()

def parse_inline(text, base, bold, code):
    """Split text into (str, attr) segments: **bold**, *italic*, `code`."""
    segments = []
    pos = 0
    for m in re.finditer(r'\*\*(.+?)\*\*|\*(.+?)\*|`(.+?)`', text):
        if m.start() > pos:
            segments.append((text[pos:m.start()], base))
        if m.group(1) is not None:
            segments.append((m.group(1), bold))
        elif m.group(2) is not None:
            segments.append((m.group(2), base | curses.A_UNDERLINE))
        else:
            segments.append((m.group(3), code))
        pos = m.end()
    if pos < len(text):
        segments.append((text[pos:], base))
    return segments or [(text, base)]

def draw_segments(win, y, x0, segments, max_x):
    x = x0
    for text, attr in segments:
        if x >= max_x - 1:
            break
        avail = max_x - x - 1
        try:
            win.addstr(y, x, text[:avail], attr)
        except curses.error:
            pass
        x += len(text)

def draw_content(win, section, subsection_id, scroll):
    win.erase()
    max_y, max_x = win.getmaxyx()

    sec = TREE[section]
    style = sec['style']
    for sub in sec['subsections']:
        if sub['id'] == subsection_id:
            style = sub['style']
            break

    attr = style_attr(style)
    plain = get_pair(style['fg'], style['bg'])
    normal = normal_attr()
    code_attr = attr | curses.A_REVERSE
    win.bkgd(' ', plain)

    content = load_content(section, subsection_id)
    lines = md_to_lines(content)

    safe_addstr(win, 0, 0, '═' * max_x, attr)
    safe_addstr(win, 1, 2, f"{sec['title']} › {subsection_id}", attr | curses.A_REVERSE)
    safe_addstr(win, 2, 0, '═' * max_x, attr)

    avail = max_y - 4
    max_scroll = max(0, len(lines) - avail)
    scroll = min(scroll, max_scroll)

    in_code = False
    for i in range(avail):
        idx = scroll + i
        if idx >= len(lines):
            break
        line = lines[idx]
        y = 3 + i

        if line.startswith('```'):
            in_code = not in_code
            safe_addstr(win, y, 0, '  ' + '─' * min(max_x - 3, 36), attr)
            continue

        if in_code:
            safe_addstr(win, y, 4, line, plain)
            continue

        if re.match(r'^[-*_=]{3,}$', line.strip()):
            safe_addstr(win, y, 0, '─' * (max_x - 1), attr)
            continue

        if line.startswith('# '):
            safe_addstr(win, y, 0, (' ' + line[2:])[:max_x - 1], attr | curses.A_BOLD | curses.A_REVERSE)
            continue

        if line.startswith('## '):
            draw_segments(win, y, 0, parse_inline(line[3:], attr | curses.A_BOLD, attr | curses.A_BOLD, code_attr), max_x)
            continue

        if line.startswith('### '):
            draw_segments(win, y, 2, parse_inline(line[4:], plain | curses.A_BOLD, plain | curses.A_BOLD, code_attr), max_x)
            continue

        if line.startswith('> '):
            safe_addstr(win, y, 0, '│', attr)
            draw_segments(win, y, 2, parse_inline(line[2:], plain, plain | curses.A_BOLD, code_attr), max_x)
            continue

        m = re.match(r'^(\s*)[*\-+] (.+)', line)
        if m:
            indent = len(m.group(1))
            safe_addstr(win, y, indent, '•', attr)
            draw_segments(win, y, indent + 2, parse_inline(m.group(2), plain, plain | curses.A_BOLD, code_attr), max_x)
            continue

        m = re.match(r'^(\s*)(\d+[.)]) (.+)', line)
        if m:
            indent = len(m.group(1))
            safe_addstr(win, y, indent, m.group(2), attr)
            draw_segments(win, y, indent + len(m.group(2)) + 1, parse_inline(m.group(3), plain, plain | curses.A_BOLD, code_attr), max_x)
            continue

        if line:
            draw_segments(win, y, 0, parse_inline(line, plain, plain | curses.A_BOLD, code_attr), max_x)

    safe_addstr(win, max_y - 2, 0, '─' * max_x, attr)
    scroll_info = f' ({scroll+1}–{min(scroll+avail, len(lines))}/{len(lines)})' if len(lines) > avail else ''
    nav = f'[↑↓] scroll  [←→] subsection  [Esc] back  [?] help  [q] quit{scroll_info}'
    safe_addstr(win, max_y - 1, 0, nav, normal)

    win.refresh()


def main(stdscr):
    global TREE, APP_TITLE

    TREE = discover_tree(CONTENT_DIR)

    root_index = CONTENT_DIR / 'index.md'
    if root_index.exists():
        fm, _ = parse_frontmatter(root_index.read_text())
        APP_TITLE = fm.get('title', 'MOSAIC')

    try:
        curses.set_escdelay(10)
    except AttributeError:
        pass

    init_colors(TREE)
    stdscr.keypad(True)
    curses.curs_set(0)
    curses.mousemask(curses.ALL_MOUSE_EVENTS | curses.REPORT_MOUSE_POSITION)

    mode = 'main'
    section_idx = 0
    subsection_idx = 0
    scroll = 0
    show_help = False

    sections = list(TREE.keys())

    while True:
        max_y, max_x = stdscr.getmaxyx()

        if mode == 'main':
            draw_main_grid(stdscr, section_idx)
        elif mode == 'section':
            draw_section_grid(stdscr, sections[section_idx], subsection_idx)
        elif mode == 'content':
            section = sections[section_idx]
            subsection_id = TREE[section]['subsections'][subsection_idx]['id']
            draw_content(stdscr, section, subsection_id, scroll)

        if show_help:
            draw_help(stdscr, mode)

        key = stdscr.getch()

        if show_help:
            show_help = False
            continue

        if key == ord('?'):
            show_help = True
            continue

        if mode == 'main':
            if key == ord('q'):
                break
            elif key == curses.KEY_LEFT:
                section_idx = (section_idx - 1) % len(sections)
            elif key == curses.KEY_RIGHT:
                section_idx = (section_idx + 1) % len(sections)
            elif key in (10, 13, curses.KEY_ENTER):
                mode = 'section'
                subsection_idx = 0
            elif key == curses.KEY_MOUSE:
                try:
                    _, mx, my, _, bstate = curses.getmouse()
                    if bstate & curses.BUTTON1_CLICKED:
                        half_w = max_x // 2
                        section_idx = min(mx // half_w, len(sections) - 1)
                        mode = 'section'
                        subsection_idx = 0
                except curses.error:
                    pass

        elif mode == 'section':
            section = sections[section_idx]
            n_subs = len(TREE[section]['subsections'])
            cols = 2

            if key == ord('q'):
                break
            elif key == 27:
                mode = 'main'
            elif key == curses.KEY_LEFT:
                subsection_idx = (subsection_idx - 1) % n_subs
            elif key == curses.KEY_RIGHT:
                subsection_idx = (subsection_idx + 1) % n_subs
            elif key == curses.KEY_UP:
                subsection_idx = max(0, subsection_idx - cols)
            elif key == curses.KEY_DOWN:
                subsection_idx = min(n_subs - 1, subsection_idx + cols)
            elif key in (10, 13, curses.KEY_ENTER):
                mode = 'content'
                scroll = 0
            elif key == curses.KEY_MOUSE:
                try:
                    _, mx, my, _, bstate = curses.getmouse()
                    if bstate & curses.BUTTON1_CLICKED:
                        subsections = TREE[section]['subsections']
                        rows = (len(subsections) + cols - 1) // cols
                        h_tile = (max_y - 3) // rows
                        w_tile = max_x // cols
                        if my >= 2 and h_tile > 0:
                            col = min(mx // w_tile, cols - 1)
                            row = (my - 2) // h_tile
                            idx = row * cols + col
                            if 0 <= idx < len(subsections):
                                subsection_idx = idx
                                mode = 'content'
                                scroll = 0
                except curses.error:
                    pass

        elif mode == 'content':
            if key == ord('q'):
                break
            elif key == 27:
                mode = 'section'
                scroll = 0
            elif key == curses.KEY_UP:
                scroll = max(0, scroll - 3)
            elif key == curses.KEY_DOWN:
                scroll += 3
            elif key == curses.KEY_LEFT:
                section = sections[section_idx]
                n_subs = len(TREE[section]['subsections'])
                subsection_idx = (subsection_idx - 1) % n_subs
                scroll = 0
            elif key == curses.KEY_RIGHT:
                section = sections[section_idx]
                n_subs = len(TREE[section]['subsections'])
                subsection_idx = (subsection_idx + 1) % n_subs
                scroll = 0
            elif key == curses.KEY_MOUSE:
                try:
                    _, mx, my, _, bstate = curses.getmouse()
                    if bstate & curses.BUTTON4_PRESSED:
                        scroll = max(0, scroll - 3)
                    elif bstate & curses.BUTTON5_PRESSED:
                        scroll += 3
                except curses.error:
                    pass

if __name__ == '__main__':
    import os
    os.environ.setdefault('ESCDELAY', '25')
    if len(sys.argv) > 1:
        CONTENT_DIR = Path(sys.argv[1]).resolve()
    if not CONTENT_DIR.exists():
        print(f"mosaic: content directory not found: {CONTENT_DIR}", file=sys.stderr)
        print(f"usage: python3 mosaic.py [content_dir]", file=sys.stderr)
        sys.exit(1)
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
