import pexpect, sys, time
import os
U = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../u-boot")
q = pexpect.spawn("qemu-system-aarch64 -machine virt -cpu cortex-a57 -m 1G -nographic -bios build-qemu_arm64/u-boot.bin -s", cwd=U, encoding="utf-8", timeout=30)
q.logfile_read = open(sys.argv[2], "w")
q.expect("Hit any key"); q.send("\r"); q.expect("=> ")
g = pexpect.spawn("gdb-multiarch -q -nx build-qemu_arm64/u-boot", cwd=U, encoding="utf-8", timeout=30)
g.logfile_read = open(sys.argv[1], "w")
g.expect(r"\(gdb\) ")
def cmd(c, wait=r"\(gdb\) "):
    g.sendline(c); g.expect(wait)
for c in ["set pagination off", "set confirm off", "set width 0", "target remote :1234", "symbol-file",
          "add-symbol-file build-qemu_arm64/u-boot -o 0x7f48f000", "break do_sync"]:
    cmd(c)
g.sendline("continue"); g.expect("Continuing")
time.sleep(0.5)
q.sendline("md.l 0x5000000000 1")
g.expect(r"\(gdb\) ")
for c in sys.argv[3:]:
    cmd(c)
g.sendline("kill"); g.sendline("quit")
q.terminate(force=True)
