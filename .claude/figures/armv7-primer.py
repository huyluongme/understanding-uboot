# Old ARMv8 figure, now for post 3.1 (boot-flow/armv7-primer), to be redrawn for Armv7.
# Generates the inline SVG figure. Usage: armv8-primer.py <en|vi>
# The EL that U-Boot starts in under each QEMU option was read with GDB at _start
# (cpsr, .claude/lab/armv8-el.txt). Where U-Boot runs on real boards: doc/arch/arm64.rst.
import sys
L = sys.argv[1]
T = {
 'en': dict(
   label="AArch64 exception levels and where U-Boot runs",
   up="exception", down="eret",
   roles=["secure monitor (TF-A BL31)", "hypervisor", "OS kernel", "applications"],
   ub=[("U-Boot as the first firmware", "QEMU: -machine virt,secure=on"),
       ("U-Boot after TF-A (BL33)", "QEMU: -machine virt,virtualization=on"),
       ("U-Boot in this handbook's lab", "QEMU: -machine virt")],
   cap="A higher EL has more privilege. Code moves up only by taking an exception and comes back "
       "down with <code>eret</code>. The blue boxes are where U-Boot starts, depending on what ran "
       "before it; the QEMU options give each case in the lab.",
 ),
 'vi': dict(
   label="Các exception level của AArch64 và nơi U-Boot chạy",
   up="exception", down="eret",
   roles=["secure monitor (TF-A BL31)", "hypervisor", "kernel của OS", "ứng dụng"],
   ub=[("U-Boot là firmware đầu tiên", "QEMU: -machine virt,secure=on"),
       ("U-Boot chạy sau TF-A (BL33)", "QEMU: -machine virt,virtualization=on"),
       ("U-Boot trong lab của handbook", "QEMU: -machine virt")],
   cap="EL càng cao thì càng nhiều quyền. Code chỉ đi lên bằng cách nhận một exception và đi "
       "xuống bằng <code>eret</code>. Các ô màu xanh là nơi U-Boot bắt đầu chạy, tùy vào thứ chạy "
       "trước nó; option QEMU cho từng trường hợp trong lab.",
 ),
}[L]

W, H = 700, 272
ROW_Y = [10, 74, 138, 202]
ROW_H = 56
out = [f'<figure class="figure"><svg viewBox="0 0 {W} {H}" role="img" aria-label="{T["label"]}">',
       '<defs><marker id="ah5" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
       'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs>']

# Arrows on the left: up by taking an exception, down with eret.
top, bot = ROW_Y[0] + 4, ROW_Y[-1] + ROW_H - 4
out.append(f'<path d="M24,{bot} L24,{top}" class="ln" marker-end="url(#ah5)"/>')
out.append(f'<path d="M56,{top} L56,{bot}" class="ln" marker-end="url(#ah5)"/>')
mid = (top + bot) / 2
out.append(f'<text x="14" y="{mid:g}" transform="rotate(-90 14 {mid:g})" text-anchor="middle" class="ts">{T["up"]}</text>')
out.append(f'<text x="70" y="{mid:g}" transform="rotate(90 70 {mid:g})" text-anchor="middle" class="ts mono">{T["down"]}</text>')

for i, y in enumerate(ROW_Y):
    el = 3 - i
    out.append(f'<rect x="84" y="{y}" width="604" height="{ROW_H}" rx="6" class="mem"/>')
    out.append(f'<text x="100" y="{y + ROW_H/2 + 5:g}" class="tb">EL{el}</text>')
    out.append(f'<text x="146" y="{y + ROW_H/2 + 5:g}" class="t">{T["roles"][i]}</text>')
    if i < 3:
        name, qemu = T["ub"][i]
        out.append(f'<rect x="400" y="{y + 6}" width="280" height="{ROW_H - 12}" rx="6" class="ub"/>')
        out.append(f'<text x="412" y="{y + 25}" class="t">{name}</text>')
        out.append(f'<text x="412" y="{y + 42}" class="ts mono">{qemu}</text>')

out.append(f'</svg><figcaption>{T["cap"]}</figcaption></figure>')
print(''.join(out))
