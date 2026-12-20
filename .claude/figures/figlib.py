"""Small helpers for the handbook's inline SVG figures.

A figure is drawn on a fixed canvas (viewBox) with the CSS classes from src/styles/custom.css,
so it follows the light/dark theme:

  boxes:  rom (chip vendor ROM), ub (built from U-Boot), fw (other firmware), os (OS files),
          mem (plain outline), note (dashed outline)
  text:   t (normal), ts (small, grey), tb (bold), mono (with ts, for addresses)
  lines:  ln, dash; step circles: step / stept

Each figure is one line of HTML: <figure class="figure" data-fig="NAME">...</figure>.
inject() replaces that line in a Markdown file, so a post holds a placeholder
<figure class="figure" data-fig="NAME"></figure> and the generator fills it in.
"""
import html
import os
import re

CHAR_W = 6.6   # rough width of one character of 12px text, for laying out legends


def esc(s):
    return html.escape(str(s), quote=False)


class Fig:
    def __init__(self, name, w, h, label):
        self.name, self.w, self.h, self.label = name, w, h, label
        self.mid = f'ah-{name}'
        self.o = []

    # --- primitives ---------------------------------------------------------------------
    def text(self, x, y, s, cls='t', anchor='start'):
        a = f' text-anchor="{anchor}"' if anchor != 'start' else ''
        self.o.append(f'<text x="{x:g}" y="{y:g}"{a} class="{cls}">{esc(s)}</text>')

    def rect(self, x, y, w, h, cls, r=4):
        self.o.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" class="{cls}"/>')

    def box(self, x, y, w, h, cls, label=None, sub=None, small=False, top=None):
        """A box with a centred label and an optional second, smaller line.
        top: a small caption written inside the box, near its top edge (for containers)."""
        self.rect(x, y, w, h, cls)
        if top:
            self.text(x + 10, y + 18, top, 'ts')
        if label is not None:
            cx = x + w / 2
            if sub:
                self.text(cx, y + h / 2 - 2, label, 'ts' if small else 't', 'middle')
                self.text(cx, y + h / 2 + 14, sub, 'ts', 'middle')
            else:
                self.text(cx, y + h / 2 + 5, label, 'ts' if small else 't', 'middle')

    def hexagon(self, x, y, w, h, cls, label, sub=None):
        """A flowchart decision shape with pointed ends, like datasheet boot flowcharts."""
        p = h / 2
        pts = f'{x:g},{y + p:g} {x + p:g},{y:g} {x + w - p:g},{y:g} {x + w:g},{y + p:g} {x + w - p:g},{y + h:g} {x + p:g},{y + h:g}'
        self.o.append(f'<polygon points="{pts}" class="{cls}"/>')
        cx = x + w / 2
        if sub:
            self.text(cx, y + h / 2 - 2, label, 't', 'middle')
            self.text(cx, y + h / 2 + 14, sub, 'ts', 'middle')
        else:
            self.text(cx, y + h / 2 + 5, label, 't', 'middle')

    def stage(self, x, y, w, h, cls, title, lines):
        """A stage box: a bold title and one or two small lines under it."""
        self.rect(x, y, w, h, cls, r=8)
        cx = x + w / 2
        top = y + h / 2 - 8 * len(lines) + 2
        self.text(cx, top, title, 'tb', 'middle')
        for i, line in enumerate(lines):
            self.text(cx, top + 20 + i * 16, line, 'ts', 'middle')

    def link(self, href):
        """Everything drawn until end_link() becomes a link to href."""
        self.o.append(f'<a href="{esc(href)}">')

    def end_link(self):
        self.o.append('</a>')

    def addr(self, x, y, a, anchor='start'):
        self.text(x, y, a, 'ts mono', anchor)

    def line(self, d, dash=False):
        self.o.append(f'<path d="{d}" class="ln{" dash" if dash else ""}"/>')

    def arrow(self, d, dash=False):
        self.o.append(f'<path d="{d}" class="ln{" dash" if dash else ""}" marker-end="url(#{self.mid})"/>')

    def step(self, x, y, n):
        self.o.append(f'<circle cx="{x:g}" cy="{y:g}" r="9" class="step"/>')
        self.text(x, y + 4, n, 'stept', 'middle')

    def dot(self, x, y):
        self.o.append(f'<circle cx="{x:g}" cy="{y:g}" r="4" class="step"/>')

    def vdots(self, x, y):
        self.text(x, y, '⋮', 'ts', 'middle')

    # --- compound helpers ---------------------------------------------------------------
    def chain(self, x0, y, w, h, gap, items):
        """A row of boxes joined by arrows. items: [(cls, label, sub-or-None), ...].
        Returns the x of each box."""
        xs = []
        for i, (cls, label, sub) in enumerate(items):
            x = x0 + i * (w + gap)
            xs.append(x)
            self.box(x, y, w, h, cls, label, sub)
            if i:
                self.arrow(f'M{x - gap:g},{y + h / 2:g} L{x - 2:g},{y + h / 2:g}')
        return xs

    def legend(self, x, y, items, gap=26):
        """items: [(cls, label), ...] laid out left to right from (x, y)."""
        for cls, label in items:
            self.o.append(f'<rect x="{x:g}" y="{y:g}" width="14" height="14" rx="3" class="{cls}"/>')
            self.text(x + 20, y + 11, label, 'ts')
            x += 20 + len(label) * CHAR_W + gap

    # --- output -------------------------------------------------------------------------
    def html(self, caption=None, steps=None):
        """The caption starts with the figure number (filled in by inject()) and the title."""
        marker = (f'<defs><marker id="{self.mid}" viewBox="0 0 10 10" refX="9" refY="5" '
                  f'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                  f'<path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs>')
        cap = f'<span class="fig-num"></span> {esc(self.label)}.'
        if caption:
            cap += ' ' + esc(caption)
        if steps:
            cap += '<ol>' + ''.join(f'<li>{esc(s)}</li>' for s in steps) + '</ol>'
        return (f'<figure class="figure" id="fig-{self.name}" data-fig="{self.name}">'
                f'<svg viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{esc(self.label)}">'
                f'{marker}{"".join(self.o)}</svg><figcaption>{cap}</figcaption></figure>')


# Colours of a terminal, for screens(): the usual 16, with the bold ones brightened only where they
# sit on a dark background.
TERM = {0: '#2e3436', 1: '#cc0000', 2: '#4e9a06', 3: '#c4a000', 4: '#2f5597', 5: '#75507b',
        6: '#06989a', 7: '#d9dad6'}
BRIGHT = {1: '#ef2929', 3: '#fce94f', 6: '#7fe0e0', 7: '#ffffff'}
BOX = {'q': 'lr', 'x': 'ud', 'l': 'rd', 'k': 'ld', 'm': 'ru', 'j': 'lu', 't': 'udr', 'u': 'udl',
       'v': 'lru', 'w': 'lrd', 'n': 'lrud'}


def screen(name, ans_path, label, cols=80, cw=9, ch=18):
    """A terminal screen as a figure, from `tmux capture-pane -e -p`. Every run of text is fitted to
    its cells and the box lines are drawn, so it looks the same whatever the font. The colours are
    the program's own and do not follow the light/dark theme, like a screenshot."""
    cells = []
    fg, bg, bold, acs = 7, 0, False, False
    for line in open(ans_path, encoding='utf-8').read().split('\n'):
        row = []
        i = 0
        while i < len(line):
            m = re.match(r'\x1b\[([0-9;]*)m', line[i:])
            if m:
                for c in (int(x or 0) for x in m.group(1).split(';')):
                    if c == 0:
                        fg, bg, bold = 7, 0, False
                    elif c == 1:
                        bold = True
                    elif 30 <= c <= 37:
                        fg = c - 30
                    elif 40 <= c <= 47:
                        bg = c - 40
                    elif c == 39:
                        fg = 7
                    elif c == 49:
                        bg = 0
                    else:
                        raise SystemExit(f'{ans_path}: SGR {c} not handled')
                i += m.end()
                continue
            c = line[i]
            i += 1
            if c in '\x0e\x0f':
                acs = c == '\x0e'
                continue
            if acs and c not in BOX:          # arrows of the same line-drawing set
                row.append(({'+': '→', '-': '↑', '.': '↓'}.get(c, c), fg, bg, bold, False))
            else:
                row.append((c, fg, bg, bold, acs))
        # tmux leaves out the blank cells at the end of a line: they keep the last colour
        row += [(' ', fg, bg, bold, False)] * (cols - len(row))
        cells.append(row[:cols])
    while cells and all(c[0] == ' ' for c in cells[-1]):
        cells.pop()
    f = Fig(name, cols * cw, len(cells) * ch, label)
    for y, row in enumerate(cells):
        x = 0
        while x < cols:                       # backgrounds
            n = x
            while n < cols and row[n][2] == row[x][2]:
                n += 1
            f.o.append(f'<rect x="{x * cw}" y="{y * ch}" width="{(n - x) * cw}" height="{ch + (y < len(cells) - 1)}" '
                       f'fill="{TERM[row[x][2]]}"/>')
            x = n
    for y, row in enumerate(cells):
        def colour(c):
            return BRIGHT.get(c[1], TERM[c[1]]) if c[3] else TERM[c[1]]
        lines = {}
        for x, c in enumerate(row):           # box lines
            if c[4] and c[0] in BOX:
                cx, cy = x * cw + cw / 2, y * ch + ch / 2
                ends = {'l': (x * cw, cy), 'r': ((x + 1) * cw, cy), 'u': (cx, y * ch), 'd': (cx, (y + 1) * ch)}
                lines.setdefault(colour(c), []).extend(
                    f'M{cx:g},{cy:g} L{ends[e][0]:g},{ends[e][1]:g}' for e in BOX[c[0]])
        for col, d in lines.items():
            f.o.append(f'<path d="{" ".join(d)}" stroke="{col}" stroke-width="1.2" fill="none"/>')
        x = 0
        while x < cols:                       # text, one element per run of the same style
            c = row[x]
            if c[0] == ' ' or c[4]:
                x += 1
                continue
            n = x
            while n < cols and not row[n][4] and row[n][1] == c[1] and row[n][3] == c[3] \
                    and not (row[n][0] == ' ' and (n + 1 >= cols or row[n + 1][0] == ' ')):
                n += 1
            s = ''.join(r[0] for r in row[x:n])
            f.o.append(f'<text x="{x * cw}" y="{y * ch + 13}" textLength="{len(s) * cw}" lengthAdjust="spacingAndGlyphs" '
                       f'class="term{" b" if c[3] else ""}" fill="{colour(c)}">{esc(s)}</text>')
            x = n
    return f.html()


FIG_LINE = re.compile(r'^<figure class="figure"[^>]*\bdata-fig="([\w-]+)"[^>]*>.*$', re.M)


def inject(md_path, figures, prefix=None):
    """Fill the figures into md_path, then number them.

    A placeholder is a line <figure class="figure" data-fig="NAME"></figure>; a filled-in figure
    line is replaced again on every run. Figures are numbered in page order as <post>-<n>
    ("Figure 1.1-3", "Hình 1.1-3"), and every link [any text](#fig-NAME) in the page gets the
    current number as its text, so the prose can refer to figures by number."""
    text = open(md_path, encoding='utf-8').read()
    for name, fig_html in figures.items():
        pat = re.compile(r'^<figure class="figure"[^>]*\bdata-fig="' + re.escape(name) + r'"[^>]*>.*$', re.M)
        text, n = pat.subn(lambda _m: fig_html, text)
        if n != 1:
            raise SystemExit(f'{md_path}: placeholder for figure "{name}" found {n} times')
    m = re.search(r'^post:\s*"?([\w.]+)"?', text, re.M)
    post = m.group(1) if m else prefix   # a part overview has no post: use the part number
    if post is None:
        raise SystemExit(f'{md_path}: no post number; pass prefix=')
    word = 'Hình' if '/vi/' in md_path.replace(os.sep, '/') else 'Figure'
    numbers = {}
    for i, m in enumerate(FIG_LINE.finditer(text), 1):
        numbers[m.group(1)] = f'{word} {post}-{i}'
    lines = text.split('\n')
    for k, line in enumerate(lines):
        m = FIG_LINE.match(line)
        if m:
            lines[k] = re.sub(r'<span class="fig-num">[^<]*</span>',
                              f'<span class="fig-num">{numbers[m.group(1)]}.</span>', line)
    text = '\n'.join(lines)
    for name, num in numbers.items():
        text = re.sub(r'\[[^\]]*\]\(#fig-' + re.escape(name) + r'\)', f'[{num}](#fig-{name})', text)
    bad = [n for n in re.findall(r'\]\(#fig-([\w-]+)\)', text) if n not in numbers]
    if bad:
        raise SystemExit(f'{md_path}: links to unknown figures: {", ".join(sorted(set(bad)))}')
    open(md_path, 'w', encoding='utf-8').write(text)


def touch_later(paths, delay=1.5):
    """The dev server can miss a write that follows another one closely and keep showing the old
    page. Touching the files again a moment later makes it reload them."""
    import os
    import time
    time.sleep(delay)
    for p in paths:
        os.utime(p)
