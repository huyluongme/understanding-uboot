"""Figures for section 2.1 (build-system/kconfig), English and Vietnamese.

Run from anywhere:  python3 .claude/figures/kconfig.py
It fills the <figure class="figure" data-fig="..."></figure> placeholders in both pages.

Where the facts come from (u-boot/ at v2026.10, lab of 2026-12-19):
- menu, search, memtest: screens of `make O=build-config menuconfig` on qemu_arm, saved by
  `tmux capture-pane -e -p` in .claude/lab/menuconfig-*.ans (80 columns).
- relations: CMD_FLASH and CMD_LZMADEC in cmd/Kconfig, ARCH_SUNXI in arch/arm/Kconfig, each tried on
  orangepi_pc with scripts/config and olddefconfig (2026-12-20).
- order: sym_calc_value() in scripts/kconfig/symbol.c. rev_dep (the selects) is ORed in last, so a
  select wins over everything, met dependencies or not.
- flow: files written by `make syncconfig` and scripts/Makefile.autoconf. 72 lines in
  configs/qemu_arm_defconfig, 532 settings in build-config/.config (529 + mtest's three).
- ifdef: shortened from do_mem_mtest() in cmd/mem.c. Tried with a typo in the mem_test_alt() call,
  setting off (2026-12-20): IS_ENABLED() fails to build, the same code with #ifdef builds.
- spl: `grep` of the four MMC lines in build-orangepi_pc/.config. mmc_write.o exists only outside spl/.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib import Fig, inject, screen, touch_later  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LAB = os.path.join(ROOT, '.claude', 'lab')
PAGES = {
    'en': os.path.join(ROOT, 'src/content/docs/build-system/kconfig.md'),
    'vi': os.path.join(ROOT, 'src/content/docs/vi/build-system/kconfig.md'),
}

T = {
    'en': dict(
        screens=("The main menu of menuconfig", "The result of searching for memtest",
                 "Memory commands, with memtest turned on"),
        rel=("Three ways for one setting to act on another",
             (("depends on", "“I need this. As long as it is off, do not turn me on.”",
               ("NOR flash driver", "FLASH_CFI_DRIVER, MTD_NOR_FLASH", "off"), "blocks",
               ("CMD_FLASH", "depends on FLASH_CFI_DRIVER || ...", "cannot be turned on")),
              ("select", "“I need this. When you turn me on, turn it on too.”",
               ("CMD_LZMADEC", "select LZMA", "you turn it on"), "turns on",
               ("LZMA", "the code that unpacks LZMA", "on, and you cannot turn it off")),
              ("imply", "“This goes well with me. Turn it off if you do not want it.”",
               ("ARCH_SUNXI", "imply CMD_DM", "on"), "turns on",
               ("CMD_DM", "the dm command", "on, and you can turn it off")))),
        order=("What decides about an on/off setting, from strongest to weakest", "yes", "no",
               (("Another setting selects it", "on", 'ub'),
                ("Its depends on is not met", "left out of .config", 'mem'),
                ("The defconfig or you gave it a value", "that value", 'mem'),
                ("Another setting implies it, or it has default y", "on", 'ub'),
                ("None of these", "off", 'mem'))),
        flow=("From the defconfig to the code",
              ("configs/qemu_arm_defconfig", "72 lines"), ("Kconfig files", "dependencies and defaults"),
              ".config", "532 settings, one list for the whole build",
              ("make qemu_arm_defconfig,", "make menuconfig"), "make",
              (("include/config/auto.conf", "CONFIG_CMD_MEMTEST=y"),
               ("include/generated/autoconf.h", "#define CONFIG_CMD_MEMTEST 1")),
              (("the Makefiles", "which files are compiled"),
               ("the C code", "which lines of a file are used"))),
        ifdef=("The same choice written in two ways, with the setting off",
               (("in the file",), ("what the", "compiler gets"), ("in u-boot.bin",)),
               (("cut out before compiling", "compiled"), ("becomes 0", "compiled, the if (0) branch dropped")),
               "only mem_test_quick()"),
        spl=("One .config, built in two passes", "one file: build-orangepi_pc/.config",
             (("settings of SPL", "the SPL pass", "uses these settings", "SPL", "reads the card, cannot write"),
              ("settings of U-Boot proper", "the U-Boot proper pass", "uses these settings", "U-Boot proper",
               "reads and writes the card"))),
    ),
    'vi': dict(
        screens=("Menu chính của menuconfig", "Kết quả khi tìm memtest",
                 "Menu Memory commands sau khi bật memtest"),
        rel=("Ba cách một setting tác động lên setting khác",
             (("depends on", "“Tôi cần thứ này. Khi nó còn tắt thì đừng cho bật tôi.”",
               ("driver NOR flash", "FLASH_CFI_DRIVER, MTD_NOR_FLASH", "đang tắt"), "chặn",
               ("CMD_FLASH", "depends on FLASH_CFI_DRIVER || ...", "không bật được")),
              ("select", "“Tôi cần thứ này. Bật tôi thì bật luôn nó.”",
               ("CMD_LZMADEC", "select LZMA", "bạn bật"), "bật theo",
               ("LZMA", "code giải nén LZMA", "tự bật, không tắt được")),
              ("imply", "“Có tôi thì nên có thứ này. Không thích thì cứ tắt nó.”",
               ("ARCH_SUNXI", "imply CMD_DM", "đang bật"), "bật theo",
               ("CMD_DM", "command dm", "tự bật, nhưng tắt được")))),
        order=("Điều gì quyết định một setting bật/tắt, từ mạnh nhất tới yếu nhất", "đúng", "không",
               (("Có setting khác select nó", "bật", 'ub'),
                ("depends on của nó không thỏa", "bị bỏ khỏi .config", 'mem'),
                ("Defconfig hoặc bạn đã đặt giá trị cho nó", "giá trị đó", 'mem'),
                ("Có setting khác imply nó, hoặc nó có default y", "bật", 'ub'),
                ("Không rơi vào trường hợp nào ở trên", "tắt", 'mem'))),
        flow=("Từ defconfig tới code",
              ("configs/qemu_arm_defconfig", "72 dòng"), ("Các file Kconfig", "điều kiện và giá trị mặc định"),
              ".config", "532 setting, một danh sách cho cả bản build",
              ("make qemu_arm_defconfig,", "make menuconfig"), "make",
              (("include/config/auto.conf", "CONFIG_CMD_MEMTEST=y"),
               ("include/generated/autoconf.h", "#define CONFIG_CMD_MEMTEST 1")),
              (("các Makefile", "biên dịch những file nào"),
               ("code C", "dùng những dòng nào của file"))),
        ifdef=("Cùng một lựa chọn viết theo hai cách, khi setting đang tắt",
               (("trong file",), ("trình biên dịch", "nhận được"), ("trong u-boot.bin",)),
               (("bị cắt trước khi biên dịch", "biên dịch"), ("thành số 0", "biên dịch, bỏ nhánh if (0)")),
               "chỉ có mem_test_quick()"),
        spl=("Một file .config, build hai lượt", "một file: build-orangepi_pc/.config",
             (("setting của SPL", "lượt build SPL", "dùng các setting này", "SPL", "đọc được thẻ, không ghi được"),
              ("setting của U-Boot proper", "lượt build U-Boot proper", "dùng các setting này", "U-Boot proper",
               "đọc và ghi được thẻ"))),
    ),
}


def figures(L):
    t = T[L]
    out = {}

    # screens of menuconfig
    for (name, ans), title in zip((('menu', 'main'), ('search', 'search'), ('memtest', 'memtest')), t['screens']):
        out[name] = screen(name, os.path.join(LAB, f'menuconfig-{ans}.ans'), title)

    # 1. depends on, select, imply: one row each, the setting that acts on the left
    title, rows = t['rel']
    BW, BH, RH = 320, 74, 124
    f = Fig('relations', 770, 3 * RH - 8, title)
    for i, (key, quote, left, act, right) in enumerate(rows):
        y = i * RH
        f.text(4, y + 18, key, 'tb')
        f.text(92, y + 18, quote, 't')
        for j, (x, (name, sub, state)) in enumerate(((4, left), (446, right))):
            f.rect(x, y + 30, BW, BH, 'mem' if i == 0 else 'ub')
            c = x + BW / 2
            f.text(c, y + 50, name, 'tb', 'middle')
            f.text(c, y + 68, sub, 'ts', 'middle')
            f.text(c, y + 91, state, 't', 'middle')
        f.arrow(f'M{4 + BW},{y + 30 + BH / 2:g} L444,{y + 30 + BH / 2:g}')
        f.text(385, y + 30 + BH / 2 - 8, act, 'tb', 'middle')
    out['relations'] = f.html()

    # which rule wins: every "yes" goes right, every "no" goes down
    title, yes, no, rows = t['order']
    H, STEP, LX, LW, RX, RW = 42, 66, 36, 400, 540, 226
    f = Fig('order', 770, 4 * STEP + H + 8, title)
    for i, (cond, result, cls) in enumerate(rows):
        y, last = 4 + i * STEP, i == len(rows) - 1
        mid = y + H / 2
        f.step(14, mid, i + 1)
        f.box(LX, y, LW, H, 'mem', cond)
        f.arrow(f'M{LX + LW},{mid:g} L{RX - 2},{mid:g}')
        f.rect(RX, y, RW, H, cls)
        f.text(RX + RW / 2, mid + 5, result, 'tb', 'middle')
        if not last:
            f.text((LX + LW + RX) / 2 - 3, mid - 7, yes, 'ts', 'middle')
            f.arrow(f'M{LX + LW / 2:g},{y + H} L{LX + LW / 2:g},{y + STEP - 2}')
            f.text(LX + LW / 2 + 10, y + H + 16, no, 'ts')
    out['order'] = f.html()

    # 2. the files between the defconfig and the code
    title, dfc, kc, dot, dotsub, cmd1, cmd2, gen, use = t['flow']
    f = Fig('flow', 770, 366, title)
    f.box(30, 6, 330, 50, 'mem', *dfc)
    f.box(410, 6, 330, 50, 'mem', *kc)
    f.line('M195,56 L195,78 L575,78 L575,56')
    f.arrow('M385,78 L385,108')
    f.text(397, 96, ' '.join(cmd1), 'ts')
    f.box(220, 110, 330, 54, 'ub', dot, dotsub)
    f.line('M385,164 L385,188')
    f.text(397, 180, cmd2, 'ts')
    for i, x in enumerate((30, 410)):
        c = x + 165
        f.line(f'M385,188 L{c},188')
        f.arrow(f'M{c},188 L{c},210')
        f.box(x, 212, 330, 54, 'ub', *gen[i])
        f.arrow(f'M{c},266 L{c},302')
        f.box(x, 304, 330, 54, 'mem', *use[i])
    out['flow'] = f.html()

    # #ifdef and IS_ENABLED() side by side: the file, what the compiler gets, the binary
    title, labels, acts, result = t['ifdef']
    heads = ('#ifdef', 'IS_ENABLED()')
    src = (('#ifdef CONFIG_SYS_ALT_MEMTEST', '  errs = mem_test_alt(...);', '#else',
            '  errs = mem_test_quick(...);', '#endif'),
           ('if (IS_ENABLED(CONFIG_SYS_ALT_MEMTEST))', '  errs = mem_test_alt(...);', 'else',
            '  errs = mem_test_quick(...);'))
    got = (('  errs = mem_test_quick(...);',),
           ('if (0)', '  errs = mem_test_alt(...);', 'else', '  errs = mem_test_quick(...);'))
    f = Fig('ifdef', 770, 348, title)
    rows = ((26, 102), (166, 86), (300, 40))
    for (y, h), lab in zip(rows, labels):
        for k, line in enumerate(lab):
            f.text(0, y + h / 2 + 4 + (k - (len(lab) - 1) / 2) * 16, line, 'ts')
    for i, x in enumerate((112, 448)):
        w, c = 322, x + 161
        f.text(c, 16, heads[i], 'tb', 'middle')
        for (y, h), code in zip(rows, (src[i], got[i])):
            f.rect(x, y, w, h, 'ub' if code is got[1] else 'mem')
            top = y + h / 2 + 4 - (len(code) - 1) * 9
            for k, line in enumerate(code):
                f.text(x + 14, top + k * 18, line, 'code')
        f.box(x, rows[2][0], w, rows[2][1], 'mem', result)
        for k in (0, 1):
            y0, y1 = rows[k][0] + rows[k][1], rows[k + 1][0]
            f.arrow(f'M{c},{y0} L{c},{y1 - 2}')
            f.text(c + 10, (y0 + y1) / 2 + 4, acts[i][k], 'ts')
    out['ifdef'] = f.html()

    # the two groups of lines in .config and the pass that looks at each
    title, whole, sides = t['spl']
    lines = (('CONFIG_SPL_MMC=y', '# CONFIG_SPL_MMC_WRITE is not set'), ('CONFIG_MMC=y', 'CONFIG_MMC_WRITE=y'))
    f = Fig('spl', 770, 318, title)
    f.rect(4, 4, 762, 122, 'note')
    f.text(385, 24, whole, 'tb', 'middle')
    for i, x in enumerate((20, 400)):
        group, pas, looks, prog, can = sides[i]
        w, c, cls = 350, x + 175, ('mem', 'ub')[i]
        f.rect(x, 36, w, 78, cls)
        f.text(c, 55, group, 'ts', 'middle')
        for k, line in enumerate(lines[i]):
            f.text(x + 50, 78 + k * 20, line, 'code')
        f.arrow(f'M{c},114 L{c},164')
        f.box(x, 166, w, 50, cls, pas, looks)
        f.arrow(f'M{c},216 L{c},254')
        f.rect(x, 256, w, 54, cls)
        f.text(c, 278, prog, 'tb', 'middle')
        f.text(c, 297, can, 'ts', 'middle')
    out['spl'] = f.html()
    return out


if __name__ == '__main__':
    for lang, page in PAGES.items():
        if not os.path.exists(page):
            print('skipped (missing)', os.path.relpath(page, ROOT))
            continue
        inject(page, figures(lang))
        print('updated', os.path.relpath(page, ROOT))
    touch_later([p for p in PAGES.values() if os.path.exists(p)])
