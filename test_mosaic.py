#!/usr/bin/env python3
"""Tests for mosaic.py — no curses required."""
import sys
import tempfile
from pathlib import Path

# Patch curses before import so mosaic loads without a terminal
import types
curses_stub = types.ModuleType('curses')
curses_stub.COLOR_BLACK   = 0
curses_stub.COLOR_RED     = 1
curses_stub.COLOR_GREEN   = 2
curses_stub.COLOR_YELLOW  = 3
curses_stub.COLOR_BLUE    = 4
curses_stub.COLOR_MAGENTA = 5
curses_stub.COLOR_CYAN    = 6
curses_stub.COLOR_WHITE   = 7
curses_stub.A_BOLD      = 0
curses_stub.A_REVERSE   = 0
curses_stub.A_UNDERLINE = 0
curses_stub.ACS_VLINE    = ord('|')
curses_stub.ACS_HLINE    = ord('-')
curses_stub.ACS_ULCORNER = ord('+')
curses_stub.ACS_URCORNER = ord('+')
curses_stub.KEY_LEFT  = 260
curses_stub.KEY_RIGHT = 261
curses_stub.KEY_UP    = 259
curses_stub.KEY_DOWN  = 258
curses_stub.KEY_ENTER = 343
curses_stub.KEY_MOUSE = 409
curses_stub.ALL_MOUSE_EVENTS      = 0xffff
curses_stub.REPORT_MOUSE_POSITION = 0x8000000
curses_stub.BUTTON1_CLICKED  = 4
curses_stub.BUTTON4_PRESSED  = 0x10000
curses_stub.BUTTON5_PRESSED  = 0x200000
curses_stub.error = Exception
def _color_pair(n): return n
curses_stub.color_pair = _color_pair
def _noop(*a, **kw): pass
curses_stub.start_color      = _noop
curses_stub.use_default_colors = _noop
curses_stub.init_pair        = _noop
curses_stub.curs_set         = _noop
curses_stub.mousemask        = lambda mask: (0, 0)
curses_stub.wrapper          = lambda f: f(None)
sys.modules['curses'] = curses_stub

import mosaic


def test_extract_preview_present():
    text = "before\n---\npreview line\n---\nafter"
    assert mosaic.extract_preview(text) == "preview line"

def test_extract_preview_absent():
    text = "no separators here"
    assert mosaic.extract_preview(text) == ""

def test_extract_preview_malformed_single_sep():
    text = "before\n---\nonly one sep"
    assert mosaic.extract_preview(text) == ""

def test_extract_preview_empty_between():
    text = "before\n---\n\n---\nafter"
    assert mosaic.extract_preview(text) == ""

def test_load_content_missing():
    result = mosaic.load_content("nonexistent_section", "nonexistent_sub")
    assert result.startswith("Content not found:")

def test_load_content_include_directive():
    with tempfile.TemporaryDirectory() as tmpdir:
        base = Path(tmpdir)
        section_dir = base / "sect"
        section_dir.mkdir()
        canonical = base / "canonical.md"
        canonical.write_text("# Canonical Content\nReal text here.")
        include_file = section_dir / "sub.md"
        include_file.write_text("<!-- include: ../canonical.md -->")

        orig_dir = mosaic.CONTENT_DIR
        mosaic.CONTENT_DIR = base
        try:
            result = mosaic.load_content("sect", "sub")
        finally:
            mosaic.CONTENT_DIR = orig_dir

        assert result == "# Canonical Content\nReal text here."

def test_load_content_include_missing_target():
    with tempfile.TemporaryDirectory() as tmpdir:
        base = Path(tmpdir)
        section_dir = base / "sect"
        section_dir.mkdir()
        include_file = section_dir / "sub.md"
        include_file.write_text("<!-- include: ../missing.md -->")

        orig_dir = mosaic.CONTENT_DIR
        mosaic.CONTENT_DIR = base
        try:
            result = mosaic.load_content("sect", "sub")
        finally:
            mosaic.CONTENT_DIR = orig_dir

        assert result == "<!-- include: ../missing.md -->"

def test_scroll_clamp_normal():
    lines, avail, scroll = 20, 10, 7
    max_scroll = max(0, lines - avail)
    assert min(scroll, max_scroll) == 7

def test_scroll_clamp_over():
    lines, avail, scroll = 20, 10, 99
    max_scroll = max(0, lines - avail)
    assert min(scroll, max_scroll) == 10

def test_scroll_clamp_fits():
    lines, avail, scroll = 5, 10, 3
    max_scroll = max(0, lines - avail)
    assert min(scroll, max_scroll) == 0

def test_index_wrap_forward():
    n = 3
    assert (2 + 1) % n == 0

def test_index_wrap_backward():
    n = 3
    assert (0 - 1) % n == 2

