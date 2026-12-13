"""Figures for post 1.1 (intro/what-is-uboot), English and Vietnamese.

Run from anywhere:  python3 .claude/figures/what-is-uboot.py
It fills the <figure class="figure" data-fig="..."></figure> placeholders in both pages.
Addresses and sizes come from the lab captures in .claude/lab/ (orangepi_pc_defconfig and
qemu_arm64 at v2026.10, QEMU's `info mtree`).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib import Fig, inject, touch_later  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PAGES = {
    'en': os.path.join(ROOT, 'src/content/docs/intro/what-is-uboot.md'),
    'vi': os.path.join(ROOT, 'src/content/docs/vi/intro/what-is-uboot.md'),
}

T = {
    'en': dict(
        board=("An embedded board as blocks: the Orange Pi PC", "Board: Orange Pi PC", "SoC (one chip): Allwinner H3",
               ("CPU", "4 Cortex-A7 cores"), ("BootROM", "32 KiB at 0xffff0000"), ("SRAM", "64 KiB at 0x00000000"), ("on-chip", "bus"),
               (("DRAM ctrl", "0x01c62000"), ("MMC ctrl", "0x01c0f000"), ("UART", "0x01c28000"),
                ("I2C", "0x01f02400"), ("more controllers", "USB, Ethernet, HDMI")),
               (("DRAM chips", "2 × DDR3, 1 GiB"), ("SD card slot", "the software"), ("serial pins", "“DEBUG”, UART0"),
                ("regulator", "CPU voltage"), ("connectors", "USB, Ethernet, HDMI")),
               "pins", ("CPU", "memory", "controller", "other parts on the board"), "work from power-on",
               ("addresses the CPU sees (32-bit), not to scale", "SRAM", "controllers", "DRAM, 1 GiB", "BootROM")),
        pwr=("Orange Pi PC at power-on", "Power on",
             (("CPU", ("first instruction", "at 0xffff0000")), ("BootROM", ("runs in place,", "from the ROM")),
              ("MMC controller", ("reads the boot image", "from the SD card")), ("SRAM", ("gets a copy of", "the image, runs it"))),
             "running", "At this moment:",
             (("memry", "BootROM", "works, runs in place"), ("memry", "SRAM", "works, 64 KiB"),
              ("note", "DRAM", "not set up yet"), ("part", "SD card", "holds data, runs no code"))),
        pwr_cap=None,
        ramw=("One write to RAM, step by step",
              (("CPU", ("writes 0x12345678", "to 0x42000000")),
               ("on-chip bus", ("0x40000000 … 0xbfffffff", "→ DRAM controller")),
               ("DRAM controller", ("0x42000000 − 0x40000000", "= 0x02000000")),
               ("2 DDR3 chips", ("byte 0x02000000", "32 MiB into the RAM"))),
              "0x42000000", "the 2 GiB DRAM window, not to scale",
              "1 GiB of DRAM on this board", "no DRAM behind these addresses"),
        ramw_cap=None,
        board_cap=None,
        role=("What a bootloader does", "Power on", ("Set up", "the hardware"), ("Copy the kernel", "into RAM"),
              ("Jump to", "the kernel"), ("Linux", "runs"), "the bootloader (U-Boot)",
              ("CPU at", "the reset vector"), ("clocks, DRAM,", "storage"), ("from SD card,", "eMMC, network"),
              ("start of", "the kernel"), ("takes over", "the machine")),
        stages=("Stages of the Orange Pi PC boot",
                (("BootROM", ("stored in ROM, in the SoC", "runs from ROM")),
                 ("U-Boot SPL", ("stored on the SD card", "runs from SRAM")),
                 ("U-Boot", ("stored on the SD card", "runs from DRAM")),
                 ("Linux kernel", ("on the SD card or network", "runs from DRAM")))),
        reset=("The simple case: bootloader in flash at the reset vector", "RAM, 1 GiB",
               "works from power-on", "flash, 64 MiB", "reset vector:", "the CPU starts here"),
        reset_cap="qemu_arm64 in the lab. Addresses from QEMU's memory map. Not to scale.",
        soc=("Booting the Orange Pi PC, step by step", "SoC (Allwinner H3)", "SRAM", "DRAM controller",
             "DRAM", "SD card", "kernel, DTB", "running", "not usable yet", "set up"),
        soc_heads=("BootROM runs, from ROM: it copies SPL from the SD card into SRAM.",
                   "SPL runs, from SRAM: it sets up the DRAM controller, then copies U-Boot into DRAM.",
                   "U-Boot runs, from DRAM: it loads the kernel and the DTB into DRAM, then jumps to the kernel."),
        soc_cap="In each step the box marked “running” is the code the CPU is executing. Blue: built from U-Boot. "
                "Green: files of the OS.",
        rom=("How the H3's BootROM finds an image", "Reset", "SD card", "NAND flash", "eMMC", "SPI NOR flash",
             "at 8 KiB or 128 KiB", "valid image?", "Yes", "No", "copy it into SRAM", "run it",
             ("FEL", "wait for a computer on USB")),
        rom_cap="Allwinner H3. On the SD card and eMMC it looks at 8 KiB, then at 128 KiB. A valid image starts with an eGON header with the right checksum. "
                "From doc/board/allwinner/sunxi.rst and arch/arm/mach-sunxi/board.c.",
        lg=("chip vendor ROM", "built from U-Boot source", "other firmware", "operating system"),
        three=("Three boot chains", ("qemu_arm64", "QEMU virt"),
               ("Orange Pi PC", "Allwinner H3, 32-bit"), ("64-bit Allwinner", "A64, H5, H6, …"),
               "QEMU puts U-Boot in flash, RAM already works"),
        three_cap="Columns line up by role. Only the blue boxes come from the U-Boot tree.",
        phases=("The phases U-Boot can be built as",
                (("TPL", "Tertiary Program Loader", "very early init,", "loads SPL"),
                 ("VPL", "Verifying Program Loader", "picks one of", "several SPLs (A/B)"),
                 ("SPL", "Secondary Program Loader", "sets up DRAM,", "loads U-Boot"),
                 ("U-Boot proper", "the full U-Boot", "command line,", "boot logic")),
                ("optional, few boards", "built from U-Boot source")),
        phases_cap="From doc/usage/spl_boot.rst. The Orange Pi PC uses SPL and U-Boot proper.",
        mem=("Orange Pi PC: where each stage is loaded", "SD card", ("OS files", "kernel, DTB,", "initramfs"),
             ("BootROM", "in the chip, runs first"), "on-chip SRAM", "PSCI code", "DRAM",
             "U-Boot after relocation", "U-Boot as loaded by SPL"),
        mem_steps=("BootROM copies SPL into SRAM.", "SPL sets up the DRAM controller.",
                   "SPL copies u-boot.img into DRAM.", "U-Boot moves itself to the top of DRAM (relocation).",
                   "U-Boot loads the OS files and jumps to the kernel."),
        mem_cap="Addresses from orangepi_pc_defconfig at v2026.10. Not to scale.",
        proper=("What U-Boot proper is made of", "U-Boot proper", ("shell", "commands you type"),
                ("environment", "variables, boot config"), ("driver model", "storage, net, USB, video"),
                ("device tree", "what hardware exists"), ("autoboot", "countdown, then the boot command"),
                (("FIT or legacy image", "bootm"), ("Linux kernel Image", "booti, bootz"),
                 ("UEFI application", "bootefi: GRUB, Linux"))),
        proper_cap="The parts of U-Boot proper, and the three ways it starts an OS.",
        after=("Orange Pi PC before and after Linux starts", "while U-Boot runs", "after Linux starts",
               "DRAM", "SRAM A2", "U-Boot", "kernel, DTB", "PSCI code", "Linux", "uses all of DRAM",
               "jump to", "the kernel", "calls it to start", "CPU cores"),
        after_cap="The PSCI code in SRAM is the part of U-Boot that stays. Not to scale.",
        tree=("One source tree, many targets", "U-Boot source tree", ("shared code", "boot flow, subsystems, drivers"),
              ("arch/", "12 architectures"), ("configs/", "1534 defconfigs"), "one defconfig",
              (("sandbox", "runs as a Linux program"), ("qemu_arm64", "QEMU virt, 64-bit Arm"),
               ("orangepi_pc", "SPL + U-Boot for the H3"))),
        tree_cap="A board is mostly a configuration of shared code. Counts at v2026.10.",
    ),
    'vi': dict(
        board=("Một board nhúng dưới dạng khối: Orange Pi PC", "Board: Orange Pi PC", "SoC (một con chip): Allwinner H3",
               ("CPU", "4 nhân Cortex-A7"), ("BootROM", "32 KiB ở 0xffff0000"), ("SRAM", "64 KiB ở 0x00000000"), ("bus", "trong chip"),
               (("DRAM ctrl", "0x01c62000"), ("MMC ctrl", "0x01c0f000"), ("UART", "0x01c28000"),
                ("I2C", "0x01f02400"), ("controller khác", "USB, Ethernet, HDMI")),
               (("chip DRAM", "2 × DDR3, 1 GiB"), ("khe thẻ SD", "chứa phần mềm"), ("chân serial", "“DEBUG”, UART0"),
                ("chip ổn áp", "điện áp CPU"), ("cổng cắm", "USB, Ethernet, HDMI")),
               "chân chip", ("CPU", "bộ nhớ", "controller", "linh kiện khác trên board"),
               "dùng được ngay khi cấp nguồn",
               ("dải địa chỉ CPU nhìn thấy (32-bit), không theo tỉ lệ", "SRAM", "controller", "DRAM, 1 GiB", "BootROM")),
        pwr=("Orange Pi PC lúc bật nguồn", "Cấp nguồn",
             (("CPU", ("lệnh đầu tiên", "ở 0xffff0000")), ("BootROM", ("chạy tại chỗ,", "từ ROM")),
              ("MMC controller", ("đọc image boot", "từ thẻ SD")), ("SRAM", ("nhận bản copy", "của image, chạy nó"))),
             "đang chạy", "Ở thời điểm này:",
             (("memry", "BootROM", "dùng được, chạy tại chỗ"), ("memry", "SRAM", "dùng được, 64 KiB"),
              ("note", "DRAM", "chưa khởi tạo"), ("part", "Thẻ SD", "chỉ chứa dữ liệu"))),
        pwr_cap=None,
        ramw=("Một lần ghi vào RAM, từng bước",
              (("CPU", ("ghi 0x12345678", "vào 0x42000000")),
               ("bus trong chip", ("0x40000000 … 0xbfffffff", "→ DRAM controller")),
               ("DRAM controller", ("0x42000000 − 0x40000000", "= 0x02000000")),
               ("2 chip DDR3", ("byte 0x02000000", "cách đầu RAM 32 MiB"))),
              "0x42000000", "cửa sổ DRAM 2 GiB, không theo tỉ lệ",
              "1 GiB DRAM trên board này", "không có DRAM phía sau các địa chỉ này"),
        ramw_cap=None,
        board_cap=None,
        role=("Bootloader làm gì", "Cấp nguồn", ("Khởi tạo", "phần cứng"), ("Copy kernel", "vào RAM"),
              ("Nhảy vào", "kernel"), ("Linux", "chạy"), "bootloader (U-Boot)",
              ("CPU chạy từ", "reset vector"), ("clock, DRAM,", "lưu trữ"), ("từ thẻ SD,", "eMMC, mạng"),
              ("tới đầu", "kernel"), ("nắm toàn bộ", "máy")),
        stages=("Các stage khi Orange Pi PC boot",
                (("BootROM", ("lưu trong ROM của SoC", "chạy từ ROM")),
                 ("U-Boot SPL", ("lưu trên thẻ SD", "chạy từ SRAM")),
                 ("U-Boot", ("lưu trên thẻ SD", "chạy từ DRAM")),
                 ("Linux kernel", ("trên thẻ SD hoặc qua mạng", "chạy từ DRAM")))),
        reset=("Trường hợp đơn giản: bootloader nằm trong flash tại reset vector", "RAM, 1 GiB",
               "dùng được ngay", "flash, 64 MiB", "reset vector:", "CPU bắt đầu ở đây"),
        reset_cap="qemu_arm64 trong lab. Địa chỉ lấy từ memory map của QEMU. Hình không theo tỉ lệ.",
        soc=("Orange Pi PC boot từng bước", "SoC (Allwinner H3)", "SRAM", "DRAM controller",
             "DRAM", "Thẻ SD", "kernel, DTB", "đang chạy", "chưa dùng được", "khởi tạo"),
        soc_heads=("BootROM chạy, từ ROM: copy SPL từ thẻ SD vào SRAM.",
                   "SPL chạy, từ SRAM: khởi tạo DRAM controller, rồi copy U-Boot vào DRAM.",
                   "U-Boot chạy, từ DRAM: nạp kernel và DTB vào DRAM, rồi nhảy vào kernel."),
        soc_cap="Ở mỗi bước, ô ghi “đang chạy” là code mà CPU đang thực thi. Xanh dương: build từ U-Boot. "
                "Xanh lá: file của hệ điều hành.",
        rom=("BootROM của H3 tìm image thế nào", "Reset", "Thẻ SD", "NAND flash", "eMMC", "SPI NOR flash",
             "ở 8 KiB hoặc 128 KiB", "có image hợp lệ?", "Có", "Không", "copy vào SRAM", "chạy nó",
             ("FEL", "chờ máy tính nối qua USB")),
        rom_cap="Allwinner H3. Trên thẻ SD và eMMC nó tìm ở 8 KiB, rồi ở 128 KiB. Image hợp lệ bắt đầu bằng header eGON có checksum đúng. "
                "Theo doc/board/allwinner/sunxi.rst và arch/arm/mach-sunxi/board.c.",
        lg=("ROM của hãng chip", "build từ mã nguồn U-Boot", "firmware khác", "hệ điều hành"),
        three=("Ba chuỗi boot", ("qemu_arm64", "QEMU virt"),
               ("Orange Pi PC", "Allwinner H3, 32-bit"), ("Allwinner 64-bit", "A64, H5, H6, …"),
               "QEMU đặt U-Boot vào flash, RAM dùng được ngay"),
        three_cap="Các cột xếp theo vai trò. Chỉ những ô màu xanh dương là từ cây mã nguồn U-Boot.",
        phases=("Các phase mà U-Boot có thể được build thành",
                (("TPL", "Tertiary Program Loader", "khởi tạo rất sớm,", "nạp SPL"),
                 ("VPL", "Verifying Program Loader", "chọn một trong", "nhiều bản SPL (A/B)"),
                 ("SPL", "Secondary Program Loader", "khởi tạo DRAM,", "nạp U-Boot"),
                 ("U-Boot proper", "bản U-Boot đầy đủ", "command line,", "logic boot")),
                ("tùy chọn, ít board dùng", "build từ mã nguồn U-Boot")),
        phases_cap="Theo doc/usage/spl_boot.rst. Orange Pi PC dùng SPL và U-Boot proper.",
        mem=("Orange Pi PC: mỗi stage được nạp vào đâu", "Thẻ SD", ("File của OS", "kernel, DTB,", "initramfs"),
             ("BootROM", "trong chip, chạy trước"), "SRAM trong chip", "Code PSCI", "DRAM",
             "U-Boot sau relocation", "U-Boot do SPL nạp"),
        mem_steps=("BootROM copy SPL vào SRAM.", "SPL khởi tạo DRAM controller.",
                   "SPL copy u-boot.img vào DRAM.", "U-Boot tự chuyển lên đỉnh DRAM (relocation).",
                   "U-Boot nạp các file của OS rồi nhảy vào kernel."),
        mem_cap="Địa chỉ lấy từ orangepi_pc_defconfig ở v2026.10. Hình không theo tỉ lệ.",
        proper=("U-Boot proper gồm những gì", "U-Boot proper", ("shell", "các command bạn gõ"),
                ("environment", "biến, cấu hình boot"), ("driver model", "lưu trữ, mạng, USB, video"),
                ("device tree", "phần cứng gồm những gì"), ("autoboot", "đếm ngược rồi chạy lệnh boot"),
                (("FIT hoặc legacy image", "bootm"), ("Image của Linux kernel", "booti, bootz"),
                 ("Ứng dụng UEFI", "bootefi: GRUB, Linux"))),
        proper_cap="Các phần của U-Boot proper, và ba cách nó khởi động một OS.",
        after=("Orange Pi PC trước và sau khi Linux chạy", "khi U-Boot đang chạy", "khi Linux đã chạy",
               "DRAM", "SRAM A2", "U-Boot", "kernel, DTB", "Code PSCI", "Linux", "dùng toàn bộ DRAM",
               "nhảy vào", "kernel", "gọi để bật", "các nhân CPU"),
        after_cap="Code PSCI trong SRAM là phần của U-Boot còn ở lại. Hình không theo tỉ lệ.",
        tree=("Một cây mã nguồn, nhiều target", "Cây mã nguồn U-Boot", ("code dùng chung", "boot flow, subsystem, driver"),
              ("arch/", "12 kiến trúc"), ("configs/", "1534 defconfig"), "một defconfig",
              (("sandbox", "chạy như chương trình Linux"), ("qemu_arm64", "QEMU virt, Arm 64-bit"),
               ("orangepi_pc", "SPL + U-Boot cho H3"))),
        tree_cap="Một board phần lớn chỉ là một cấu hình của code dùng chung. Số liệu ở v2026.10.",
    ),
}


def figures(L):
    t = T[L]
    out = {}

    # 1. what a bootloader does: one connected flow
    r = t['role']
    f = Fig('role', 770, 150, r[0])
    items = [('note', r[1]), ('ub', r[2]), ('ub', r[3]), ('ub', r[4]), ('os', r[5])]
    subs = [r[7], r[8], r[9], r[10], r[11]]
    X = [0, 157, 314, 471, 628]
    for i, ((cls, lab), sub) in enumerate(zip(items, subs)):
        if isinstance(lab, tuple):
            f.box(X[i], 40, 140, 50, cls, lab[0], lab[1])
        else:
            f.box(X[i], 40, 140, 50, cls, lab)
        f.text(X[i] + 70, 112, sub[0], 'ts', 'middle'); f.text(X[i] + 70, 128, sub[1], 'ts', 'middle')
        if i:
            f.arrow(f'M{X[i - 1] + 140},65 L{X[i] - 2},65')
        if 1 <= i <= 3:
            f.step(X[i] + 12, 40, i)
    f.line('M157,26 L157,18 L611,18 L611,26')
    f.text(384, 12, r[6], 'ts', 'middle')
    out['role'] = f.html()

    # 1b. the Orange Pi PC as blocks: what is inside the SoC, what is on the board
    r = t['board']
    f = Fig('board', 770, 520, r[0])
    f.rect(2, 2, 766, 386, 'board', r=14); f.text(16, 24, r[1], 'tb')
    f.rect(90, 40, 590, 232, 'soc', r=10); f.text(104, 62, r[2], 'tb')
    f.line('M355,72 L355,66 L665,66 L665,72'); f.text(510, 60, r[11], 'ts', 'middle')
    f.box(105, 76, 230, 52, 'fw', *r[3])
    f.box(355, 76, 150, 52, 'memry', *r[4])
    f.box(520, 76, 145, 52, 'memry', *r[5])
    BUS = 160
    X = [105, 209, 313, 417, 521]; WS = [96, 96, 96, 96, 144]
    f.o.append(f'<path d="M153,{BUS} L593,{BUS}" class="bus"/>')
    f.text(600, BUS - 2, r[6][0], 'ts'); f.text(600, BUS + 12, r[6][1], 'ts')
    for cx in (220, 430, 592):
        f.line(f'M{cx},128 L{cx},{BUS}')
    for i, (x, w) in enumerate(zip(X, WS)):
        cx = x + w / 2
        f.line(f'M{cx},{BUS} L{cx},190')
        f.box(x, 190, w, 52, 'ctrl', *r[7][i])
        f.line(f'M{cx},242 L{cx},314')
        f.box(x, 314, w, 56, 'part' if i else 'memry', *r[8][i])
    for x, w in zip(X, WS):
        f.dot(x + w / 2, 272)
    f.text(34, 304, r[9], 'ts', 'middle')
    f.arrow('M50,296 L146,275')
    lg = r[10]
    # the address range the CPU sees, with each block in it (not to scale)
    a = r[12]
    f.text(2, 414, a[0], 'ts'); f.addr(768, 414, '0xffffffff', 'end')
    f.rect(2, 422, 766, 32, 'mem', r=4)
    for x, w, cls, lab, adr in ((2, 90, 'memry', a[1], '0x00000000'), (132, 150, 'ctrl', a[2], '0x01c00000'),
                                (340, 250, 'memry', a[3], '0x40000000'), (668, 100, 'memry', a[4], '0xffff0000')):
        f.box(x, 422, w, 32, cls, lab, small=True)
        f.addr(x, 470, adr)
    f.legend(2, 492, [('fw', lg[0]), ('memry', lg[1]), ('ctrl', lg[2]), ('part', lg[3])])
    out['board'] = f.html(caption=t['board_cap'])

    # 1c. one write to RAM: who turns the CPU's address into a place in the DRAM chips
    title, items, mark, wtitle, used, empty = t['ramw']
    f = Fig('ramwrite', 770, 230, title)
    W, G = 170, 30
    for i, (name, lines) in enumerate(items):
        x = i * (W + G)
        f.stage(x, 10, W, 78, ('fw', 'ctrl', 'ctrl', 'memry')[i], name, lines)
        if i:
            f.arrow(f'M{x - G},49 L{x - 2},49')
    f.text(770, 142, wtitle, 'ts', 'end')
    f.box(0, 150, 385, 36, 'memry', used, small=True)
    f.box(385, 150, 385, 36, 'note', empty, small=True)
    f.line('M60,144 L60,150'); f.dot(60, 150); f.text(52, 142, mark, 'ts mono')
    f.addr(0, 204, '0x40000000'); f.addr(385, 204, '0x80000000', 'middle'); f.addr(770, 204, '0xbfffffff', 'end')
    out['ramwrite'] = f.html(caption=t['ramw_cap'])

    # 1d. power-on on the Orange Pi PC: reset vector in the BootROM, the first image into SRAM
    title, pon, chain, run, now, states = t['pwr']
    f = Fig('poweron', 770, 200, title)
    W, G = 138, 20
    f.box(0, 24, W, 64, 'note', pon)
    for i, (name, lines) in enumerate(chain, 1):
        x = i * (W + G)
        f.stage(x, 24, W, 64, ('fw', 'run', 'ctrl', 'memry')[i - 1], name, lines)
        f.arrow(f'M{x - G},56 L{x - 2},56')
        if i == 2:
            f.text(x, 16, run, 'ta')
    f.text(0, 128, now, 'ts')
    for i, (cls, a, b) in enumerate(states):
        f.box(i * 196, 140, 182, 48, cls, a, b)
    out['poweron'] = f.html(caption=t['pwr_cap'])

    # 2. reset vector, simple case (qemu_arm64)
    r = t['reset']
    f = Fig('reset', 770, 300, r[0])
    f.text(300, 22, 'qemu_arm64', 'tb')
    f.box(300, 40, 170, 100, 'mem', r[1], r[2])
    f.addr(205, 48, '0x7fffffff'); f.addr(205, 140, '0x40000000')
    f.vdots(385, 172)
    f.box(300, 190, 170, 92, 'mem', top=None)
    f.text(385, 210, r[3], 'ts', 'middle')
    f.box(312, 230, 146, 40, 'ub', 'U-Boot')
    f.addr(205, 198, '0x03ffffff'); f.addr(205, 282, '0x00000000')
    f.dot(458, 270)
    f.arrow('M590,270 L466,270')
    f.text(600, 266, r[4]); f.text(600, 284, r[5], 'ts')
    out['reset'] = f.html(caption=t['reset_cap'])

    # 3. SoC block diagram, one panel per step: who runs, and what it copies
    r = t['soc']
    f = Fig('soc', 770, 516, r[0])
    for n in (1, 2, 3):
        y0 = (n - 1) * 178
        d = y0 + 30
        f.step(12, y0 + 10, n); f.text(28, y0 + 15, t['soc_heads'][n - 1])
        f.rect(10, d, 440, 120, 'note', r=8); f.text(20, d + 18, r[1], 'ts')
        f.box(25, d + 46, 110, 40, 'run' if n == 1 else 'rom', 'BootROM')
        if n == 1:
            f.text(25, d + 40, r[7], 'ta')
        f.rect(165, d + 8, 270, 56, 'mem'); f.text(175, d + 30, r[2], 'ts')
        f.box(265, d + 14, 160, 44, 'run' if n == 2 else 'ub', 'SPL')
        if n == 2:
            f.text(175, d + 50, r[7], 'ta')
        f.box(165, d + 80, 270, 32, 'mem', r[3], small=True)
        # DRAM and the SD card, outside the SoC
        f.rect(480, d, 286, 48, 'note' if n == 1 else 'mem'); f.text(490, d + 20, r[4], 'ts')
        if n == 1:
            f.text(650, d + 29, r[8], 'ts', 'middle')
        else:
            f.box(593, d + 7, 70, 34, 'run' if n == 3 else 'ub', 'U-Boot', small=True)
        if n == 3:
            f.text(490, d + 38, r[7], 'ta')
            f.box(669, d + 7, 92, 34, 'os', r[6], small=True)
        f.rect(480, d + 78, 286, 48, 'mem'); f.text(490, d + 107, r[5], 'ts')
        f.box(535, d + 85, 52, 34, 'ub', 'SPL', small=True)
        f.box(593, d + 85, 70, 34, 'ub', 'U-Boot', small=True)
        f.box(669, d + 85, 92, 34, 'os', r[6], small=True)
        if n == 1:
            f.arrow(f'M561,{d + 85} L561,{d + 64} L470,{d + 64} L470,{d + 36} L427,{d + 36}')
        if n == 2:
            f.arrow(f'M345,{d + 58} L345,{d + 78}'); f.text(355, d + 74, r[9], 'ts')
            f.arrow(f'M628,{d + 85} L628,{d + 43}')
        if n == 3:
            f.arrow(f'M715,{d + 85} L715,{d + 43}')
    out['soc'] = f.html(caption=t['soc_cap'])

    # 3b. stack of stages: where each is stored and where it runs
    title, items = t['stages']
    f = Fig('stages', 236, 400, title)
    for i, (name, lines) in enumerate(items):
        y = 4 + i * 100
        f.stage(4, y, 228, 72, 'os' if i == 3 else ('rom' if i == 0 else 'ub'), name, lines)
        if i:
            f.arrow(f'M118,{y - 28} L118,{y - 2}')
    out['stages'] = f.html()

    # 4. how the H3's BootROM finds an image: a flowchart
    r = t['rom']
    f = Fig('bootrom', 770, 400, r[0])
    f.box(60, 6, 180, 34, 'rom', r[1])
    f.arrow('M150,40 L150,62')
    rows = [(r[2], r[7]), (r[3], r[7]), (r[4], r[7]), (r[5], r[7])]
    for i, (lab, sub) in enumerate(rows):
        y = 64 + i * 72
        f.hexagon(40, y, 220, 48, 'mem', lab, sub)
        f.arrow(f'M260,{y + 24} L338,{y + 24}'); f.text(299, y + 18, r[8], 'ts', 'middle')
        f.box(340, y + 4, 170, 40, 'ub', r[10], small=True)
        f.arrow(f'M510,{y + 24} L568,{y + 24}')
        f.box(570, y + 4, 130, 40, 'ub', r[11], small=True)
        f.arrow(f'M150,{y + 48} L150,{y + 70}'); f.text(160, y + 64, r[9], 'ts')
    f.box(40, 352, 220, 44, 'note', r[12][0], r[12][1])
    out['bootrom'] = f.html(caption=t['rom_cap'])

    # 6. the three lab targets
    r = t['three']
    f = Fig('three', 770, 250, r[0])
    C = [170, 290, 410, 530, 650]; W, H = 100, 40
    R = [30, 95, 160]
    for y, (a, b) in zip(R, (r[1], r[2], r[3])):
        f.text(0, y + 17, a, 'tb'); f.text(0, y + 33, b, 'ts')
    f.rect(170, 30, 340, 40, 'note', r=6); f.text(182, 54, r[4], 'ts')
    f.box(C[3], R[0], W, H, 'ub', 'U-Boot'); f.box(C[4], R[0], W, H, 'os', 'Linux')
    f.arrow(f'M{C[3] + W},{R[0] + 20} L{C[4] - 2},{R[0] + 20}')
    for i, cls, lab in ((0, 'rom', 'BootROM'), (1, 'ub', 'SPL'), (3, 'ub', 'U-Boot'), (4, 'os', 'Linux')):
        f.box(C[i], R[1], W, H, cls, lab)
    for a, b in ((0, 1), (1, 3), (3, 4)):
        f.arrow(f'M{C[a] + W},{R[1] + 20} L{C[b] - 2},{R[1] + 20}')
    f.chain(C[0], R[2], W, H, 20, [('rom', 'BootROM', None), ('ub', 'SPL', None), ('fw', 'TF-A BL31', None),
                                    ('ub', 'U-Boot', None), ('os', 'Linux', None)])
    f.legend(170, 222, [('rom', t['lg'][0]), ('ub', t['lg'][1]), ('fw', t['lg'][2]), ('os', t['lg'][3])], gap=14)
    out['three'] = f.html(caption=t['three_cap'])

    # 7. phases
    title, items, lg = t['phases']
    f = Fig('phases', 770, 145, title)
    xs = f.chain(6, 10, 170, 50, 26, [('note', a, b) if i < 2 else ('ub', a, b) for i, (a, b, _, _) in enumerate(items)])
    for x, (_, _, c, d) in zip(xs, items):
        f.text(x + 85, 82, c, 'ts', 'middle'); f.text(x + 85, 98, d, 'ts', 'middle')
    f.legend(6, 122, [('note', lg[0]), ('ub', lg[1])])
    out['phases'] = f.html(caption=t['phases_cap'])

    # 8. Orange Pi PC memory: where each stage is loaded
    r = t['mem']
    f = Fig('memory', 775, 390, r[0])
    f.text(20, 40, r[1], 'tb'); f.rect(20, 50, 150, 210, 'mem', r=6)
    for y, a, lab in ((62, '8 KiB', 'SPL'), (112, '40 KiB', 'u-boot.img')):
        f.rect(30, y, 130, 40, 'ub', r=6); f.addr(40, y + 16, a); f.text(40, y + 33, lab)
    f.rect(30, 190, 130, 55, 'os', r=6)
    f.text(40, 211, r[2][0]); f.text(40, 227, r[2][1], 'ts'); f.text(40, 240, r[2][2], 'ts')
    f.rect(260, 62, 170, 40, 'rom', r=6); f.text(272, 79, r[3][0]); f.text(272, 95, r[3][1], 'ts')
    f.text(260, 182, r[4], 'tb'); f.rect(260, 192, 170, 118, 'mem', r=6)
    for y, a, lab in ((202, '0x00044000', r[5]), (258, '0x00000060', 'SPL')):
        f.rect(270, y, 150, 40, 'ub', r=6); f.addr(280, y + 16, a); f.text(280, y + 33, lab)
    f.text(520, 40, r[6], 'tb'); f.addr(570, 40, '0x40000000 – 0x7fffffff')
    f.rect(520, 50, 210, 290, 'mem', r=6)
    for y, a, lab in ((60, '0x7df88000', r[7]), (147, '0x4a000000', r[8])):
        f.rect(530, y, 190, 40, 'ub', r=6); f.addr(540, y + 16, a); f.text(540, y + 33, lab)
    for y, a, lab in ((230, '0x43400000', 'initramfs'), (264, '0x43000000', 'DTB'), (298, '0x42000000', 'kernel')):
        f.rect(530, y, 190, 30, 'os', r=6); f.addr(540, y + 20, a); f.text(640, y + 20, lab)
    f.arrow('M160,82 C215,82 215,278 268,278'); f.step(214, 180, 1)
    f.arrow('M420,268 L518,215'); f.step(470, 241, 2)
    f.arrow('M160,132 L528,167'); f.step(345, 150, 3)
    f.arrow('M720,167 L748,167 L748,80 L722,80', dash=True); f.step(748, 123, 4)
    f.arrow('M95,245 L95,372 L500,372 L500,279 L528,279'); f.step(300, 372, 5)
    out['memory'] = f.html(caption=t['mem_cap'], steps=t['mem_steps'])

    # 9. what U-Boot proper is made of
    r = t['proper']
    f = Fig('proper', 770, 265, r[0])
    f.box(10, 20, 430, 235, 'mem', top=r[1])
    f.box(25, 50, 195, 50, 'ub', *r[2]); f.box(235, 50, 195, 50, 'ub', *r[3])
    f.box(25, 115, 195, 50, 'ub', *r[4]); f.box(235, 115, 195, 50, 'ub', *r[5])
    f.box(25, 185, 405, 50, 'ub', *r[6])
    f.line('M430,210 L480,210'); f.line('M480,60 L480,210')
    for y, (a, b) in zip((35, 110, 185), r[7]):
        f.box(520, y, 240, 50, 'os', a, b)
        f.arrow(f'M480,{y + 25} L518,{y + 25}')
    out['proper'] = f.html(caption=t['proper_cap'])

    # 10. before and after Linux starts
    r = t['after']
    f = Fig('after', 770, 300, r[0])
    for x0, head in ((110, r[1]), (500, r[2])):
        f.text(x0 + 100, 22, head, 'tb', 'middle')
        f.box(x0, 40, 200, 150, 'mem', top=r[3])
        f.box(x0, 220, 200, 60, 'mem', top=r[4])
        f.box(x0 + 12, 244, 176, 28, 'ub', r[7], small=True)
    f.box(122, 64, 176, 34, 'ub', r[5], small=True)
    f.box(122, 146, 176, 34, 'os', r[6], small=True)
    f.box(512, 64, 176, 116, 'os', r[8], r[9])
    for y, a in ((48, '0x7fffffff'), (190, '0x40000000'), (228, '0x00044000')):
        f.addr(10, y, a)
    f.arrow('M312,115 L498,115')
    f.text(405, 105, r[10], 'ts', 'middle'); f.text(405, 133, r[11], 'ts', 'middle')
    f.arrow('M688,150 L745,150 L745,258 L690,258', dash=True)
    f.text(738, 203, r[12], 'ts', 'end'); f.text(738, 216, r[13], 'ts', 'end')
    out['after'] = f.html(caption=t['after_cap'])

    # 11. one source tree, many targets
    r = t['tree']
    f = Fig('tree', 770, 250, r[0])
    f.box(10, 20, 340, 210, 'mem', top=r[1])
    f.box(25, 50, 310, 56, 'ub', *r[2])
    f.box(25, 124, 150, 56, 'mem', *r[3]); f.box(185, 124, 150, 56, 'mem', *r[4])
    f.line('M350,125 L470,125'); f.text(410, 115, r[5], 'ts', 'middle')
    f.line('M470,45 L470,205')
    for y, (a, b) in zip((20, 100, 180), r[6]):
        f.box(510, y, 250, 50, 'ub', a, b)
        f.arrow(f'M470,{y + 25} L508,{y + 25}')
    out['tree'] = f.html(caption=t['tree_cap'])
    return out


if __name__ == '__main__':
    for lang, page in PAGES.items():
        inject(page, figures(lang))
        print('updated', os.path.relpath(page, ROOT))
    touch_later(PAGES.values())
