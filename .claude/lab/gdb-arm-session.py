import os, pexpect, sys, time
# sess.py <port> <bin> <elf> <stopped:0/1> <out> <cmd>...   "QEMU:text" types at the U-Boot prompt after continue
port, binf, elf, stopped, out = sys.argv[1:6]
U = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../u-boot")
q = pexpect.spawn(f"qemu-system-arm -machine virt -m 1G -nographic -bios {binf} -gdb tcp::{port}" + (" -S" if stopped == "1" else ""), cwd=U, encoding="utf-8", timeout=20)
q.logfile_read = open(out + ".ser", "w")
if stopped == "0":
    q.expect("Hit any key"); q.send("\r"); q.expect("=> ")
else: time.sleep(.5)
g = pexpect.spawn(f"gdb-multiarch -q -nx {elf}", cwd=U, encoding="utf-8", timeout=15, dimensions=(60, 250))
g.logfile_read = open(out, "w")
g.expect(r"\(gdb\) ")
def cmd(c):
    g.sendline(c)
    while g.expect([r"\(gdb\) $", r"\(y or n\) "]) == 1: g.sendline("y")
try:
    for c in ["set pagination off", "set style enabled off", "set width 0", f"target remote :{port}"] + sys.argv[6:]:
        if c.startswith("QEMU:"):
            g.sendline("continue"); g.expect("Continuing"); time.sleep(.4); q.sendline(c[5:]); g.expect(r"\(gdb\) ")
        else: cmd(c)
except pexpect.TIMEOUT: print("TIMEOUT", out, c)
time.sleep(.3)
try: q.read_nonblocking(4000, .3)
except Exception: pass
g.terminate(force=True); q.terminate(force=True)
