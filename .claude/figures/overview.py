# Generates the inline SVG figure for post 3.1 (boot-flow/overview). Usage: overview.py <en|vi>
# Values: qemu_arm64 at v2026.10, -m 1G, read from gd with GDB at relocate_code
# (.claude/lab/overview-gdb.txt) and from bdinfo (.claude/lab/qemu-bdinfo.txt).
import sys
L = sys.argv[1]
T = {
 'en': dict(
   title="qemu_arm64: what moves during relocation",
   flash="Flash", flashsub="writes do not stick",
   img=("0x00000000", "U-Boot as linked"),
   dram="DRAM",
   rows=[("0x7fde0000", "page tables"), ("0x7f5e0000", "frame buffer"),
         ("0x7f48f000", "U-Boot code, data, BSS"), ("0x7e44f000", "malloc heap"),
         ("0x7e44ed80", "gd, bd"), ("0x7e34ed80", "device tree copy"),
         ("0x7e32dff0", "stack, grows down")],
   osrow=("0x40400000", "free for kernel, DTB, initramfs"),
   early=("0x401fddf0", "early stack and gd"),
   steps=("board_init_f copies gd to the place it planned for it (setup_reloc).",
          "relocate_code copies the image and fixes the pointers in it."),
   note="qemu_arm64, QEMU virt with 1 GiB, values read with GDB at relocate_code. Not to scale.",
 ),
 'vi': dict(
   title="qemu_arm64: những gì được dời đi khi relocation",
   flash="Flash", flashsub="ghi vào không có tác dụng",
   img=("0x00000000", "U-Boot ở địa chỉ link"),
   dram="DRAM",
   rows=[("0x7fde0000", "page table"), ("0x7f5e0000", "frame buffer"),
         ("0x7f48f000", "code, data, BSS của U-Boot"), ("0x7e44f000", "heap của malloc"),
         ("0x7e44ed80", "gd, bd"), ("0x7e34ed80", "bản sao device tree"),
         ("0x7e32dff0", "stack, mọc xuống dưới")],
   osrow=("0x40400000", "để trống cho kernel, DTB, initramfs"),
   early=("0x401fddf0", "stack và gd ban đầu"),
   steps=("board_init_f copy gd sang chỗ mới đã tính sẵn (setup_reloc).",
          "relocate_code copy image và sửa các con trỏ bên trong."),
   note="qemu_arm64, QEMU virt với 1 GiB, giá trị đọc bằng GDB tại relocate_code. Hình không theo tỉ lệ.",
 ),
}[L]

def row(x, y, w, h, cls, addr, label, bold=False):
    tc = 'tb' if bold else 't'
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" class="{cls}"/>'
            f'<text x="{x+10}" y="{y+h/2+4:g}" class="ts mono">{addr}</text>'
            f'<text x="{x+104}" y="{y+h/2+5:g}" class="{tc}">{label}</text>')

def step(x, y, n):
    return (f'<circle cx="{x}" cy="{y}" r="9" class="step"/>'
            f'<text x="{x}" y="{y+4}" text-anchor="middle" class="stept">{n}</text>')

DX, DW, H, S = 400, 350, 28, 34       # DRAM column x, width, row height, row pitch
o = [f'<figure class="figure"><svg viewBox="0 0 770 400" role="img" aria-label="{T["title"]}">',
     '<defs><marker id="ah1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
     'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs>']

# flash
o.append(f'<text x="20" y="30" class="tb">{T["flash"]}</text>')
o.append('<rect x="20" y="40" width="210" height="100" rx="6" class="mem"/>')
o.append(f'<rect x="30" y="50" width="190" height="44" rx="6" class="ub"/>'
         f'<text x="40" y="67" class="ts mono">{T["img"][0]}</text>'
         f'<text x="40" y="85" class="t">{T["img"][1]}</text>')
o.append(f'<text x="30" y="128" class="ts">{T["flashsub"]}</text>')

# DRAM
o.append(f'<text x="{DX}" y="30" class="tb">{T["dram"]}</text>'
         f'<text x="{DX+50}" y="30" class="ts mono">0x40000000 – 0x7fffffff</text>')
o.append(f'<rect x="{DX}" y="40" width="{DW}" height="350" rx="6" class="mem"/>')
y0 = 50
for i, (a, lab) in enumerate(T['rows']):
    o.append(row(DX+10, y0+i*S, DW-20, H, 'ub', a, lab, bold=(i == 2)))
o.append(f'<text x="{DX+DW/2:g}" y="304" text-anchor="middle" class="ts">⋮</text>')
o.append(row(DX+10, 312, DW-20, H, 'os', *T['osrow']))
o.append(row(DX+10, 350, DW-20, H, 'ub', *T['early']))

# 1: gd copy (early gd -> new gd), drawn on the left side of the DRAM column
gy = y0 + 4*S + H/2
o.append(f'<path d="M{DX+10},{350+H/2:g} L{DX-30},{350+H/2:g} L{DX-30},{gy:g} L{DX+8},{gy:g}" '
         f'class="ln" marker-end="url(#ah1)"/>')
o.append(step(DX-30, 280, 1))
# 2: code copy (flash image -> relocated U-Boot)
cy = y0 + 2*S + H/2
o.append(f'<path d="M220,72 C300,72 330,{cy:g} {DX+8},{cy:g}" class="ln" marker-end="url(#ah1)"/>')
o.append(step(300, 98, 2))

o.append('</svg><figcaption><ol>' + ''.join(f'<li>{s}</li>' for s in T['steps']) + '</ol>'
         + T['note'] + '</figcaption></figure>')
print(''.join(o))
