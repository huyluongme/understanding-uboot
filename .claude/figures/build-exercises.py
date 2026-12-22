"""Figure for section 2.4 (build-system/exercises), English and Vietnamese.

Run from anywhere:  python3 .claude/figures/build-exercises.py

Where the facts come from (.claude/lab/ex2-early-static.txt, Orange Pi PC on QEMU, `static int calls` in
dram_init() of board/sunxi/board.c):
- relhit: .rel.dyn starts at 0x4a06def8 with the pairs (0x4a000020, 0x17), (0x4a000024, 0x17), ... `calls` is at
  0x4a06defc, on the type of the first pair, and the log says "dram_init: call 24" (0x17 + 1).
  relocate_code() skips every pair whose type is not R_ARM_RELATIVE (arch/arm/lib/relocate.S L111-L133).
  The words of the copy were read with md.l 0x7df88020 (relocaddr 0x7df88000): 4a000060 in this build,
  7df88060 in the normal one, and 7df880c0, 7df88120 after it in both.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib import Fig, inject, touch_later  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PAGES = {
    'en': os.path.join(ROOT, 'src/content/docs/build-system/exercises.md'),
    'vi': os.path.join(ROOT, 'src/content/docs/vi/build-system/exercises.md'),
}

T = {
    'en': dict(relhit=("One entry of .rel.dyn with a wrong type", "the copy in RAM", "place", "type",
                       "skipped", "+ reloc off")),
    'vi': dict(relhit=("Một entry của .rel.dyn bị sai loại", "bản chép trong RAM", "vị trí", "loại",
                       "bị bỏ qua", "+ reloc off")),
}


def figures(L):
    title, copy, place, kind, skipped, added = T[L]['relhit']
    f = Fig('relhit', 770, 196, title)
    X, W, H, Y, RX, RW = 40, 130, 34, 44, 480, 150
    f.text(X, 30, '.rel.dyn', 'tb')
    f.text(RX, 30, copy, 'tb')
    f.text(X + W * 1.5, 14, 'calls++', 'code', 'middle')
    f.arrow(f'M{X + W * 1.5},{20} L{X + W * 1.5},{Y - 2}')
    rows = (('0x4a000020', '0x17 + 1', '0x4a000060', '0x7df88020'),
            ('0x4a000024', '0x17', '0x7df880c0', '0x7df88024'),
            ('0x4a000028', '0x17', '0x7df88120', '0x7df88028'))
    for i, (addr, typ, word, at) in enumerate(rows):
        y = Y + i * H
        cy = y + H / 2
        f.rect(X, y, W, H, 'mem', r=0)
        f.rect(X + W, y, W, H, 'run' if i == 0 else 'mem', r=0)
        f.text(X + W / 2, cy + 4, addr, 'code', 'middle')
        f.text(X + W * 1.5, cy + 4, typ, 'code', 'middle')
        f.rect(RX, y, RW, H, 'note' if i == 0 else 'ub', r=0)
        f.text(RX + RW / 2, cy + 4, word, 'code', 'middle')
        f.addr(RX + RW + 10, cy + 4, at)
        f.arrow(f'M{X + 2 * W + 4},{cy} L{RX - 2},{cy}', dash=i == 0)
        f.text((X + 2 * W + RX) / 2, cy - 6, skipped if i == 0 else added, 'ts', 'middle')
    f.vdots(X + W / 2, Y + 3 * H + 18)
    f.vdots(X + W * 1.5, Y + 3 * H + 18)
    f.vdots(RX + RW / 2, Y + 3 * H + 18)
    f.text(X + W / 2, Y + 3 * H + 42, place, 'ts', 'middle')
    f.text(X + W * 1.5, Y + 3 * H + 42, kind, 'ts', 'middle')
    return {'relhit': f.html()}


if __name__ == '__main__':
    for lang, page in PAGES.items():
        if not os.path.exists(page):
            print('skipped (missing)', os.path.relpath(page, ROOT))
            continue
        inject(page, figures(lang))
        print('updated', os.path.relpath(page, ROOT))
    touch_later([p for p in PAGES.values() if os.path.exists(p)])
