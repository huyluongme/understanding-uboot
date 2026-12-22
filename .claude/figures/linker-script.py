"""Figures for section 2.3 (build-system/linker-script), English and Vietnamese.

Run from anywhere:  python3 .claude/figures/linker-script.py
It fills the <figure class="figure" data-fig="..."></figure> placeholders in both pages.

Where the facts come from (u-boot/ at v2026.10, qemu_arm, lab of 2026-12-21/22, captures in
.claude/lab/ldscript-*.txt):
- layout: script lines from build-qemu_arm/u-boot.lds (made from arch/arm/cpu/u-boot.lds). The pieces are
  sections of vectors.o, cmd/mem.o and serial_pl01x.o (`size -A`). Addresses of the output sections from
  u-boot.map / `size -A build-qemu_arm/u-boot`: .text 0, .text_rest 0x1780, .rodata 0xcda30,
  .data 0x111578, __u_boot_list 0x117b60, .bss 0x11b240. `memory display` sits in .rodata.str1.1.
  Left out: .efi_runtime (0x440), .got.plt (0x117b54), .efi_runtime_rel (0x11b128), .rel.dyn (next figure).
- run: relocaddr 0x7f6c6000 (-m 1G). Copy up to __image_copy_end = 0x11b240, .rel.dyn 0x11b240-0x13e388,
  .bss 0x11b240-0x129f0c, so 0x7f7e1240-0x7f7eff0c in RAM. The steps are relocate_code() (copy_loop, fixloop)
  in arch/arm/lib/relocate.S and CLEAR_BSS in arch/arm/lib/crt0.S. Values of the variables read with md:
  dp_last_length 0x111b6c -> 0x7f7d7b6c, dp_last_addr 0x11b78c -> 0x7f7e178c.
- list: addresses from `nm build-qemu_arm/u-boot`, markers from u-boot.map: _1 at 0x117bc0, _3 at 0x118854.
  115 entries of 28 bytes. SORT in u-boot.lds, find_cmd() in common/command.c.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib import Fig, inject, touch_later  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PAGES = {
    'en': os.path.join(ROOT, 'src/content/docs/build-system/linker-script.md'),
    'vi': os.path.join(ROOT, 'src/content/docs/vi/build-system/linker-script.md'),
}

T = {
    'en': dict(
        layout=("From three object files to one program", "not in u-boot.bin"),
        run=("From the image in flash to the running U-Boot",
             "flash", "RAM", "code, constants", "zeros at first",
             ("Copy everything in front of .rel.dyn to RAM.",
              "Correct the addresses in the copy, with the list in .rel.dyn.",
              "Clear .bss, which comes right after the copy.")),
        list=("How the linker builds the table of commands", "empty, the start", "empty, the end",
              ("find_cmd()", "compares", "name after", "name")),
    ),
    'vi': dict(
        layout=("Từ ba object file tới một chương trình", "không có trong u-boot.bin"),
        run=("Từ image trong flash tới U-Boot đang chạy",
             "flash", "RAM", "code, hằng số", "ban đầu toàn số 0",
             ("Chép mọi thứ nằm trước .rel.dyn sang RAM.",
              "Sửa các địa chỉ trong bản chép, theo danh sách ở .rel.dyn.",
              "Xóa .bss, nằm ngay sau bản chép.")),
        list=("Linker dựng bảng command như thế nào", "rỗng, chỗ bắt đầu", "rỗng, chỗ kết thúc",
              ("find_cmd()", "so từng tên", "từ trên", "xuống")),
    ),
}


def figures(L):
    out = {}

    # 1. pieces of three object files, one lane per kind, into the sections of the program
    title, not_in_bin = T[L]['layout']
    f = Fig('layout', 770, 392, title)
    CW, X_PL, X_MEM, X_IMG, IW = 180, 0, 192, 610, 160
    PH = 34                                   # height of one piece
    lanes = (46, 135, 185, 235, 285, 335)     # centre of each lane
    # containers: vectors.o alone at the top, the other two side by side
    f.rect(X_MEM, 0, CW, 72, 'mem')
    f.text(X_MEM + 12, 18, 'vectors.o', 'tb')
    for x, name in ((X_PL, 'serial_pl01x.o'), (X_MEM, 'cmd/mem.o')):
        f.rect(x, 88, CW, 274, 'mem')
        f.text(x + 12, 108, name, 'tb')
    lines = ('*(.vectors)', '*(.text*)', '*(.rodata*)', '*(.data*)', 'KEEP(*(SORT(__u_boot_list*)))', '*(.bss*)')
    pieces = ((None, '_start'),
              ('pl01x_putc()', 'do_mem_md()'),
              ('pl01x_serial_id', '"memory display"'),
              (None, 'dp_last_length'),
              ('U_BOOT_DRIVER()', 'U_BOOT_CMD()'),
              (None, 'dp_last_addr'))
    for y, line, (left, right) in zip(lanes, lines, pieces):
        if left:
            f.line(f'M{X_PL + CW - 12},{y} L{X_MEM + 12},{y}')
        f.arrow(f'M{X_MEM + CW - 12},{y} L{X_IMG - 2},{y}')
        for x, name in ((X_PL, left), (X_MEM, right)):
            if name:
                f.rect(x + 12, y - PH / 2, CW - 24, PH, 'ub')
                f.text(x + CW / 2, y + 4, name, 'code', 'middle')
        f.text((X_MEM + CW + X_IMG) / 2, y - 8, line, 'code', 'middle')
    image = (('.text', '0x0', 20, 90), ('.text_rest', '0x1780', 90, 160), ('.rodata', '0xcda30', 160, 210),
             ('.data', '0x111578', 210, 260), ('__u_boot_list', '0x117b60', 260, 310), ('.bss', '0x11b240', 310, 360))
    f.text(X_IMG + IW / 2, 13, 'u-boot', 'tb', 'middle')
    for name, addr, y0, y1 in image:
        f.rect(X_IMG, y0, IW, y1 - y0, 'note' if name == '.bss' else 'ub', r=0)
        cy = {'.text': lanes[0], '.text_rest': lanes[1]}.get(name, (y0 + y1) / 2)
        f.text(X_IMG + IW / 2, cy - 2, name, 'code', 'middle')
        f.addr(X_IMG + IW / 2, cy + 15, addr, 'middle')
    f.text(X_IMG + IW / 2, 380, not_in_bin, 'ts', 'middle')
    out['layout'] = f.html()

    # 2. flash on the left, RAM on the right
    title, flash, ram, code, zeros, steps = T[L]['run']
    f = Fig('run', 770, 330, title)
    W, XL, XR = 200, 90, 460
    ys = (24, 96, 158, 204, 300)              # borders: code | .data | list | .rel.dyn or .bss | end
    f.text(XL + W / 2, 14, flash, 'tb', 'middle')
    f.text(XR + W / 2, 14, ram, 'tb', 'middle')
    addrs = {XL: ('0x0', '0x111578', '0x117b60', '0x11b240', '0x13e388'),
             XR: ('0x7f6c6000', '0x7f7d7578', '0x7f7ddb60', '0x7f7e1240', '0x7f7eff0c')}
    bss_end = 262                             # .bss is shorter than .rel.dyn
    for x in (XL, XR):
        for k, cls in ((0, 'ub'), (1, 'ub'), (2, 'ub')):
            f.rect(x, ys[k], W, ys[k + 1] - ys[k], cls, r=0)
        f.text(x + W / 2, 57, '.text, .rodata', 'code', 'middle')
        f.text(x + W / 2, 74, code, 'ts', 'middle')
        f.text(x + W / 2, 122, '.data', 'code', 'middle')
        f.text(x + W / 2, 185, '__u_boot_list', 'code', 'middle')
        for k, y in enumerate(ys):
            if x == XR and k == 4:
                y = bss_end
            if x == XL:
                f.addr(XL - 8, y + 4, addrs[x][k], 'end')
            else:
                f.addr(XR + W + 8, y + 4, addrs[x][k])
    f.text(XL + W / 2, 142, 'dp_last_length = 0x40', 'ts mono', 'middle')
    f.text(XR + W / 2, 142, 'dp_last_length = 1', 'ts mono', 'middle')
    f.rect(XL, ys[3], W, ys[4] - ys[3], 'mem', r=0)
    f.text(XL + W / 2, 256, '.rel.dyn', 'code', 'middle')
    f.rect(XR, ys[3], W, bss_end - ys[3], 'mem', r=0)
    f.text(XR + W / 2, 228, '.bss', 'code', 'middle')
    f.text(XR + W / 2, 248, 'dp_last_addr = 0x40000010', 'ts mono', 'middle')
    f.text(XR + W / 2, bss_end + 18, zeros, 'ts', 'middle')
    mid = (XL + W + XR) / 2
    f.arrow(f'M{XL + W},{90} L{XR - 2},{90}')
    f.step(mid, 90, 1)
    f.arrow(f'M{XL + W},{252} L{mid - 40},{252} L{mid - 40},{172} L{XR - 2},{172}')
    f.step(mid + 20, 172, 2)
    f.step(XR + 18, 224, 3)
    out['run'] = f.html(steps=steps)

    # 3. entries from several files, sorted by section name into one array
    title, start, end, (fc, *how) = T[L]['list']
    f = Fig('list', 770, 372, title)
    TX, TW, RH, TY = 330, 170, 28, 26
    rows = (('cmd_1', '0x117bc0', start), ('cmd_2_base', '0x117bc0', None), ('cmd_2_bdinfo', '0x117bdc', None), None,
            ('cmd_2_md', '0x1182dc', None), None, ('cmd_2_mw', '0x1183a0', None), None,
            ('cmd_2_version', '0x1187e4', None), None, ('cmd_2_wget', '0x118838', None), ('cmd_3', '0x118854', end))
    f.text(TX + TW / 2, 14, '__u_boot_list_2_...', 'code', 'middle')
    cy = {}
    for i, row in enumerate(rows):
        y = TY + i * RH
        if row is None:
            f.rect(TX, y, TW, RH, 'mem', r=0)
            f.vdots(TX + TW / 2, y + RH / 2 + 5)
            continue
        name, addr, note = row
        cy[name] = y + RH / 2
        f.rect(TX, y, TW, RH, 'note' if note else 'ub', r=0)
        f.text(TX + TW / 2, cy[name] + 4, name, 'code', 'middle')
        f.addr(TX + TW + 10, cy[name] + 4, addr)
        if note:
            f.text(TX - 12, cy[name] + 4, note, 'ts', 'end')
    # files on the left, in the order of the table
    files = (('cmd/bdinfo.c', (('U_BOOT_CMD(bdinfo, ...)', 'cmd_2_bdinfo'),)),
             ('cmd/mem.c', (('U_BOOT_CMD(md, ...)', 'cmd_2_md'), ('U_BOOT_CMD(mw, ...)', 'cmd_2_mw'))),
             ('cmd/version.c', (('U_BOOT_CMD(version, ...)', 'cmd_2_version'),)))
    FW = 214
    for fname, entries in files:
        y0, y1 = cy[entries[0][1]] - 32, cy[entries[-1][1]] + 14
        f.rect(0, y0, FW, y1 - y0, 'mem')
        f.text(12, y0 + 17, fname, 'tb')
        for text, target in entries:
            y = cy[target]
            f.text(12, y + 4, text, 'code')
            f.arrow(f'M{FW},{y} L{TX - 2},{y}')
    # find_cmd() goes from the top down to md
    ax = TX + TW + 100
    f.line(f'M{ax},{cy["cmd_2_base"]} L{ax},{cy["cmd_2_md"]}')
    f.arrow(f'M{ax},{cy["cmd_2_md"] - 12} L{ax},{cy["cmd_2_md"]}')
    f.text(ax + 14, cy['cmd_2_base'] + 4, fc, 'code')
    for i, line in enumerate(how):
        f.text(ax + 14, cy['cmd_2_base'] + 24 + i * 17, line, 'ts')
    out['list'] = f.html()
    return out


if __name__ == '__main__':
    for lang, page in PAGES.items():
        if not os.path.exists(page):
            print('skipped (missing)', os.path.relpath(page, ROOT))
            continue
        inject(page, figures(lang))
        print('updated', os.path.relpath(page, ROOT))
    touch_later([p for p in PAGES.values() if os.path.exists(p)])