def test_md_to_lines():
    text = "line1\nline2\nline3"
    assert mosaic.md_to_lines(text) == ["line1", "line2", "line3"]

def test_resolve_style_known():
    s = mosaic.resolve_style('RED')
    assert s['fg'] == curses_stub.COLOR_RED
    assert 'border' in s

def test_resolve_style_fallback():
    s = mosaic.resolve_style('NONEXISTENT')
    assert s is mosaic.STYLES['default']

def test_resolve_border_preset():
    style = {'fg': 1, 'bg': -1, 'fill': ' ', 'border': 'single', 'attrs': 0}
    b = mosaic.resolve_border(style)
    assert b is not None
    assert b['tl'] == '┌'
    assert b['tr'] == '┐'
    assert b['bl'] == '└'
    assert b['br'] == '┘'

def test_resolve_border_bold_preset():
    style = mosaic.STYLES['RED']
    b = mosaic.resolve_border(style)
    assert b is not None
    assert b['tl'] == '┏'
    assert b['br'] == '┛'

def test_resolve_border_double_preset():
    style = mosaic.STYLES['MAGENTA']
    b = mosaic.resolve_border(style)
    assert b is not None
    assert b['tl'] == '╔'
    assert b['br'] == '╝'

def test_resolve_border_inline():
    custom = {'top': '~', 'bottom': '~', 'left': '|', 'right': '|',
              'tl': '+', 'tr': '+', 'bl': '+', 'br': '+'}
    style = {'fg': 1, 'bg': -1, 'fill': ' ', 'border': custom, 'attrs': 0}
    assert mosaic.resolve_border(style) is custom

def test_resolve_border_none():
    style = {'fg': 1, 'bg': -1, 'fill': ' ', 'border': 'none', 'attrs': 0}
    assert mosaic.resolve_border(style) is None

def test_borders_all_presets_have_eight_keys():
    required = {'top', 'bottom', 'left', 'right', 'tl', 'tr', 'bl', 'br'}
    for name, b in mosaic.BORDERS.items():
        if b is not None:
            assert set(b.keys()) == required, f"BORDERS['{name}'] missing keys"

def test_styles_default_present():
    assert 'default' in mosaic.STYLES

def test_parse_frontmatter_basic():
    text = "---\ntitle: Foo\nstyle: RED\n---\n# Body"
    fm, body = mosaic.parse_frontmatter(text)
    assert fm == {'title': 'Foo', 'style': 'RED'}
    assert body == "# Body"

def test_parse_frontmatter_absent():
    text = "# No frontmatter"
    fm, body = mosaic.parse_frontmatter(text)
    assert fm == {}
    assert body == "# No frontmatter"

def test_parse_frontmatter_style_field():
    text = "---\nstyle: CYAN\nstyle.fill: X\n---\nBody"
    fm, _ = mosaic.parse_frontmatter(text)
    assert fm['style'] == 'CYAN'
    assert fm['style.fill'] == 'X'

def test_resolve_style_from_fm_preset():
    fm = {'style': 'RED'}
    s = mosaic.resolve_style_from_fm(fm)
    assert s['fg'] == curses_stub.COLOR_RED
    assert s['border'] == 'bold'

def test_resolve_style_from_fm_default():
    s = mosaic.resolve_style_from_fm({})
    assert s == mosaic.STYLES['default']

def test_resolve_style_from_fm_field_override():
    fm = {'style': 'RED', 'style.fill': 'X'}
    s = mosaic.resolve_style_from_fm(fm)
    assert s['fill'] == 'X'
    assert s['fg'] == curses_stub.COLOR_RED

def test_discover_tree_basic():
    with tempfile.TemporaryDirectory() as tmpdir:
        base = Path(tmpdir)
        sec = base / "mysec"
        sec.mkdir()
        (sec / "index.md").write_text("---\ntitle: My Section\nstyle: GREEN\norder: a, b\n---\nSummary.")
        (sec / "a.md").write_text("---\ntitle: A\nstyle: RED\n---\nContent A")
        (sec / "b.md").write_text("---\ntitle: B\nstyle: CYAN\n---\nContent B")
        tree = mosaic.discover_tree(base)
        assert 'mysec' in tree
        assert tree['mysec']['title'] == 'My Section'
        subs = tree['mysec']['subsections']
        assert len(subs) == 2
        assert subs[0]['id'] == 'a'
        assert subs[1]['title'] == 'B'

def test_discover_tree_missing_index():
    with tempfile.TemporaryDirectory() as tmpdir:
        base = Path(tmpdir)
        (base / "noindex").mkdir()
        tree = mosaic.discover_tree(base)
        assert 'noindex' not in tree

