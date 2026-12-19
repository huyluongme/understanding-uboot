"""Figures for section 1.5 (intro/debug-toolkit), English and Vietnamese.

Run from anywhere:  python3 .claude/figures/debug-toolkit.py
It fills the <figure class="figure" data-fig="..."></figure> placeholders in both pages.

Where the numbers come from (u-boot/ at v2026.10, qemu_arm, -m 1G, captured 2026-12-19 in
.claude/lab/debug-arm-*.txt):
- lookup: `md.l 0x80000000 1` report (debug-arm-abort.txt): pc 7f75b8b4, reloc pc 000958b4,
  reloc off 0x7f6c6000. addr2line 0x958b4 -> hexdump_line, lib/display_options.c:187.
- symbols: board_init_r at 0x2b150 in the ELF (lab-setup-gdb-reloc.txt) and 0x7f6f1150 after
  add-symbol-file -o 0x7f6c6000 (debug-arm-reload.txt).
- when: order of the steps from GDB breakpoints on debug_uart_init, serial_init, relocate_code,
  board_init_r, interrupt_init (debug-arm-reload.txt, README notes for 1.5). Log lines:
  banner and DRAM: before relocation, interrupt_init() after "Err:" and before "No USB
  controllers found" (serial output while GDB was stopped in interrupt_init). No report before
  interrupt_init(): IRQ_STACK_START_IN still holds 0x0badc0de, data_abort is hit again and again
  (debug-arm-early-crash.txt, tried before and after relocation).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib import Fig, inject, touch_later  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PAGES = {
    'en': os.path.join(ROOT, 'src/content/docs/intro/debug-toolkit.md'),
    'vi': os.path.join(ROOT, 'src/content/docs/vi/intro/debug-toolkit.md'),
}

T = {
    'en': dict(
        lookup=("From the address in the report to a line of code",
                ("0x7f75b8b4", "pc, in the copy in RAM"),
                ("minus", "reloc off"),
                ("0x000958b4", "reloc pc, in the ELF file"),
                "addr2line",
                ("display_options.c:187", "hexdump_line()")),
        symbols=("GDB's address for board_init_r() before and after the reload",
                 ("addresses from the ELF file", "addresses plus reloc off"),
                 "GDB", "breakpoint at",
                 ("never hits", "hits"),
                 "RAM, U-Boot's copy", "flash, u-boot.bin", "running"),
        when=("What works at which point of the boot",
              (("reset", ""), ("debug UART", "starts"), ("serial driver", "starts"),
               ("relocation", ""), ("interrupt_init()", ""), ("prompt", "")),
              ("boot log", "printf()", "crash report", "GDB", "QEMU -d int"),
              ("banner, DRAM:", "using memory ... Err:", "No USB, Net:", "=>"),
              ("debug UART", "serial driver"),
              ("no report, U-Boot goes silent", "report on the screen"),
              ("addresses from the ELF file", "addresses plus reloc off"),
              "every exception"),
    ),
    'vi': dict(
        lookup=("Từ địa chỉ trong báo cáo tới một dòng code",
                ("0x7f75b8b4", "pc, trong bản copy ở RAM"),
                ("trừ", "reloc off"),
                ("0x000958b4", "reloc pc, trong file ELF"),
                "addr2line",
                ("display_options.c:187", "hexdump_line()")),
        symbols=("Địa chỉ của board_init_r() trong GDB trước và sau khi nạp lại",
                 ("địa chỉ lấy từ file ELF", "địa chỉ cộng thêm reloc off"),
                 "GDB", "breakpoint ở",
                 ("không bao giờ dừng", "dừng"),
                 "RAM, bản copy", "flash, u-boot.bin", "đang chạy"),
        when=("Công cụ nào dùng được ở thời điểm nào khi boot",
              (("reset", ""), ("debug UART", "bắt đầu"), ("driver serial", "bắt đầu"),
               ("relocation", ""), ("interrupt_init()", ""), ("prompt", "")),
              ("boot log", "printf()", "báo cáo crash", "GDB", "QEMU -d int"),
              ("banner, DRAM:", "using memory ... Err:", "No USB, Net:", "=>"),
              ("debug UART", "driver serial"),
              ("không có báo cáo, U-Boot im lặng", "báo cáo trên màn hình"),
              ("địa chỉ lấy từ file ELF", "địa chỉ cộng thêm reloc off"),
              "mọi exception"),
    ),
}


def figures(lang):
    t = T[lang]
    out = {}

    # 1. run-time address -> ELF address -> source line
    title, a, op, b, tool, c = t['lookup']
    f = Fig('lookup', 770, 76, title)
    X, W = (0, 290, 570), (190, 190, 200)
    for x, w, cls, (main, sub) in zip(X, W, ('mem', 'mem', 'ub'), (a, b, c)):
        f.rect(x, 12, w, 52, cls)
        f.text(x + w / 2, 34, main, 'ts mono', 'middle')
        f.text(x + w / 2, 52, sub, 'ts mono' if cls == 'ub' else 'ts', 'middle')
    f.arrow('M190,38 L288,38'); f.arrow('M480,38 L568,38')
    f.text(239, 30, op[0], 'ts', 'middle'); f.text(239, 55, op[1], 'ts', 'middle')
    f.text(524, 30, tool, 'ts', 'middle')
    out['lookup'] = f.html()

    # 2. the breakpoint address before and after add-symbol-file -o
    title, heads, gdb, bp, res, ram, flash, running = t['symbols']
    f = Fig('symbols', 770, 260, title)
    for i, (px, addr) in enumerate(((0, '0x2b150'), (395, '0x7f6f1150'))):
        f.rect(px, 4, 375, 250, 'note')
        f.text(px + 187.5, 24, heads[i], 'tb', 'middle')
        # GDB
        f.rect(px + 12, 100, 130, 74, 'mem')
        f.text(px + 77, 120, gdb, 'tb', 'middle')
        f.text(px + 77, 140, bp, 'ts', 'middle')
        f.text(px + 77, 158, addr, 'ts mono', 'middle')
        # memory: RAM above, flash below
        mx = px + 200
        f.box(mx, 38, 163, 100, 'mem', top=ram)
        f.rect(mx + 10, 62, 143, 66, 'run')
        f.text(mx + 81.5, 80, 'board_init_r()', 'ts mono', 'middle')
        f.text(mx + 81.5, 98, '0x7f6f1150', 'ts mono', 'middle')
        f.text(mx + 81.5, 117, running, 'ta', 'middle')
        f.box(mx, 152, 163, 90, 'mem', top=flash)
        f.rect(mx + 10, 176, 143, 56, 'ub')
        f.text(mx + 81.5, 198, 'board_init_r()', 'ts mono', 'middle')
        f.text(mx + 81.5, 217, '0x2b150', 'ts mono', 'middle')
        if i == 0:
            f.arrow(f'M{px + 142},150 L{px + 172},150 L{px + 172},204 L{mx + 8},204')
        else:
            f.arrow(f'M{px + 142},124 L{px + 172},124 L{px + 172},95 L{mx + 8},95')
        f.text(px + 77, 196, res[i], 'tb', 'middle')
    out['symbols'] = f.html()

    # 3. timeline: which tool works when
    title, events, rows, log, pr, rep, gd, exc = t['when']
    f = Fig('when', 770, 300, title)
    EX = (118, 212, 322, 440, 590, 716)
    END = 768
    for x, (l1, l2) in zip(EX, events):
        anchor = 'start' if x == EX[0] else 'middle'
        f.text(x, 16 if l2 else 31, l1, 'ts', anchor)
        if l2:
            f.text(x, 31, l2, 'ts', anchor)
        f.line(f'M{x},44 L{x},290', dash=True)
    f.arrow(f'M{EX[0]},44 L{END},44')
    for x in EX:
        f.dot(x, 44)
    Y = [60 + i * 47 for i in range(5)]
    for y, name in zip(Y, rows):
        f.text(0, y + 22, name, 't')

    def bar(row, x0, x1, cls, label):
        x1 = END if x1 is None else x1
        f.o.append(f'<rect x="{x0:g}" y="{Y[row]:g}" width="{x1 - x0:g}" height="34" rx="4" class="cover"/>')
        f.rect(x0, Y[row], x1 - x0, 34, cls)
        f.text((x0 + x1) / 2, Y[row] + 21, label, 'ts', 'middle')

    bar(0, EX[2], EX[3], 'mem', log[0]); bar(0, EX[3], EX[4], 'mem', log[1])
    bar(0, EX[4], EX[5], 'mem', log[2]); bar(0, EX[5], None, 'mem', log[3])
    bar(1, EX[1], EX[2], 'ub', pr[0]); bar(1, EX[2], None, 'ub', pr[1])
    bar(2, EX[0], EX[4], 'note', rep[0]); bar(2, EX[4], None, 'ub', rep[1])
    bar(3, EX[0], EX[3], 'ub', gd[0]); bar(3, EX[3], None, 'ub', gd[1])
    bar(4, EX[0], None, 'ub', exc)
    out['when'] = f.html()
    return out


if __name__ == '__main__':
    for lang, page in PAGES.items():
        if not os.path.exists(page):
            print('skipped (missing)', os.path.relpath(page, ROOT))
            continue
        inject(page, figures(lang))
        print('updated', os.path.relpath(page, ROOT))
    touch_later([p for p in PAGES.values() if os.path.exists(p)])
