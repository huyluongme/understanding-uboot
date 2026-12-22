"""Figures for section 2.2 (build-system/kbuild-outputs), English and Vietnamese.

Run from anywhere:  python3 .claude/figures/kbuild-outputs.py
It fills the <figure class="figure" data-fig="..."></figure> placeholders in both pages.

Where the facts come from (u-boot/ at v2026.10, lab of 2026-12-21, captures in .claude/lab/kbuild-*.txt):
- descend: Makefile libs-y (L1090-L1124, drivers/ at L1101), drivers/Makefile L37, drivers/serial/Makefile L12.
  The AR and LD lines are from `touch drivers/serial/serial_pl01x.c` and a rebuild of qemu_arm
  (kbuild-qemu-touch.txt). The link command is in build-qemu_arm/.u-boot.cmd.
- gc: qemu_arm. `nm cmd/bdinfo.o` has six functions, `u-boot.map` lists three of them under "Discarded input
  sections" (kbuild-link-parts.txt). `ar t cmd/built-in.a` has 61 members.
- elf: `readelf -S -W build-qemu_arm/u-boot`: the LOAD part is 0x13e388 = 1,303,432 bytes, the .debug_* sections
  6,840,900, .symtab + .strtab 310,804 (kbuild-link-parts.txt). The first bytes are 7f 45 4c 46 (".ELF").
- outputs: sizes from `wc -c` / `ls -l` (kbuild-outputs.txt). qemu_arm has OF_OMIT_DTB=y, so u-boot.bin is a COPY
  of u-boot-nodtb.bin (Makefile L1509-L1522, cmp: identical). orangepi_pc has OF_SEPARATE: CAT u-boot-dtb.bin = nodtb + u-boot.dtb, then
  COPY u-boot.bin (Makefile L1505-L1521, build log kbuild-opi-build.txt).
- pipeline: orangepi_pc build log (LD spl/u-boot-spl ... MKIMAGE spl/sunxi-spl.bin, MKIMAGE u-boot.img,
  BINMAN .binman_stamp). Offsets from build-orangepi_pc/u-boot-sunxi-with-spl.map: blob 0..0x8000,
  u-boot-img 0x8000..0x8bc50. sunxi-spl.bin is 24,576 = 0x6000 bytes, the rest up to 0x8000 is 0xff
  (pad-byte in arch/arm/dts/sunxi-u-boot.dtsi).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib import Fig, inject, touch_later  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PAGES = {
    'en': os.path.join(ROOT, 'src/content/docs/build-system/kbuild-outputs.md'),
    'vi': os.path.join(ROOT, 'src/content/docs/vi/build-system/kbuild-outputs.md'),
}

T = {
    'en': dict(
        descend=("From the top-level Makefile to one file, and back up to u-boot",
                 ("goes into drivers/", "goes into serial/", "names the file"),
                 "with the other archives", "the source file"),
        gc=("What the linker does with cmd/bdinfo.o",
            "61 object files", ("takes every file", "used", "not used"), "thrown out"),
        elf=("The ELF file of qemu_arm, and the part that OBJCOPY takes",
             ("header", "code and data", "debug information", "symbols"), "bytes",
             "only for tools on your PC", "begins with the first instruction of U-Boot"),
        outputs=("From the ELF file to u-boot.bin",
                 ("ELF", "bytes"), "QEMU gives the device tree", "the board's device tree"),
        pipeline=("The Orange Pi PC build, from two passes to one image",
                  (("SPL pass", "files in spl/"), ("U-Boot proper pass", "files at the top")),
                  ("LD, OBJCOPY", "LD, OBJCOPY, CAT"),
                  (("mkimage: eGON header,", "read by the BootROM"), ("mkimage: 64-byte header,", "read by SPL")),
                  "binman", "bytes", "u-boot-sunxi-with-spl.bin, 572,496 bytes", "0xff"),
    ),
    'vi': dict(
        descend=("Từ Makefile ở gốc tới một file, rồi ngược lên u-boot",
                 ("vào drivers/", "vào serial/", "chỉ ra file"),
                 "cùng các archive khác", "file nguồn"),
        gc=("Linker làm gì với cmd/bdinfo.o",
            "61 object file", ("lấy mọi file", "có dùng", "không ai dùng"), "bị bỏ"),
        elf=("File ELF của qemu_arm và phần mà OBJCOPY lấy ra",
             ("header", "code và dữ liệu", "thông tin debug", "symbol"), "byte",
             "chỉ dành cho công cụ trên PC", "bắt đầu bằng lệnh đầu tiên của U-Boot"),
        outputs=("Từ file ELF tới u-boot.bin",
                 ("ELF", "byte"), "QEMU đưa device tree", "device tree của board"),
        pipeline=("Bản build Orange Pi PC, từ hai lượt build tới một image",
                  (("lượt build SPL", "file trong spl/"), ("lượt build U-Boot proper", "file ở thư mục gốc")),
                  ("LD, OBJCOPY", "LD, OBJCOPY, CAT"),
                  (("mkimage: header eGON,", "BootROM đọc"), ("mkimage: header 64 byte,", "SPL đọc")),
                  "binman", "byte", "u-boot-sunxi-with-spl.bin, 572.496 byte", "0xff"),
    ),
}


def num(n, lang):
    """1303432 -> 1,303,432 (EN) or 1.303.432 (VI)."""
    s = f'{n:,}'
    return s.replace(',', '.') if lang == 'vi' else s


def figures(L):
    out = {}

    # 1. down the Makefiles on the left, back up the archives on the right
    title, acts, others, src = T[L]['descend']
    f = Fig('descend', 770, 352, title)
    LX, LW, RX, RW, H = 0, 430, 520, 250, 56
    rows = (0, 96, 192)
    mk = (('Makefile', 'libs-y += drivers/'),
          ('drivers/Makefile', 'obj-$(CONFIG_$(PHASE_)SERIAL) += serial/'),
          ('drivers/serial/Makefile', 'obj-$(CONFIG_PL01X_SERIAL) += serial_pl01x.o'))
    for y, (name, code) in zip(rows, mk):
        f.rect(LX, y, LW, H, 'mem')
        f.text(LX + 14, y + 22, name, 'tb')
        f.text(LX + 14, y + 44, code, 'code')
    for k in range(2):
        y0, y1 = rows[k] + H, rows[k + 1]
        f.arrow(f'M{LX + 60},{y0} L{LX + 60},{y1 - 2}')
        f.text(LX + 72, (y0 + y1) / 2 + 4, acts[k], 'ts')
    BY = 296
    f.arrow(f'M{LX + 60},{rows[2] + H} L{LX + 60},{BY - 2}')
    f.text(LX + 72, (rows[2] + H + BY) / 2 + 4, acts[2], 'ts')
    f.box(LX, BY, LW, 50, 'mem', 'drivers/serial/serial_pl01x.c', src)
    f.arrow(f'M{LX + LW},{BY + 25} L{RX - 2},{BY + 25}')
    f.text((LX + LW + RX) / 2, BY + 18, 'CC', 'tb', 'middle')
    right = ((BY, 'drivers/serial/serial_pl01x.o', None),
             (rows[2], 'drivers/serial/built-in.a', None),
             (rows[1], 'drivers/built-in.a', None),
             (rows[0], 'u-boot', others))
    hs = (50, H, H, H)
    for (y, name, sub), h in zip(right, hs):
        f.box(RX, y, RW, h, 'ub', name, sub)
    tags = ('AR', 'AR', 'LD')
    for k in range(3):
        y0 = right[k][0]
        y1 = right[k + 1][0] + hs[k + 1]
        cx = RX + RW / 2
        f.arrow(f'M{cx},{y0} L{cx},{y1 + 2}')
        f.text(cx + 10, (y0 + y1) / 2 + 5, tags[k], 'tb')
    out['descend'] = f.html()

    # 2. --whole-archive takes every object file, --gc-sections throws out the unused functions
    title, count, (take, used, unused), gone = T[L]['gc']
    f = Fig('gc', 770, 278, title)
    X1, W1, X2, W2, X3, W3, Y = 0, 140, 264, 190, 580, 190, 26
    kept = ('do_bdinfo()', 'bdinfo_print_num_l()', 'bdinfo_print_num_ll()')
    dropped = ('bdinfo_print_size()', 'bdinfo_print_str()', 'bdinfo_print_mhz()')

    def names(x, y, w, items, cls):
        for k, n in enumerate(items):
            f.rect(x + 8, y + 30 * k, w - 16, 28, cls)
            f.text(x + w / 2, y + 30 * k + 18, n, 'code', 'middle')

    f.text(X1, 14, 'cmd/built-in.a', 'tb')
    f.rect(X1, Y, W1, 202, 'mem')
    names(X1, Y + 10, W1, ('boot.o',), 'mem')
    f.vdots(X1 + W1 / 2, Y + 64)
    names(X1, Y + 87, W1, ('bdinfo.o',), 'ub')
    f.vdots(X1 + W1 / 2, Y + 141)
    f.text(X1 + W1 / 2, Y + 186, count, 'ts', 'middle')
    mid = Y + 101
    f.arrow(f'M{X1 + W1},{mid} L{X2 - 2},{mid}')
    f.text((X1 + W1 + X2) / 2 - 4, mid - 10, '--whole-archive', 'code', 'middle')
    f.text((X1 + W1 + X2) / 2 - 4, mid + 18, take, 'ts', 'middle')

    f.text(X2, 14, 'cmd/bdinfo.o', 'tb')
    f.rect(X2, Y, W2, 202, 'mem')
    names(X2, Y + 7, W2, kept, 'ub')
    names(X2, Y + 107, W2, dropped, 'note')

    f.text(X3, 14, 'u-boot', 'tb')
    f.rect(X3, Y, W3, 102, 'mem')
    names(X3, Y + 7, W3, kept, 'ub')
    f.text(X3, 164, gone, 'tb')
    f.rect(X3, 174, W3, 102, 'note')
    names(X3, 181, W3, dropped, 'note')
    yk, yd, y3 = Y + 51, Y + 151, 225
    xm = (X2 + W2 + X3) / 2
    f.arrow(f'M{X2 + W2},{yk} L{X3 - 2},{yk}')
    f.text(xm - 4, yk - 10, '--gc-sections', 'code', 'middle')
    f.text(xm - 4, yk + 18, used, 'ts', 'middle')
    f.arrow(f'M{X2 + W2},{yd} L{xm},{yd} L{xm},{y3} L{X3 - 2},{y3}', dash=True)
    f.text(xm - 4, yd - 8, unused, 'ts', 'middle')
    out['gc'] = f.html()

    # 3. what is in the ELF file, and what OBJCOPY takes out of it
    title, (head, code, debug, syms), unit, pc_only, begins = T[L]['elf']
    f = Fig('elf', 770, 212, title)
    X0, Y, H, Y2 = 60, 26, 56, 150
    f.text(X0, 14, f'u-boot, {num(8582640, L)} {unit}', 'tb')
    x = X0
    for w, cls, lab, sub in ((66, 'mem', head, '.ELF'), (150, 'ub', code, f'{num(1303432, L)} {unit}'),
                             (384, 'mem', debug, f'{num(6840900, L)} {unit}'),
                             (110, 'mem', syms, f'{num(310804, L)} {unit}')):
        f.box(x, Y, w, H, cls, lab, sub)
        x += w
    XC, WC = X0 + 66, 150
    f.text(XC + WC + 247, Y + H + 20, pc_only, 'ts', 'middle')
    f.arrow(f'M{XC + WC / 2},{Y + H} L{XC + WC / 2},{Y2 - 2}')
    f.text(XC + WC / 2 + 10, (Y + H + Y2) / 2 + 5, 'OBJCOPY', 'tb')
    f.box(XC, Y2, WC, H, 'ub', code, f'{num(1303432, L)} {unit}')
    f.text(XC + WC + 14, Y2 + 24, 'u-boot-nodtb.bin', 'tb')
    f.text(XC + WC + 14, Y2 + 42, begins, 'ts')
    for x, y, dash in ((0, Y + H / 2, True), (66, Y2 + H / 2, False)):
        f.text(x, y + 5, 'CPU', 'tb')
        f.arrow(f'M{x + 32},{y} L{x + 58},{y}', dash=dash)
    out['elf'] = f.html()

    # 4. ELF -> binary -> u-boot.bin, one row per build
    title, (elf, unit), qemu_dt, board_dt = T[L]['outputs']
    f = Fig('outputs', 770, 300, title)
    W, H, GAP = 196, 50, 91
    xs = [0, W + GAP, 2 * (W + GAP)]
    data = (('qemu_arm', 26, (8582640, 1303432, 1303432), ('OBJCOPY', 'COPY'), None),
            ('Orange Pi PC', 150, (5701956, 509360, 539664), ('OBJCOPY', 'CAT, COPY'), 30304))
    for name, y, sizes, tags, dtb in data:
        f.text(0, y - 8, name, 'tb')
        labels = (('u-boot', f'{elf}, {num(sizes[0], L)} {unit}'),
                  ('u-boot-nodtb.bin', f'{num(sizes[1], L)} {unit}'),
                  ('u-boot.bin', f'{num(sizes[2], L)} {unit}'))
        for i, (x, (lab, sub)) in enumerate(zip(xs, labels)):
            f.box(x, y, W, H, 'mem' if i == 0 else 'ub', lab, sub)
            if i:
                f.arrow(f'M{x - GAP},{y + H / 2} L{x - 2},{y + H / 2}')
                f.text(x - GAP / 2, y + H / 2 - 8, tags[i - 1], 'ts', 'middle')
        if dtb is None:
            f.text(xs[2] + W / 2, y + H + 22, qemu_dt, 'ts', 'middle')
        else:
            jx = xs[2] - GAP / 2
            f.box(xs[1] + 40, y + H + 30, W, 44, 'ub', 'u-boot.dtb', f'{num(dtb, L)} {unit}')
            f.line(f'M{xs[1] + 40 + W},{y + H + 52} L{jx},{y + H + 52}')
            f.arrow(f'M{jx},{y + H + 52} L{jx},{y + H / 2 + 4}')
            f.text(xs[1] + 40 + W / 2, y + H + 92, board_dt, 'ts', 'middle')
    out['outputs'] = f.html()

    # 5. two passes, two headers, one image
    title, passes, links, mks, binman, unit, image, pad = T[L]['pipeline']
    f = Fig('pipeline', 770, 392, title)
    cols = (40, 410)
    W, H = 320, 48
    files = ((('spl/u-boot-spl.bin', 18920), ('spl/sunxi-spl.bin', 24576)),
             (('u-boot.bin', 539664), ('u-boot.img', 539728)))
    for i, x in enumerate(cols):
        cx = x + W / 2
        f.box(x, 0, W, H, 'mem', *passes[i])
        f.arrow(f'M{cx},{H} L{cx},{86}')
        f.text(cx + 10, 72, links[i], 'ts')
        (b, bs), (img, imgs) = files[i]
        f.box(x, 88, W, H, 'ub', b, f'{num(bs, L)} {unit}')
        f.arrow(f'M{cx},{136} L{cx},{186}')
        f.text(cx + 10, 156, mks[i][0], 'ts')
        f.text(cx + 10, 172, mks[i][1], 'ts')
        f.box(x, 188, W, H, 'ub', img, f'{num(imgs, L)} {unit}')
    # the image: offsets from u-boot-sunxi-with-spl.map
    BY, BH = 300, 40
    X0, X1, X2, X3 = 40, 250, 330, 730
    f.box(X0, BY, X1 - X0, BH, 'ub', 'sunxi-spl.bin')
    f.box(X1, BY, X2 - X1, BH, 'note', pad)
    f.box(X2, BY, X3 - X2, BH, 'ub', 'u-boot.img')
    for x, a in ((X0, '0'), (X1, '0x6000'), (X2, '0x8000'), (X3, '0x8bc50')):
        f.addr(x, BY + BH + 16, a, 'middle')
    f.text((X0 + X3) / 2, BY + BH + 42, image, 'tb', 'middle')
    c0, c1 = cols[0] + W / 2, cols[1] + W / 2
    f.arrow(f'M{c0},{236} L{c0},{BY - 2}')
    f.line(f'M{c1},{236} L{c1},{266} L{(X2 + X3) / 2},{266}')
    f.arrow(f'M{(X2 + X3) / 2},{266} L{(X2 + X3) / 2},{BY - 2}')
    f.text(c0 + 10, 272, binman, 'tb')
    out['pipeline'] = f.html()
    return out


if __name__ == '__main__':
    for lang, page in PAGES.items():
        if not os.path.exists(page):
            print('skipped (missing)', os.path.relpath(page, ROOT))
            continue
        inject(page, figures(lang))
        print('updated', os.path.relpath(page, ROOT))
    touch_later([p for p in PAGES.values() if os.path.exists(p)])