def test_discover_tree_order():
    with tempfile.TemporaryDirectory() as tmpdir:
        base = Path(tmpdir)
        sec = base / "s"
        sec.mkdir()
        (sec / "index.md").write_text("---\ntitle: S\norder: z, a\n---\n")
        (sec / "a.md").write_text("---\ntitle: A\n---\n")
        (sec / "z.md").write_text("---\ntitle: Z\n---\n")
        tree = mosaic.discover_tree(base)
        subs = tree['s']['subsections']
        assert subs[0]['id'] == 'z'
        assert subs[1]['id'] == 'a'

def test_load_content_strips_frontmatter():
    with tempfile.TemporaryDirectory() as tmpdir:
        base = Path(tmpdir)
        sec = base / "s"
        sec.mkdir()
        (sec / "sub.md").write_text("---\ntitle: Sub\n---\n# Actual Content")
        orig_dir = mosaic.CONTENT_DIR
        mosaic.CONTENT_DIR = base
        try:
            result = mosaic.load_content("s", "sub")
        finally:
            mosaic.CONTENT_DIR = orig_dir
        assert '---' not in result
        assert '# Actual Content' in result


# --- flat file parser tests ---

def test_parse_style_comment_basic():
    fm = mosaic.parse_style_comment('<!-- style: CYAN; style.bg: BLACK -->')
    assert fm['style'] == 'CYAN'
    assert fm['style.bg'] == 'BLACK'

def test_parse_style_comment_empty():
    assert mosaic.parse_style_comment('not a comment') == {}

def test_parse_style_comment_single():
    fm = mosaic.parse_style_comment('<!-- style: RED -->')
    assert fm['style'] == 'RED'

def test_parse_flat_md_titles():
    with tempfile.NamedTemporaryFile(suffix='.md', mode='w', delete=False) as f:
        f.write("# My App\n\n## Alpha\nPreview A\n\n## Beta\nPreview B\n")
        path = Path(f.name)
    try:
        title, nodes = mosaic.parse_flat_md(path)
        assert title == 'My App'
        assert len(nodes) == 2
        assert nodes[0]['title'] == 'Alpha'
        assert nodes[1]['title'] == 'Beta'
    finally:
        path.unlink()

def test_parse_flat_md_preview_split():
    with tempfile.NamedTemporaryFile(suffix='.md', mode='w', delete=False) as f:
        f.write("## Tile\nShort preview.\n---\nFull content here.\n")
        path = Path(f.name)
    try:
        _, nodes = mosaic.parse_flat_md(path)
        assert 'Short preview.' in nodes[0]['preview']
        assert 'Full content here.' in nodes[0]['content']
    finally:
        path.unlink()

def test_parse_flat_md_nested():
    with tempfile.NamedTemporaryFile(suffix='.md', mode='w', delete=False) as f:
        f.write("## Parent\n\n### Child One\nContent 1\n\n### Child Two\nContent 2\n")
        path = Path(f.name)
    try:
        _, nodes = mosaic.parse_flat_md(path)
        assert len(nodes) == 1
        parent = nodes[0]
        assert parent['title'] == 'Parent'
        assert parent['children'] is not None
        assert len(parent['children']) == 2
        assert parent['children'][0]['title'] == 'Child One'
        assert parent['children'][1]['title'] == 'Child Two'
    finally:
        path.unlink()

def test_parse_flat_md_leaf_has_no_children():
    with tempfile.NamedTemporaryFile(suffix='.md', mode='w', delete=False) as f:
        f.write("## Solo\nJust content, no sub-headings.\n")
        path = Path(f.name)
    try:
        _, nodes = mosaic.parse_flat_md(path)
        assert nodes[0]['children'] is None
    finally:
        path.unlink()

def test_parse_flat_md_style_comment():
    with tempfile.NamedTemporaryFile(suffix='.md', mode='w', delete=False) as f:
        f.write("## Tile\n<!-- style: CYAN -->\nBody text.\n")
        path = Path(f.name)
    try:
        _, nodes = mosaic.parse_flat_md(path)
        assert nodes[0]['style']['fg'] == curses_stub.COLOR_CYAN
    finally:
        path.unlink()

def test_collect_flat_styles():
    nodes = [
        {'style': {'fg': 1, 'bg': -1}, 'children': [
            {'style': {'fg': 2, 'bg': -1}, 'children': None},
        ]},
        {'style': {'fg': 3, 'bg': -1}, 'children': None},
    ]
    styles = mosaic.collect_flat_styles(nodes)
    assert len(styles) == 3
    assert styles[0]['fg'] == 1
    assert styles[1]['fg'] == 2
    assert styles[2]['fg'] == 3


if __name__ == '__main__':
    tests = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
    passed = failed = 0
    for t in tests:
        try:
            t()
            print(f"  ok  {t.__name__}")
            passed += 1
        except Exception as e:
            print(f"FAIL  {t.__name__}: {e}")
            failed += 1
    print(f"\n{passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)
