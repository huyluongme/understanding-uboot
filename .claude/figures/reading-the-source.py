"""Figures for section 1.4 (intro/reading-the-source), English and Vietnamese.

Run from anywhere:  python3 .claude/figures/reading-the-source.py
It fills the <figure class="figure" data-fig="..."></figure> placeholders in both pages.

Where the numbers come from (u-boot/ at v2026.10, builds of 2026-12-13, checked 2026-12-16):
- top: top-level directories from `ls u-boot/`, descriptions from doc/develop/directories.rst.
  `ls -d arch/*/` = 12, `ls configs/*_defconfig | wc -l` = 1534.
- board: configs/qemu_arm_defconfig 72 lines, configs/orangepi_pc_defconfig 16 lines;
  `grep -c '^CONFIG_.*=' build-*/.config` = 529 (qemu_arm), 563 (orangepi_pc).
  CONFIG_SYS_ARCH/SYS_CPU/SYS_SOC/SYS_VENDOR/SYS_BOARD/DEFAULT_DEVICE_TREE from both .config
  files. qemu_arm has no SYS_SOC and no machine-$(CONFIG_ARCH_QEMU) line in arch/arm/Makefile
  (arch/arm/mach-qemu/ holds only Kconfig). arch/arm/dts/qemu-arm.dts is an empty tree.
  Objects built per directory: `find build-*/arch build-*/board -name '*.o'`.
- find: `git grep -n "using default environment" -- '*.c'` -> env/common.c:393,
  `git grep -n '"memory display"'` -> cmd/mem.c:1317,
  `git grep -n "U_BOOT_DRIVER(serial_pl01x)"` -> drivers/serial/serial_pl01x.c:416.
- which: `ls drivers/serial/*.c | wc -l` = 55; `ls build-qemu_arm/drivers/serial/` has
  serial-uclass.o and serial_pl01x.o, `ls build-orangepi_pc/drivers/serial/` has serial-uclass.o
  and ns16550.o.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib import Fig, inject, touch_later  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PAGES = {
    'en': os.path.join(ROOT, 'src/content/docs/intro/reading-the-source.md'),
    'vi': os.path.join(ROOT, 'src/content/docs/vi/intro/reading-the-source.md'),
}

T = {
    'en': dict(
        top=("The top level of the source tree",
             "one of each is picked for a board",
             (("arch/", "12 CPU architectures"), ("board/", "code for a board or family"),
              ("configs/", "1534 defconfigs"),),
             "shared by every board",
             (("common/", "start-up, console, autoboot"), ("boot/", "booting an OS"),
              ("cmd/", "the commands"), ("env/", "the environment"),
              ("drivers/", "device drivers"), ("fs/, disk/", "filesystems, partitions"),
              ("net/", "the network stack"), ("lib/", "library code"),
              ("include/", "header files"), ("dts/", "device tree build, dts/upstream/")),
             "not part of u-boot.bin",
             (("doc/", "documentation"), ("test/", "tests"), ("tools/", "host programs"),
              ("scripts/", "build scripts"))),
        board=("What the two Arm builds take from the tree",
               ("qemu_arm", "orangepi_pc"),
               (("configs/qemu_arm_defconfig", "72 lines"),
                ("configs/orangepi_pc_defconfig", "16 lines")),
               "Kconfig fills in the rest",
               (("build-qemu_arm/.config", "529 settings"),
                ("build-orangepi_pc/.config", "563 settings")),
               "names the directories",
               "directories for this board",
               (("arch/arm/", "arch/arm/cpu/armv7/", None, "board/emulation/qemu-arm/",
                 "arch/arm/dts/qemu-arm.dts (empty)"),
                ("arch/arm/", "arch/arm/cpu/armv7/", "arch/arm/mach-sunxi/", "board/sunxi/",
                 "arch/arm/dts/sun8i-h3-orangepi-pc.dts")),
               "no SoC directory",
               ("shared code, the same directories for both",
                "common/  boot/  cmd/  env/  drivers/  lib/  ...")),
        find=("From what you see to the code behind it",
              ("what you see", "what you search for", "where it is"),
              ((("*** Warning - bad CRC,", "a line of the boot log"),
                ("git grep -n", '"using default environment"'),
                ("env/common.c:393", "env_set_default()")),
               (("md - memory display", "the output of help md"),
                ("git grep -n", '\'"memory display"\''),
                ("cmd/mem.c:1317", "U_BOOT_CMD(md, ...)")),
               (("serial_pl01x", "the Driver column of dm tree"),
                ("git grep -n", '"U_BOOT_DRIVER(serial_pl01x)"'),
                ("drivers/serial/serial_pl01x.c:416", "U_BOOT_DRIVER(serial_pl01x)")))),
        which=("Which serial drivers each build compiles",
               "u-boot/drivers/serial/", "52 more .c files", "built by neither board",
               "build-qemu_arm/drivers/serial/", "build-orangepi_pc/drivers/serial/",
               "compiled to"),
    ),
    'vi': dict(
        top=("Cấp trên cùng của cây mã nguồn",
             "mỗi board lấy một mục",
             (("arch/", "12 kiến trúc CPU"), ("board/", "code của board hoặc họ board"),
              ("configs/", "1534 defconfig"),),
             "mọi board dùng chung",
             (("common/", "khởi động, console, autoboot"), ("boot/", "boot OS"),
              ("cmd/", "các command"), ("env/", "environment"),
              ("drivers/", "driver thiết bị"), ("fs/, disk/", "filesystem, phân vùng"),
              ("net/", "network stack"), ("lib/", "code thư viện"),
              ("include/", "file header"), ("dts/", "build device tree, dts/upstream/")),
             "không nằm trong u-boot.bin",
             (("doc/", "tài liệu"), ("test/", "test"), ("tools/", "chương trình cho host"),
              ("scripts/", "script build"))),
        board=("Hai bản build Arm lấy gì từ cây mã nguồn",
               ("qemu_arm", "orangepi_pc"),
               (("configs/qemu_arm_defconfig", "72 dòng"),
                ("configs/orangepi_pc_defconfig", "16 dòng")),
               "Kconfig điền phần còn lại",
               (("build-qemu_arm/.config", "529 setting"),
                ("build-orangepi_pc/.config", "563 setting")),
               "chỉ ra các thư mục",
               "thư mục riêng của board này",
               (("arch/arm/", "arch/arm/cpu/armv7/", None, "board/emulation/qemu-arm/",
                 "arch/arm/dts/qemu-arm.dts (rỗng)"),
                ("arch/arm/", "arch/arm/cpu/armv7/", "arch/arm/mach-sunxi/", "board/sunxi/",
                 "arch/arm/dts/sun8i-h3-orangepi-pc.dts")),
               "không có thư mục SoC",
               ("code dùng chung, hai board dùng cùng các thư mục này",
                "common/  boot/  cmd/  env/  drivers/  lib/  ...")),
        find=("Từ thứ bạn thấy đến code đằng sau nó",
              ("thứ bạn thấy", "thứ bạn tìm", "kết quả"),
              ((("*** Warning - bad CRC,", "một dòng của boot log"),
                ("git grep -n", '"using default environment"'),
                ("env/common.c:393", "env_set_default()")),
               (("md - memory display", "output của help md"),
                ("git grep -n", '\'"memory display"\''),
                ("cmd/mem.c:1317", "U_BOOT_CMD(md, ...)")),
               (("serial_pl01x", "cột Driver của dm tree"),
                ("git grep -n", '"U_BOOT_DRIVER(serial_pl01x)"'),
                ("drivers/serial/serial_pl01x.c:416", "U_BOOT_DRIVER(serial_pl01x)")))),
        which=("Mỗi bản build biên dịch những driver serial nào",
               "u-boot/drivers/serial/", "52 file .c khác", "không board nào build",
               "build-qemu_arm/drivers/serial/", "build-orangepi_pc/drivers/serial/",
               "biên dịch thành"),
    ),
}


def dirbox(f, x, y, w, h, cls, name, sub):
    """A directory: its name in monospace, a short description under it."""
    f.rect(x, y, w, h, cls)
    f.text(x + w / 2, y + h / 2 - 2, name, 't mono', 'middle')
    f.text(x + w / 2, y + h / 2 + 14, sub, 'ts', 'middle')


def figures(L):
    t = T[L]
    out = {}

    # 1. the top level, grouped by who uses it
    title, picked_cap, picked, shared_cap, shared, out_cap, outside = t['top']
    H, G = 44, 8
    f = Fig('top', 770, 418, title)
    # picked per board: one column on the left
    f.box(10, 10, 240, 30 + len(picked) * (H + G) - G + 12, 'mem', top=picked_cap)
    for i, (n, s) in enumerate(picked):
        dirbox(f, 22, 40 + i * (H + G), 216, H, 'ub', n, s)
    # shared: two columns on the right
    f.box(265, 10, 495, 30 + 5 * (H + G) - G + 12, 'mem', top=shared_cap)
    for i, (n, s) in enumerate(shared):
        col, row = divmod(i, 5)
        dirbox(f, 277 + col * 241, 40 + row * (H + G), 229, H, 'ub', n, s)
    # outside the binary: one row at the bottom
    y0 = 10 + 30 + 5 * (H + G) - G + 12 + 16
    f.box(10, y0, 750, 30 + H + 12, 'note', top=out_cap)
    for i, (n, s) in enumerate(outside):
        dirbox(f, 22 + i * 184, y0 + 30, 172, H, 'mem', n, s)
    out['top'] = f.html()

    # 2. what one board takes from the tree: defconfig -> .config -> directories
    (title, names, defcfg, fills, dotcfg, picks, dirs_cap, dirs, nosoc, shared) = t['board']
    f = Fig('board', 770, 486, title)
    RH, RG = 28, 6
    for k, X in enumerate((10, 390)):
        W = 370
        cx = X + W / 2
        f.text(cx, 18, names[k], 'tb', 'middle')
        bx, bw = X + 25, W - 50
        f.rect(bx, 28, bw, 46, 'mem')
        f.text(cx, 49, defcfg[k][0], 'ts mono', 'middle'); f.text(cx, 65, defcfg[k][1], 'ts', 'middle')
        f.arrow(f'M{cx},74 L{cx},108'); f.text(cx + 8, 95, fills, 'ts')
        f.rect(bx, 110, bw, 46, 'mem')
        f.text(cx, 131, dotcfg[k][0], 'ts mono', 'middle'); f.text(cx, 147, dotcfg[k][1], 'ts', 'middle')
        f.arrow(f'M{cx},156 L{cx},190'); f.text(cx + 8, 177, picks, 'ts')
        ch = 30 + 5 * (RH + RG) - RG + 10
        f.box(X, 192, W, ch, 'mem', top=dirs_cap)
        for i, d in enumerate(dirs[k]):
            y = 222 + i * (RH + RG)
            if d is None:
                f.rect(X + 12, y, W - 24, RH, 'note')
                f.text(cx, y + RH / 2 + 4, nosoc, 'ts', 'middle')
            else:
                f.rect(X + 12, y, W - 24, RH, 'ub')
                f.text(cx, y + RH / 2 + 4, d, 'ts mono', 'middle')
        f.arrow(f'M{cx},{192 + ch} L{cx},{426}')
    f.rect(10, 428, 750, 50, 'ub')
    f.text(385, 449, shared[0], 't', 'middle'); f.text(385, 468, shared[1], 'ts mono', 'middle')
    out['board'] = f.html()

    # 3. three ways in: a log line, a command, a device
    title, heads, rows = t['find']
    f = Fig('find', 770, 262, title)
    COLS = ((0, 210), (250, 230), (520, 250))
    for (x, w), h in zip(COLS, heads):
        f.text(x + w / 2, 16, h, 'ts', 'middle')
    for r, cells in enumerate(rows):
        y = 28 + r * 78
        for c, ((x, w), (a, b)) in enumerate(zip(COLS, cells)):
            cls = ('mem', 'mem', 'ub')[c]
            f.rect(x, y, w, 56, cls)
            if c == 1:
                f.text(x + w / 2, y + 24, a, 'ts mono', 'middle')
                f.text(x + w / 2, y + 41, b, 'ts mono', 'middle')
            else:
                f.text(x + w / 2, y + 24, a, 'ts mono', 'middle')
                f.text(x + w / 2, y + 41, b, 'ts' if c == 0 else 'ts mono', 'middle')
            if c:
                px = COLS[c - 1][0] + COLS[c - 1][1]
                f.arrow(f'M{px},{y + 28} L{x - 2},{y + 28}')
    out['find'] = f.html()

    # 4. one source directory, two build directories
    (title, src, more, neither, qemu, opi, built) = t['which']
    f = Fig('which', 770, 318, title)
    f.box(10, 10, 250, 298, 'mem', top=src)
    srcs = (('serial_pl01x.c', 40), ('serial-uclass.c', 125), ('ns16550.c', 210))
    for n, y in srcs:
        f.rect(22, y, 226, 32, 'ub'); f.text(135, y + 21, n, 'ts mono', 'middle')
    f.rect(22, 254, 226, 44, 'note')
    f.text(135, 273, more, 'ts', 'middle'); f.text(135, 289, neither, 'ts', 'middle')
    f.box(470, 10, 290, 110, 'mem', top=qemu)
    f.box(470, 140, 290, 110, 'mem', top=opi)
    objs = (('serial_pl01x.o', 40), ('serial-uclass.o', 80), ('serial-uclass.o', 170), ('ns16550.o', 210))
    for n, y in objs:
        f.rect(482, y, 266, 32, 'ub'); f.text(615, y + 21, n, 'ts mono', 'middle')
    for (sy, ty) in ((56, 56), (141, 96), (141, 186), (226, 226)):
        f.arrow(f'M248,{sy} L480,{ty}')
    f.text(364, 30, built, 'ts', 'middle')
    out['which'] = f.html()
    return out


if __name__ == '__main__':
    for lang, page in PAGES.items():
        if not os.path.exists(page):
            print('skipped (missing)', os.path.relpath(page, ROOT))
            continue
        inject(page, figures(lang))
        print('updated', os.path.relpath(page, ROOT))
    touch_later([p for p in PAGES.values() if os.path.exists(p)])
