"""Figures for section 1.2 (intro/lab-setup), English and Vietnamese.

Run from anywhere:  python3 .claude/figures/lab-setup.py
It fills the <figure class="figure" data-fig="..."></figure> placeholders in both pages.

Where the numbers come from (v2026.10 builds of 2026-12-13, captures in .claude/lab/):
- lab-setup-sandbox.txt: 116 devices with -D, 30 without.
- lab-setup-qemu-arm.txt: bdinfo relocaddr 0x7f6c6000, RAM 0x40000000-0x7fffffff,
  flash 64 MiB per bank. what-is-uboot-reset.txt (info mtree): flash0 at 0, flash1 at 0x04000000.
  configs/qemu_arm_defconfig: CUSTOM_SYS_INIT_SP_ADDR 0x40200000. .config: ENV_ADDR 0x4000000.
- lab-setup-opi.txt: spl/sunxi-spl.bin 24576 bytes (24 KiB), u-boot.img 539728,
  u-boot-sunxi-with-spl.bin 572496 (559 KiB). Padding to 0x8000 from sunxi-u-boot.dtsi.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib import Fig, inject, touch_later  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PAGES = {
    'en': os.path.join(ROOT, 'src/content/docs/intro/lab-setup.md'),
    'vi': os.path.join(ROOT, 'src/content/docs/vi/intro/lab-setup.md'),
}

T = {
    'en': dict(
        lab=("The three lab targets", "your Linux PC (the host)",
             (("sandbox", "a Linux program", "commands, driver model"),
              ("qemu_arm", "QEMU virt, 32-bit Arm", "boot flow from reset"),
              ("orangepi_pc", "QEMU orangepi-pc", "SPL, then U-Boot")),
             ("u-boot.dtb", "test devices"), ("flash", "u-boot.bin at 0"), ("SD card", "sd.img"),
             ("SPL", "in SRAM"), ("U-Boot", "Linux process"), ("U-Boot", "flash, then RAM"),
             ("U-Boot", "in DRAM"), ("GDB", "TCP port 1234"), ("starts from", "runs")),
        builds=("One source tree, three builds", ("u-boot/", "v2026.10"),
                ("configure", "build", "run"),
                (("sandbox_defconfig", "build-sandbox/", "u-boot, u-boot.dtb", "./u-boot -D",
                  "a Linux program"),
                 ("qemu_arm_defconfig", "build-qemu_arm/", "u-boot.bin, u-boot", "qemu-system-arm",
                  "-bios u-boot.bin"),
                 ("orangepi_pc_defconfig", "build-orangepi_pc/", "u-boot-sunxi-with-spl.bin",
                  "qemu-system-arm", "from sd.img"))),
        dt=("Which device tree sandbox starts with", "./build-sandbox/u-boot", "-d or -D?", "yes", "no",
            ("read the file", "-D: build-sandbox/u-boot.dtb"), ("116 devices", "the test devices"),
            ("build an almost empty tree", "in board_fdt_blob_setup()"), ("30 devices", "")),
        qmap=("qemu_arm: where U-Boot runs", "RAM, 1 GiB", ("U-Boot", "after relocation"),
              ("first stack", "below 0x40200000"), "flash bank 2", ("environment", "empty: bad CRC"),
              "flash bank 1", ("U-Boot", "u-boot.bin"), ("QEMU:", "-bios u-boot.bin"),
              ("relocation", "U-Boot copies itself")),
        qmap_steps=("QEMU loads u-boot.bin into flash at 0, where the CPU starts.",
                    "U-Boot runs from flash, with its first stack in RAM below 0x40200000.",
                    "U-Boot copies itself near the top of RAM, to 0x7f6c6000.",
                    "U-Boot carries on from RAM to the prompt."),
        sd=("Building the Orange Pi PC SD card image", "spl/sunxi-spl.bin", "u-boot.img",
            "binman", "u-boot-sunxi-with-spl.bin", "SPL", "padding", "dd … bs=1k seek=8",
            "sd.img, 64 MiB", "empty", "empty", "the BootROM looks here"),
    ),
    'vi': dict(
        lab=("Ba target của lab", "máy Linux của bạn (host)",
             (("sandbox", "một chương trình Linux", "command, driver model"),
              ("qemu_arm", "QEMU virt, Arm 32-bit", "quá trình boot từ reset"),
              ("orangepi_pc", "QEMU orangepi-pc", "SPL, rồi U-Boot")),
             ("u-boot.dtb", "các device test"), ("flash", "u-boot.bin ở 0"), ("Thẻ SD", "sd.img"),
             ("SPL", "trong SRAM"), ("U-Boot", "process Linux"), ("U-Boot", "flash, rồi RAM"),
             ("U-Boot", "trong DRAM"), ("GDB", "cổng TCP 1234"), ("bắt đầu từ", "chạy")),
        builds=("Một cây mã nguồn, ba bản build", ("u-boot/", "v2026.10"),
                ("cấu hình", "build", "chạy"),
                (("sandbox_defconfig", "build-sandbox/", "u-boot, u-boot.dtb", "./u-boot -D",
                  "một chương trình Linux"),
                 ("qemu_arm_defconfig", "build-qemu_arm/", "u-boot.bin, u-boot", "qemu-system-arm",
                  "-bios u-boot.bin"),
                 ("orangepi_pc_defconfig", "build-orangepi_pc/", "u-boot-sunxi-with-spl.bin",
                  "qemu-system-arm", "từ sd.img"))),
        dt=("Sandbox khởi động với device tree nào", "./build-sandbox/u-boot", "có -d hoặc -D?", "có",
            "không", ("đọc file", "-D: build-sandbox/u-boot.dtb"), ("116 device", "các device test"),
            ("tạo một tree gần như rỗng", "trong board_fdt_blob_setup()"), ("30 device", "")),
        qmap=("qemu_arm: U-Boot chạy ở đâu", "RAM, 1 GiB", ("U-Boot", "sau relocation"),
              ("stack đầu tiên", "dưới 0x40200000"), "flash bank 2", ("environment", "rỗng: bad CRC"),
              "flash bank 1", ("U-Boot", "u-boot.bin"), ("QEMU:", "-bios u-boot.bin"),
              ("relocation", "U-Boot tự copy mình")),
        qmap_steps=("QEMU nạp u-boot.bin vào flash ở địa chỉ 0, nơi CPU bắt đầu chạy.",
                    "U-Boot chạy từ flash, stack đầu tiên nằm trong RAM, dưới 0x40200000.",
                    "U-Boot tự copy mình lên gần đỉnh RAM, tới 0x7f6c6000.",
                    "U-Boot chạy tiếp từ RAM cho tới prompt."),
        sd=("Tạo image thẻ SD cho Orange Pi PC", "spl/sunxi-spl.bin", "u-boot.img",
            "binman", "u-boot-sunxi-with-spl.bin", "SPL", "đệm", "dd … bs=1k seek=8",
            "sd.img, 64 MiB", "trống", "trống", "BootROM tìm ở đây"),
    ),
}


def figures(L):
    t = T[L]
    out = {}

    # 1. the lab at a glance: three targets on one host, GDB on qemu_arm
    r = t['lab']
    f = Fig('lab', 770, 300, r[0])
    f.box(2, 2, 766, 292, 'note', top=r[1])
    C = [200, 340, 480, 630]; W, H = 120, 46
    R = [64, 144, 224]
    f.text(C[0] + W / 2, 50, r[11][0], 'ts', 'middle'); f.text(C[2] + W / 2, 50, r[11][1], 'ts', 'middle')
    for y, (a, b, c) in zip(R, r[2]):
        f.text(16, y + 12, a, 'tb'); f.text(16, y + 29, b, 'ts'); f.text(16, y + 45, c, 'ts')
    f.box(C[0], R[0], W, H, 'mem', *r[3]); f.box(C[2], R[0], W, H, 'ub', *r[7])
    f.arrow(f'M{C[0] + W},{R[0] + 23} L{C[2] - 2},{R[0] + 23}')
    f.box(C[0], R[1], W, H, 'mem', *r[4]); f.box(C[2], R[1], W, H, 'ub', *r[8])
    f.arrow(f'M{C[0] + W},{R[1] + 23} L{C[2] - 2},{R[1] + 23}')
    f.box(C[3], R[1], W, H, 'note', *r[10])
    f.arrow(f'M{C[3]},{R[1] + 23} L{C[2] + W + 2},{R[1] + 23}', dash=True)
    f.box(C[0], R[2], W, H, 'mem', *r[5]); f.box(C[1], R[2], W, H, 'ub', *r[6])
    f.box(C[2], R[2], W, H, 'ub', *r[9])
    f.arrow(f'M{C[0] + W},{R[2] + 23} L{C[1] - 2},{R[2] + 23}')
    f.arrow(f'M{C[1] + W},{R[2] + 23} L{C[2] - 2},{R[2] + 23}')
    out['lab'] = f.html()

    # 2. one source tree, three build directories, what runs each result
    r = t['builds']
    f = Fig('builds', 770, 270, r[0])
    f.box(0, 112, 110, 56, 'mem', *r[1])
    X = [150, 350, 580]; WW = [180, 200, 188]
    for x, w, head in zip(X, WW, r[2]):
        f.text(x + w / 2, 18, head, 'ts', 'middle')
    f.line('M110,140 L130,140'); f.line('M130,65 L130,225')
    for i, (dc, bd, files, run, how) in enumerate(r[3]):
        y = 40 + i * 80
        f.arrow(f'M130,{y + 25} L{X[0] - 2},{y + 25}')
        f.box(X[0], y, WW[0], 50, 'mem', dc, small=True)
        f.arrow(f'M{X[0] + WW[0]},{y + 25} L{X[1] - 2},{y + 25}')
        f.box(X[1], y, WW[1], 50, 'ub', bd, files)
        f.arrow(f'M{X[1] + WW[1]},{y + 25} L{X[2] - 2},{y + 25}')
        f.box(X[2], y, WW[2], 50, 'note', run, how)
    out['builds'] = f.html()

    # 3. sandbox: which device tree it starts with (a decision)
    r = t['dt']
    f = Fig('dt', 770, 190, r[0])
    f.box(0, 20, 170, 50, 'mem', r[1], small=True)
    f.arrow('M170,45 L198,45')
    f.hexagon(200, 20, 160, 50, 'mem', r[2])
    f.arrow('M360,45 L408,45'); f.text(384, 38, r[3], 'ts', 'middle')
    f.box(410, 20, 200, 50, 'ub', *r[5])
    f.arrow('M610,45 L638,45')
    f.box(640, 20, 128, 50, 'ub', *r[6])
    f.arrow('M280,70 L280,145 L408,145'); f.text(290, 110, r[4], 'ts')
    f.box(410, 120, 200, 50, 'ub', *r[7])
    f.arrow('M610,145 L638,145')
    f.box(640, 120, 128, 50, 'ub', r[8][0])
    out['dt'] = f.html()

    # 4. qemu_arm memory map: loaded into flash, runs there, copies itself near the top of RAM
    r = t['qmap']
    f = Fig('qmap', 770, 400, r[0])
    MX, MW = 330, 200
    f.box(MX, 20, MW, 220, 'mem', top=r[1])
    f.box(MX + 12, 40, MW - 24, 44, 'ub', *r[2])
    f.box(MX + 12, 176, MW - 24, 44, 'mem', *r[3])
    f.vdots(MX + MW / 2, 262)
    f.box(MX, 276, MW, 50, 'mem'); f.text(MX + 10, 290, r[4], 'ts')
    f.text(MX + MW / 2, 306, r[5][0], 'ts', 'middle'); f.text(MX + MW / 2, 320, r[5][1], 'ts', 'middle')
    f.box(MX, 330, MW, 62, 'mem'); f.text(MX + 10, 344, r[6], 'ts')
    f.box(MX + 12, 350, MW - 24, 36, 'ub', r[7][0], small=True)
    for y, a in ((28, '0x7fffffff'), (84, '0x7f6c6000'), (184, '0x40200000'), (240, '0x40000000'),
                 (326, '0x04000000'), (392, '0x00000000')):
        f.addr(MX + MW + 10, y, a)
    # 1: QEMU loads u-boot.bin into flash at 0
    f.text(20, 374, r[8][0], 't'); f.text(20, 390, r[8][1], 'ts mono')
    f.arrow(f'M150,380 L{MX + 10},380'); f.step(200, 380, 1)
    # 2: runs from flash, with its stack in RAM
    f.arrow(f'M{MX + 12},356 L300,356 L300,198 L{MX + 10},198'); f.step(300, 280, 2)
    # 3: relocation copies U-Boot near the top of RAM
    f.arrow(f'M{MX + 12},368 L250,368 L250,62 L{MX + 10},62'); f.step(250, 200, 3)
    f.text(238, 140, r[9][0], 't', 'end'); f.text(238, 157, r[9][1], 'ts', 'end')
    # 4: runs from RAM
    f.step(MX + MW - 24, 40, 4)
    out['qmap'] = f.html(steps=t['qmap_steps'])

    # 5. Orange Pi PC: SPL + u-boot.img -> one file -> written at 8 KiB of the card image
    r = t['sd']
    f = Fig('sd', 770, 300, r[0])
    B1, B2 = 230, 170           # bar starts: the file, and the card image (8 KiB earlier)
    SPLW, PADW, IMGW = 90, 60, 250
    f.box(B1, 14, SPLW + PADW, 36, 'ub', r[1], small=True)
    f.box(B1 + SPLW + PADW + 20, 14, IMGW - 20, 36, 'ub', r[2], small=True)
    f.arrow(f'M{B1 + SPLW / 2},50 L{B1 + SPLW / 2},86')
    f.arrow(f'M{B1 + SPLW + PADW + IMGW / 2 + 10},50 L{B1 + SPLW + PADW + IMGW / 2 + 10},86')
    f.text(B1 + SPLW + PADW + 6, 72, r[3], 'ts')
    f.text(B1 - 10, 106, r[4], 'ts mono', 'end')
    f.box(B1, 88, SPLW, 32, 'ub', r[5], small=True)
    f.box(B1 + SPLW, 88, PADW, 32, 'note', r[6], small=True)
    f.box(B1 + SPLW + PADW, 88, IMGW, 32, 'ub', r[2], small=True)
    for x, a in ((B1, '0'), (B1 + SPLW, '24 KiB'), (B1 + SPLW + PADW, '32 KiB'),
                 (B1 + SPLW + PADW + IMGW, '559 KiB')):
        f.addr(x, 136, a, 'middle')
    f.arrow(f'M{B1 + 150},142 L{B1 + 150},180'); f.text(B1 + 160, 166, r[7], 'ts mono')
    f.text(B2 - 10, 206, r[8], 'ts', 'end')
    f.box(B2, 188, B1 - B2, 32, 'note', r[9], small=True)
    f.box(B1, 188, SPLW, 32, 'ub', r[5], small=True)
    f.box(B1 + SPLW, 188, PADW, 32, 'note', r[6], small=True)
    f.box(B1 + SPLW + PADW, 188, IMGW, 32, 'ub', r[2], small=True)
    f.box(B1 + SPLW + PADW + IMGW, 188, 765 - (B1 + SPLW + PADW + IMGW), 32, 'note', r[10], small=True)
    for x, a in ((B2, '0'), (B1, '8 KiB'), (B1 + SPLW + PADW, '40 KiB'), (765, '64 MiB')):
        f.addr(x, 236, a, 'end' if x == 765 else 'middle')
    f.arrow(f'M{B1 + 45},282 L{B1 + 45},224')
    f.text(B1 + 55, 280, r[11], 'ts')
    out['sd'] = f.html()
    return out


if __name__ == '__main__':
    for lang, page in PAGES.items():
        inject(page, figures(lang))
        print('updated', os.path.relpath(page, ROOT))
    touch_later(PAGES.values())
