"""Figures for section 1.3 (intro/first-boot), English and Vietnamese.

Run from anywhere:  python3 .claude/figures/first-boot.py
It fills the <figure class="figure" data-fig="..."></figure> placeholders in both pages.

Where the numbers come from (qemu_arm, v2026.10 build of 2026-12-13, captures in .claude/lab/
first-boot-arm.txt and first-boot-arm-autoboot.txt, taken 2026-12-14):
- log: order of the lines from the capture. Banner and DRAM are printed in board_init_f
  (display_options, announce_dram_init in common/board_f.c, before setup_reloc). malloc, Core,
  Flash, env, In/Out/Err come from board_init_r (common/board_r.c init list), USB from
  board_late_init() in board/emulation/qemu-arm/qemu-arm.c, Net from initr_net, the countdown from
  main_loop/autoboot.
- autoboot: bootdelay=2, bootcmd "bootflow scan -lb", boot_targets "qfw usb scsi virtio nvme dhcp"
  (printenv in the capture).
- env: CONFIG_ENV_ADDR 0x4000000, env sectors 0x4000000-0x403ffff (flinfo RO), default env built
  in (env_import / env_set_default), "Environment size: 471/262140".
- map: device addresses from the dm tree names (pl011@9000000, pl031@9010000, fw-cfg@9020000,
  virtio_mmio@a000000, pcie@10000000, flash@0), bank 2 at 0x04000000 (flinfo), RAM
  0x40000000-0x7fffffff (bdinfo), DTB at 0x40000000 (md.l: d00dfeed), heap 0x7e686000-0x7f6c6000
  (boot log), relocaddr 0x7f6c6000 (bdinfo), mw.l 0x42000000 sticks, mw.l 0 does not.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figlib import Fig, inject, touch_later  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PAGES = {
    'en': os.path.join(ROOT, 'src/content/docs/intro/first-boot.md'),
    'vi': os.path.join(ROOT, 'src/content/docs/vi/intro/first-boot.md'),
}

LOG = ('U-Boot 2026.10 (...)', 'DRAM:  1 GiB', None, 'using memory ... for malloc()',
       'Core:  51 devices, 14 uclasses', 'Flash: 64 MiB', '*** Warning - bad CRC ...',
       'In: / Out: / Err:', 'No USB controllers found', 'Net:   eth0: virtio-net#32',
       'Hit any key to stop autoboot')

T = {
    'en': dict(
        log=("What U-Boot does while it prints the boot log", "U-Boot", "the log shows",
             ("print the banner", "read the RAM size", "copy itself near the top of RAM",
              "set up the heap", "start the driver model", "find the flash",
              "load the environment", "set up the console", "start USB",
              "find the network card", "count down bootdelay"),
             "(nothing)", "runs from flash", "runs from RAM", "relocation"),
        auto=("What happens when the countdown ends", ("count down", "bootdelay = 2"),
              "key pressed?", "yes", "no", "prompt =>",
              ("run bootcmd", "bootflow scan -lb"), ("try the next bootdev", "from boot_targets"),
              "qfw, usb, scsi, virtio, nvme, dhcp", "OS found?", "boot the OS", "bootdevs left?"),
        env=("Where the environment lives", ("u-boot.bin", "default environment"),
             ("flash bank 2, 0x04000000", "saved copy and its CRC"), "CRC good?", "yes", "no",
             ("RAM", "the copy commands use"), "printenv, setenv, $name", "saveenv",
             "at start-up"),
        map=("The address range of the virt machine", "RAM, 1 GiB",
             ("U-Boot (the copy)",), ("heap",), ("free RAM",), ("device tree from QEMU",),
             "device registers",
             (("PCIe", "0x10000000"), ("virtio", "0x0a000000"), ("fw-cfg", "0x09020000"),
              ("RTC (pl031)", "0x09010000"), ("UART (pl011)", "0x09000000")),
             ("flash bank 2", "environment"), ("flash bank 1", "u-boot.bin"),
             ("mw.l 0x42000000", "the value stays"), ("mw.l 0", "nothing changes")),
    ),
    'vi': dict(
        log=("U-Boot làm gì trong lúc in boot log", "U-Boot", "log hiện ra",
             ("in banner", "đọc dung lượng RAM", "tự copy mình lên gần đỉnh RAM",
              "dựng heap", "khởi động driver model", "dò flash",
              "nạp environment", "dựng console", "khởi động USB",
              "dò card mạng", "đếm ngược bootdelay"),
             "(không in gì)", "chạy từ flash", "chạy từ RAM", "relocation"),
        auto=("Chuyện gì xảy ra khi đếm ngược xong", ("đếm ngược", "bootdelay = 2"),
              "có phím bấm?", "có", "không", "prompt =>",
              ("chạy bootcmd", "bootflow scan -lb"), ("thử bootdev kế tiếp", "theo boot_targets"),
              "qfw, usb, scsi, virtio, nvme, dhcp", "tìm thấy OS?", "boot OS", "còn bootdev?"),
        env=("Environment nằm ở đâu", ("u-boot.bin", "environment mặc định"),
             ("flash bank 2, 0x04000000", "bản đã lưu và CRC"), "CRC đúng?", "có", "không",
             ("RAM", "bản mà các command dùng"), "printenv, setenv, $name", "saveenv",
             "lúc khởi động"),
        map=("Dải địa chỉ của máy virt", "RAM, 1 GiB",
             ("U-Boot (bản copy)",), ("heap",), ("RAM trống",), ("device tree của QEMU",),
             "thanh ghi thiết bị",
             (("PCIe", "0x10000000"), ("virtio", "0x0a000000"), ("fw-cfg", "0x09020000"),
              ("RTC (pl031)", "0x09010000"), ("UART (pl011)", "0x09000000")),
             ("flash bank 2", "environment"), ("flash bank 1", "u-boot.bin"),
             ("mw.l 0x42000000", "giá trị được giữ"), ("mw.l 0", "không đổi gì")),
    ),
}


def figures(L):
    t = T[L]
    out = {}

    # 1. the boot log: one step per line, in order, with where U-Boot runs
    r = t['log']
    title, head_l, head_r, steps, nothing, in_flash, in_ram, reloc = r
    RH, GAP = 30, 14
    TOP = 30
    BX, BW = 160, 270
    f = Fig('log', 770, TOP + len(steps) * (RH + GAP) + 4, title)
    f.text(BX + BW / 2, 16, head_l, 'ts', 'middle'); f.text(466, 16, head_r, 'ts')
    ys = [TOP + i * (RH + GAP) for i in range(len(steps))]
    for i, (y, s) in enumerate(zip(ys, steps)):
        f.box(BX, y, BW, RH, 'run' if i == 2 else 'ub', s)
        if i:
            f.arrow(f'M{BX + BW / 2},{ys[i - 1] + RH} L{BX + BW / 2},{y - 2}')
        line = LOG[i]
        f.arrow(f'M{BX + BW},{y + RH / 2} L{458},{y + RH / 2}', dash=True)
        f.text(466, y + RH / 2 + 5, line if line else nothing, 'ts mono' if line else 'ts')
    # where U-Boot runs: brackets on the left
    def bracket(y0, y1, label):
        f.line(f'M{BX - 12},{y0} L{BX - 20},{y0} L{BX - 20},{y1} L{BX - 12},{y1}')
        f.text(BX - 28, (y0 + y1) / 2 + 4, label, 'ts', 'end')
    bracket(ys[0] + 2, ys[1] + RH - 2, in_flash)
    f.text(BX - 28, ys[2] + RH / 2 + 4, reloc, 'ta', 'end')
    bracket(ys[3] + 2, ys[-1] + RH - 2, in_ram)
    out['log'] = f.html()

    # 2. autoboot as a yes/no flowchart
    r = t['auto']
    (title, count, key, yes, no, prompt, runcmd, nextdev, targets, found, boot, left) = r
    f = Fig('autoboot', 700, 466, title)
    MX, MW, H = 160, 200, 50
    RX, RW = 470, 170
    f.box(MX, 10, MW, H, 'ub', *count)
    f.arrow(f'M{MX + MW / 2},{10 + H} L{MX + MW / 2},{88}')
    f.hexagon(MX, 90, MW, H, 'mem', key)
    f.arrow(f'M{MX + MW},{115} L{RX - 2},{115}'); f.text((MX + MW + RX) / 2, 108, yes, 'ts', 'middle')
    f.box(RX, 90, RW, H, 'ub', prompt)
    f.arrow(f'M{MX + MW / 2},{90 + H} L{MX + MW / 2},{168}'); f.text(MX + MW / 2 + 8, 158, no, 'ts')
    f.box(MX, 170, MW, H, 'ub', *runcmd)
    f.arrow(f'M{MX + MW / 2},{170 + H} L{MX + MW / 2},{248}')
    f.box(MX, 250, MW, H, 'ub', *nextdev)
    f.text(MX + MW + 14, 280, targets, 'ts mono')
    f.arrow(f'M{MX + MW / 2},{250 + H} L{MX + MW / 2},{328}')
    f.hexagon(MX, 330, MW, H, 'mem', found)
    f.arrow(f'M{MX + MW},{355} L{RX - 2},{355}'); f.text((MX + MW + RX) / 2, 348, yes, 'ts', 'middle')
    f.box(RX, 330, RW, H, 'os', boot)
    f.arrow(f'M{MX + MW / 2},{330 + H} L{MX + MW / 2},{408}'); f.text(MX + MW / 2 + 8, 398, no, 'ts')
    f.hexagon(MX, 410, MW, H, 'mem', left)
    # yes: back up to "try the next bootdev"
    f.arrow(f'M{MX},{435} L{MX - 50},{435} L{MX - 50},{275} L{MX - 2},{275}')
    f.text(MX - 58, 360, yes, 'ts', 'end')
    f.arrow(f'M{MX + MW},{435} L{RX - 2},{435}'); f.text((MX + MW + RX) / 2, 428, no, 'ts', 'middle')
    f.box(RX, 410, RW, H, 'ub', prompt)
    out['autoboot'] = f.html()

    # 3. the environment: default in u-boot.bin, saved copy in flash, working copy in RAM
    r = t['env']
    (title, dflt, saved, crc, yes, no, ram, cmds, save, startup) = r
    f = Fig('env', 770, 270, title)
    f.box(0, 110, 190, 56, 'memry', *saved)
    f.arrow('M190,138 L278,138')
    f.text(234, 130, startup, 'ts', 'middle')
    f.hexagon(280, 113, 150, 50, 'mem', crc)
    f.arrow('M430,138 L518,138'); f.text(474, 131, yes, 'ts', 'middle')
    f.box(520, 100, 240, 76, 'ub', *ram)
    f.text(668, 196, cmds, 'ts mono', 'middle')
    f.arrow('M355,113 L355,72'); f.text(363, 96, no, 'ts')
    f.box(275, 14, 160, 56, 'ub', *dflt)
    f.arrow('M435,42 L640,42 L640,98')
    # saveenv: RAM back to flash
    f.arrow('M560,176 L560,240 L95,240 L95,168')
    f.text(330, 258, save, 'tb', 'middle')
    out['env'] = f.html()

    # 4. the address range of virt: RAM, device registers, flash; where mw works
    r = t['map']
    (title, ramt, ub, heap, free, dtb, regs, devs, bank2, bank1, mw_ram, mw_fl) = r
    f = Fig('map', 770, 476, title)
    MX, MW = 250, 270
    AX = MX + MW + 10
    # RAM
    f.box(MX, 10, MW, 206, 'memry', top=ramt)
    f.box(MX + 12, 32, MW - 24, 26, 'ub', ub[0], small=True)
    f.box(MX + 12, 60, MW - 24, 26, 'ub', heap[0], small=True)
    f.box(MX + 12, 88, MW - 24, 84, 'mem', free[0], small=True)
    f.box(MX + 12, 176, MW - 24, 30, 'mem', dtb[0], small=True)
    for y, a in ((18, '0x7fffffff'), (58, '0x7f6c6000'), (86, '0x7e686000'), (142, '0x42000000'),
                 (214, '0x40000000')):
        f.addr(AX, y, a)
    f.line(f'M{MX + 12},138 L{MX + MW - 12},138', dash=True)
    f.vdots(MX + MW / 2, 234)
    # device registers
    f.box(MX, 242, MW, 142, 'ctrl', top=regs)
    for i, (name, adr) in enumerate(devs):
        y = 266 + i * 23
        f.box(MX + 12, y, MW - 24, 21, 'mem', name, small=True)
        f.addr(AX, y + 21, adr)
    f.vdots(MX + MW / 2, 400)
    # flash: bank 2 above bank 1
    f.box(MX, 406, MW, 32, 'memry', f'{bank2[0]}: {bank2[1]}', small=True)
    f.addr(AX, 438, '0x04000000')
    f.box(MX, 440, MW, 32, 'memry', f'{bank1[0]}: {bank1[1]}', small=True)
    f.addr(AX, 472, '0x00000000')
    # the two writes
    f.text(10, 134, mw_ram[0], 't mono'); f.text(10, 152, mw_ram[1], 'ts')
    f.arrow(f'M150,138 L{MX + 10},138')
    f.text(10, 452, mw_fl[0], 't mono'); f.text(10, 470, mw_fl[1], 'ts')
    f.arrow(f'M80,456 L{MX - 2},456')
    out['map'] = f.html()
    return out


if __name__ == '__main__':
    for lang, page in PAGES.items():
        if not os.path.exists(page):
            print('skipped (missing)', os.path.relpath(page, ROOT))
            continue
        inject(page, figures(lang))
        print('updated', os.path.relpath(page, ROOT))
    touch_later([p for p in PAGES.values() if os.path.exists(p)])
