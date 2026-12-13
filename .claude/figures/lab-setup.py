"""Figures for post 1.2 (intro/lab-setup), English and Vietnamese.

Run from anywhere:  python3 .claude/figures/lab-setup.py
It fills the <figure class="figure" data-fig="..."></figure> placeholders in both pages.
Numbers come from the v2026.10 builds and the lab captures in .claude/lab/:
qemu-bdinfo.txt, gdb-post.txt, first-boot.txt (flinfo), what-is-uboot-reset.txt (info mtree),
lab-setup-sandbox-dt.txt, and the file sizes in u-boot/build-orangepi_pc/.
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
             (("sandbox", "a Linux program", "driver model, commands"),
              ("qemu_arm64", "QEMU virt, Cortex-A57", "boot flow from reset"),
              ("orangepi_pc", "QEMU orangepi-pc, H3", "SPL and DRAM setup")),
             ("u-boot.dtb", "test devices"), ("flash", "u-boot.bin at 0"), ("SD card", "sd.img"),
             ("SPL", "in SRAM"), ("U-Boot", "Linux process"), ("U-Boot", "flash, then RAM"),
             ("U-Boot", "in DRAM"), ("GDB", "TCP port 1234"), ("starts from", "runs")),
        lab_cap="Each U-Boot prints to your terminal. GDB attaches to qemu_arm64.",
        builds=("One source tree, three build directories", ("u-boot/", "v2026.10"),
                ("configure", "build", "run"),
                (("sandbox_defconfig", "build-sandbox/", "u-boot, u-boot.dtb", "./u-boot -D", "a Linux program"),
                 ("qemu_arm64_defconfig", "build-qemu_arm64/", "u-boot.bin, u-boot", "qemu-system-aarch64",
                  "-bios u-boot.bin"),
                 ("orangepi_pc_defconfig", "build-orangepi_pc/", "u-boot-sunxi-with-spl.bin", "qemu-system-arm",
                  "from sd.img"))),
        builds_cap="Each directory holds its own .config and build output, so the three builds never mix.",
        dt=("Which device tree sandbox starts with", "./build-sandbox/u-boot", "-d or -D?", "Yes", "No",
            ("read the file", "-D: build-sandbox/u-boot.dtb"), ("116 devices", "the test devices"),
            ("make a nearly empty tree", "only a /binman node"), ("30 devices", "")),
        dt_cap="From arch/sandbox/cpu/start.c and board_fdt_blob_setup() in arch/sandbox/cpu/cpu.c. "
               "Device counts from the lab run with u-boot.dtb.",
        qmap=("qemu_arm64: where U-Boot runs", "RAM (-m 1G)", ("U-Boot", "after relocation"),
              ("early stack, gd", "below 0x40200000"), "flash bank 2", ("environment", "empty: bad CRC"),
              "flash bank 1", ("U-Boot", "u-boot.bin"), ("QEMU:", "-bios u-boot.bin"),
              ("relocate_code", "copies U-Boot"), "not to scale"),
        qmap_steps=("QEMU loads u-boot.bin into flash at 0, where the CPU starts.",
                    "U-Boot runs from flash. Its first stack and gd are in RAM, below 0x40200000.",
                    "relocate_code copies U-Boot to the top of RAM, 0x7f48f000.",
                    "U-Boot continues from RAM to the prompt."),
        qmap_cap="Addresses from QEMU's memory map, bdinfo and GDB in the lab. Not to scale.",
        sd=("Building and writing the Orange Pi PC SD image", "spl/sunxi-spl.bin", "u-boot.img",
            "binman", "u-boot-sunxi-with-spl.bin", "SPL", "padding", "dd … bs=1k seek=8",
            "sd.img, 64 MiB", "empty", "empty", "the BootROM looks here"),
        sd_cap="Binman pads SPL to 32 KiB (sunxi-u-boot.dtsi), so u-boot.img lands at 40 KiB of the card. "
               "Sizes from the v2026.10 build. Not to scale.",
        gdb=("GDB symbols before and after relocation",
             (("board_init_f", ("breakpoint 0x31180", "runs from flash")),
              ("relocate_code", ("breakpoint 0x33b4", "x0 = 0x7f48f000")),
              ("reload symbols", ("add-symbol-file", "-o 0x7f48f000")),
              ("board_init_r", ("breakpoint 0x7f4c0768", "= 0x31768 + 0x7f48f000"))),
             "symbols from the ELF match", "moved: old symbols wrong", "shifted symbols match",
             ("U-Boot stopped at a breakpoint", "typed in GDB")),
        gdb_cap="The session in this section, on qemu_arm64. 0x7f48f000 is reloc off.",
    ),
    'vi': dict(
        lab=("Ba target của lab", "máy Linux của bạn (host)",
             (("sandbox", "một chương trình Linux", "driver model, command"),
              ("qemu_arm64", "QEMU virt, Cortex-A57", "quy trình boot từ reset"),
              ("orangepi_pc", "QEMU orangepi-pc, H3", "SPL và khởi tạo DRAM")),
             ("u-boot.dtb", "các device test"), ("flash", "u-boot.bin ở 0"), ("Thẻ SD", "sd.img"),
             ("SPL", "trong SRAM"), ("U-Boot", "process Linux"), ("U-Boot", "flash, rồi RAM"),
             ("U-Boot", "trong DRAM"), ("GDB", "cổng TCP 1234"), ("bắt đầu từ", "chạy")),
        lab_cap="Mỗi bản U-Boot in ra terminal của bạn. GDB gắn vào qemu_arm64.",
        builds=("Một cây mã nguồn, ba thư mục build", ("u-boot/", "v2026.10"),
                ("cấu hình", "build", "chạy"),
                (("sandbox_defconfig", "build-sandbox/", "u-boot, u-boot.dtb", "./u-boot -D",
                  "một chương trình Linux"),
                 ("qemu_arm64_defconfig", "build-qemu_arm64/", "u-boot.bin, u-boot", "qemu-system-aarch64",
                  "-bios u-boot.bin"),
                 ("orangepi_pc_defconfig", "build-orangepi_pc/", "u-boot-sunxi-with-spl.bin", "qemu-system-arm",
                  "từ sd.img"))),
        builds_cap="Mỗi thư mục giữ .config và kết quả build riêng, nên ba bản build không bao giờ lẫn vào nhau.",
        dt=("Sandbox khởi động với device tree nào", "./build-sandbox/u-boot", "có -d hoặc -D?", "Có", "Không",
            ("đọc file", "-D: build-sandbox/u-boot.dtb"), ("116 device", "các device test"),
            ("tạo một tree gần như rỗng", "chỉ có node /binman"), ("30 device", "")),
        dt_cap="Theo arch/sandbox/cpu/start.c và board_fdt_blob_setup() trong arch/sandbox/cpu/cpu.c. "
               "Số device lấy từ lần chạy lab với u-boot.dtb.",
        qmap=("qemu_arm64: U-Boot chạy ở đâu", "RAM (-m 1G)", ("U-Boot", "sau relocation"),
              ("stack đầu tiên, gd", "dưới 0x40200000"), "flash bank 2", ("environment", "rỗng: bad CRC"),
              "flash bank 1", ("U-Boot", "u-boot.bin"), ("QEMU:", "-bios u-boot.bin"),
              ("relocate_code", "copy U-Boot"), "không theo tỉ lệ"),
        qmap_steps=("QEMU nạp u-boot.bin vào flash ở địa chỉ 0, nơi CPU bắt đầu chạy.",
                    "U-Boot chạy từ flash. Stack đầu tiên và gd nằm trong RAM, dưới 0x40200000.",
                    "relocate_code copy U-Boot lên đỉnh RAM, 0x7f48f000.",
                    "U-Boot chạy tiếp từ RAM cho tới prompt."),
        qmap_cap="Địa chỉ lấy từ memory map của QEMU, bdinfo và GDB trong lab. Hình không theo tỉ lệ.",
        sd=("Build và ghi image thẻ SD cho Orange Pi PC", "spl/sunxi-spl.bin", "u-boot.img",
            "binman", "u-boot-sunxi-with-spl.bin", "SPL", "đệm", "dd … bs=1k seek=8",
            "sd.img, 64 MiB", "trống", "trống", "BootROM tìm ở đây"),
        sd_cap="Binman đệm SPL cho đủ 32 KiB (sunxi-u-boot.dtsi), nên u-boot.img nằm ở 40 KiB của thẻ. "
               "Kích thước lấy từ bản build v2026.10. Hình không theo tỉ lệ.",
        gdb=("Symbol của GDB trước và sau relocation",
             (("board_init_f", ("breakpoint 0x31180", "chạy từ flash")),
              ("relocate_code", ("breakpoint 0x33b4", "x0 = 0x7f48f000")),
              ("nạp lại symbol", ("add-symbol-file", "-o 0x7f48f000")),
              ("board_init_r", ("breakpoint 0x7f4c0768", "= 0x31768 + 0x7f48f000"))),
             "symbol từ file ELF khớp", "đã chuyển: symbol cũ sai", "symbol đã dời khớp",
             ("U-Boot dừng ở breakpoint", "gõ trong GDB")),
        gdb_cap="Phiên GDB trong mục này, trên qemu_arm64. 0x7f48f000 là reloc off.",
    ),
}


def figures(L):
    t = T[L]
    out = {}

    # 1. the lab at a glance: three targets on one host, GDB on qemu_arm64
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
    out['lab'] = f.html(caption=t['lab_cap'])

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
    out['builds'] = f.html(caption=t['builds_cap'])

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
    out['dt'] = f.html(caption=t['dt_cap'])

    # 4. qemu_arm64 memory map: loaded into flash, runs there, copies itself to the top of RAM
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
    for y, a in ((28, '0x7fffffff'), (84, '0x7f48f000'), (184, '0x40200000'), (240, '0x40000000'),
                 (326, '0x04000000'), (392, '0x00000000')):
        f.addr(MX + MW + 10, y, a)
    # 1: QEMU loads u-boot.bin into flash at 0
    f.text(20, 374, r[8][0], 't'); f.text(20, 390, r[8][1], 'ts mono')
    f.arrow(f'M150,380 L{MX + 10},380'); f.step(200, 380, 1)
    # 2: runs from flash, with its stack and gd in RAM
    f.arrow(f'M{MX + 12},356 L300,356 L300,198 L{MX + 10},198'); f.step(300, 280, 2)
    # 3: relocate_code copies U-Boot to the top of RAM
    f.arrow(f'M{MX + 12},368 L250,368 L250,62 L{MX + 10},62'); f.step(250, 200, 3)
    f.text(238, 140, r[9][0], 't', 'end'); f.text(238, 157, r[9][1], 'ts', 'end')
    # 4: runs from RAM
    f.step(MX + MW - 24, 40, 4)
    out['qmap'] = f.html(caption=t['qmap_cap'], steps=t['qmap_steps'])

    # 5. Orange Pi PC: SPL + u-boot.img -> one file -> written at 8 KiB of the card image
    r = t['sd']
    f = Fig('sd', 770, 300, r[0])
    B1, B2 = 230, 170           # bar starts: the file, and the card image (8 KiB earlier)
    SPLW, PADW, IMGW = 90, 60, 250
    # inputs
    f.box(B1, 14, SPLW + PADW, 36, 'ub', r[1], small=True)
    f.box(B1 + SPLW + PADW + 20, 14, IMGW - 20, 36, 'ub', r[2], small=True)
    f.arrow(f'M{B1 + SPLW / 2},50 L{B1 + SPLW / 2},86')
    f.arrow(f'M{B1 + SPLW + PADW + IMGW / 2 + 10},50 L{B1 + SPLW + PADW + IMGW / 2 + 10},86')
    f.text(B1 + SPLW + PADW + 6, 72, r[3], 'ts')
    # the file
    f.text(B1 - 10, 106, r[4], 'ts mono', 'end')
    f.box(B1, 88, SPLW, 32, 'ub', r[5], small=True)
    f.box(B1 + SPLW, 88, PADW, 32, 'note', r[6], small=True)
    f.box(B1 + SPLW + PADW, 88, IMGW, 32, 'ub', r[2], small=True)
    for x, a in ((B1, '0'), (B1 + SPLW, '24 KiB'), (B1 + SPLW + PADW, '32 KiB'),
                 (B1 + SPLW + PADW + IMGW, '559 KiB')):
        f.addr(x, 136, a, 'middle')
    # dd
    f.arrow(f'M{B1 + 150},142 L{B1 + 150},180'); f.text(B1 + 160, 166, r[7], 'ts mono')
    # the card image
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
    out['sd'] = f.html(caption=t['sd_cap'])

    # 6. GDB: symbols match before relocation, are wrong after it until reloaded with -o
    title, items, ok1, moved, ok2, lg = t['gdb']
    f = Fig('gdb', 770, 200, title)
    W, G = 176, 21
    for i, (name, lines) in enumerate(items):
        x = 2 + i * (W + G)
        f.stage(x, 10, W, 78, 'note' if i == 2 else 'ub', name, lines)
        if i:
            f.arrow(f'M{x - G},49 L{x - 2},49')
    f.box(2, 104, 2 * W + G, 30, 'os', ok1, small=True)
    f.box(2 + 2 * (W + G), 104, W, 30, 'note', moved, small=True)
    f.box(2 + 3 * (W + G), 104, W, 30, 'os', ok2, small=True)
    f.legend(2, 160, [('ub', lg[0]), ('note', lg[1])])
    out['gdb'] = f.html(caption=t['gdb_cap'])
    return out


if __name__ == '__main__':
    for lang, page in PAGES.items():
        inject(page, figures(lang))
        print('updated', os.path.relpath(page, ROOT))
    touch_later(PAGES.values())
