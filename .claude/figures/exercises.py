"""Figure for section 1.6 (intro/exercises), English and Vietnamese.

Run from anywhere:  python3 .claude/figures/exercises.py

Where the numbers come from (u-boot/ at v2026.10, 2026-12-19, .claude/lab/exercises-arm-env-file.txt):
- envpack: `mkenvimage -s 16 -p 0` on "a=1", "b=2" gives e7 cc 25 be 61 3d 31 00 62 3d 32 00 00 00 00 00.
  zlib crc32 of the last 12 bytes is 0xbe25cce7. The steps are env_export() in env/common.c
  (hexport_r(), then crc32() over the whole data array) and env_flash_save() in env/flash.c.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib import Fig, inject, touch_later  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PAGES = {
    'en': os.path.join(ROOT, 'src/content/docs/intro/exercises.md'),
    'vi': os.path.join(ROOT, 'src/content/docs/vi/intro/exercises.md'),
}

T = {
    'en': dict(
        title="Packing an environment of 16 bytes",
        ram="variables in RAM", data="12 bytes of data", crc="compute the CRC",
        image="the 16 bytes to save", flash="flash",
        steps=["Write the variables one after the other, each ending in a zero byte, and fill the rest with zeros.",
               "Compute the CRC of all 12 bytes. It is 0xbe25cce7.",
               "Put the CRC in front of the data, lowest byte first.",
               "Write the result to flash."]),
    'vi': dict(
        title="Đóng gói một environment 16 byte",
        ram="các biến trong RAM", data="12 byte dữ liệu", crc="tính CRC",
        image="16 byte cần lưu", flash="flash",
        steps=["Ghi các biến nối tiếp nhau, mỗi biến kết thúc bằng một byte 0, rồi điền 0 vào chỗ còn lại.",
               "Tính CRC của cả 12 byte. Kết quả là 0xbe25cce7.",
               "Đặt CRC vào trước dữ liệu, byte thấp nhất đứng trước.",
               "Ghi kết quả vào flash."]),
}

CRC = ['e7', 'cc', '25', 'be']
DATA = [('61', 'a'), ('3d', '='), ('31', '1'), ('00', ''), ('62', 'b'), ('3d', '='), ('32', '2'),
        ('00', ''), ('00', ''), ('00', ''), ('00', ''), ('00', '')]


def figures(lang):
    t = T[lang]
    f = Fig('envpack', 770, 322, t['title'])
    W, X0 = 40, 110
    XD = X0 + 4 * W          # the data cells sit in the same columns in both rows

    def cells(x, y, items, cls):
        for i, (hexa, ch) in enumerate(items):
            f.rect(x + i * W, y, W, 42, cls, r=0)
            f.text(x + i * W + W / 2, y + 18, hexa, 'ts mono', 'middle')
            if ch:
                f.text(x + i * W + W / 2, y + 35, ch, 'ts mono', 'middle')

    # variables -> data
    f.text(75, 18, t['ram'], 'ts', 'middle')
    f.rect(10, 28, 130, 42, 'mem')
    f.text(75, 45, 'a=1', 'ts mono', 'middle')
    f.text(75, 62, 'b=2', 'ts mono', 'middle')
    f.arrow(f'M140,49 L{XD - 2},49')
    f.step(205, 49, 1)
    f.text(XD, 18, t['data'], 'ts')
    cells(XD, 28, DATA, 'mem')

    # data -> CRC -> in front of the data
    f.box(X0 + 10, 112, 140, 34, 'ub', t['crc'], small=True)
    f.arrow(f'M{XD + 60},70 L{XD + 60},129 L{X0 + 152},129')
    f.step(XD + 25, 129, 2)
    f.arrow(f'M{X0 + 80},146 L{X0 + 80},196')
    f.arrow(f'M{XD + 240},70 L{XD + 240},196')
    f.step(X0 + 80, 170, 3)
    f.step(XD + 240, 129, 3)
    f.text(X0 - 10, 222, '0xbe25cce7', 'ts mono', 'end')
    cells(X0, 198, [(c, '') for c in CRC], 'ub')
    cells(XD, 198, DATA, 'mem')
    f.text(XD + 256, 180, t['image'], 'ts')

    # -> flash
    f.arrow(f'M{X0 + 320},240 L{X0 + 320},280')
    f.step(X0 + 320, 259, 4)
    f.box(X0, 282, 640, 34, 'mem', t['flash'], small=True)
    return {'envpack': f.html(steps=t['steps'])}


if __name__ == '__main__':
    for lang, page in PAGES.items():
        inject(page, figures(lang))
        print('updated', os.path.relpath(page, ROOT))
    touch_later(list(PAGES.values()))
