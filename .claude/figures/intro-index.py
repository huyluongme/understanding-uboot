"""Figure for the Part 1 overview (intro/index): the path through the part.

Run: python3 .claude/figures/intro-index.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib import Fig, inject, touch_later  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PAGES = {
    'en': (os.path.join(ROOT, 'src/content/docs/intro/index.md'), '/understanding-uboot/intro/'),
    'vi': (os.path.join(ROOT, 'src/content/docs/vi/intro/index.md'), '/understanding-uboot/vi/intro/'),
}
SLUGS = ('what-is-uboot', 'lab-setup', 'first-boot', 'reading-the-source', 'armv8-primer',
         'debug-toolkit', 'exercises')

T = {
    'en': dict(
        title="The path through Part 1",
        posts=(("1.1 What U-Boot is", "the whole boot chain"), ("1.2 The lab", "U-Boot running in QEMU"),
               ("1.3 First boot", "read the log, use the prompt"), ("1.4 The source", "find code behind the log"),
               ("1.5 ARMv8", "read start-up assembly"), ("1.6 Debugging", "find why it crashed"),
               ("1.7 Exercises", "try it on the lab")),
        skim="skim if you know ARM assembly",
        legend=("reading only", "uses the lab", "exercises"),
        cap="Each post uses the ones before it. Click a box to open the post.",
    ),
    'vi': dict(
        title="Lộ trình Phần 1",
        posts=(("1.1 U-Boot là gì", "bức tranh chuỗi boot"), ("1.2 Dựng lab", "U-Boot chạy trên QEMU"),
               ("1.3 Boot lần đầu", "đọc log, dùng prompt"), ("1.4 Mã nguồn", "tìm code sau một dòng log"),
               ("1.5 ARMv8", "đọc assembly khởi động"), ("1.6 Debug", "tìm vì sao nó crash"),
               ("1.7 Bài tập", "tự làm trên lab")),
        skim="đọc lướt nếu đã biết assembly ARM",
        legend=("chỉ đọc", "dùng lab", "bài tập"),
        cap="Mỗi bài dùng các bài trước nó. Bấm vào một ô để mở bài.",
    ),
}


def figures(lang, base):
    t = T[lang]
    f = Fig('part1', 770, 280, t['title'])
    W, H = 170, 60
    X = [0, 200, 400, 600]
    pos = [(X[0], 20), (X[1], 20), (X[2], 20), (X[3], 20), (X[0], 150), (X[1], 150), (X[2], 150)]
    for i, ((label, gain), (x, y)) in enumerate(zip(t['posts'], pos)):
        cls = 'mem' if i == 0 else ('note' if i == 6 else 'ub')
        f.link(base + SLUGS[i] + '/')
        f.box(x, y, W, H, cls, label, gain)
        f.end_link()
    for a, b in ((0, 1), (1, 2), (2, 3), (4, 5), (5, 6)):
        (xa, ya), (xb, _) = pos[a], pos[b]
        f.arrow(f'M{xa + W},{ya + H / 2} L{xb - 2},{ya + H / 2}')
    f.arrow(f'M{X[3] + W / 2},{20 + H} L{X[3] + W / 2},105 L{X[0] + W / 2},105 L{X[0] + W / 2},148')
    f.text(X[0], 228, t['skim'], 'ts')
    f.legend(0, 254, [('mem', t['legend'][0]), ('ub', t['legend'][1]), ('note', t['legend'][2])])
    return {'part1': f.html(caption=t['cap'])}


if __name__ == '__main__':
    for lang, (page, base) in PAGES.items():
        inject(page, figures(lang, base), prefix='1')
        print('updated', os.path.relpath(page, ROOT))
    touch_later([p for p, _ in PAGES.values()])
