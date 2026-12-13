import pexpect, sys, re
# usage: run.py <outfile> <cmd>... ; boots qemu_arm64, stops autoboot, runs commands
out = sys.argv[1]; cmds = sys.argv[2:]
extra = []
qemu = "qemu-system-aarch64 -machine virt -cpu cortex-a57 -m 1G -nographic -bios build-qemu_arm64/u-boot.bin"
import os
if os.environ.get("QEXTRA"): qemu += " " + os.environ["QEXTRA"]
p = pexpect.spawn(qemu, cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../u-boot"), encoding="utf-8", timeout=30)
log = open(out, "w"); p.logfile_read = log
p.expect("Hit any key"); p.send("\r"); p.expect("=> ")
for c in cmds:
    p.sendline(c)
    i = p.expect(["=> ", "Hit any key", pexpect.TIMEOUT], timeout=20)
    if i == 1:
        p.send("\r"); p.expect("=> ")
p.sendcontrol('a'); p.send('x'); p.expect(pexpect.EOF)
