import pexpect, sys, os
# usage: qemu-arm-run.py <outfile> [--autoboot] <cmd>...
# Boots qemu_arm (-m 1G) from u-boot/, stops autoboot with a key (unless --autoboot),
# runs the commands at the prompt and quits QEMU. Env QEXTRA adds QEMU options.
out = sys.argv[1]; cmds = sys.argv[2:]
autoboot = False
if cmds and cmds[0] == "--autoboot":
    autoboot = True; cmds = cmds[1:]
qemu = "qemu-system-arm -machine virt -m 1G -nographic -bios build-qemu_arm/u-boot.bin"
if os.environ.get("QEXTRA"): qemu += " " + os.environ["QEXTRA"]
p = pexpect.spawn(qemu, cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../u-boot"),
                  encoding="utf-8", timeout=60)
log = open(out, "w"); p.logfile_read = log
p.expect("Hit any key")
if not autoboot:
    p.send("\r")
p.expect("=> ")
for c in cmds:
    p.sendline(c)
    i = p.expect(["=> ", "Hit any key", pexpect.TIMEOUT], timeout=30)
    if i == 1:
        p.send("\r"); p.expect("=> ")
p.sendcontrol('a'); p.send('x'); p.expect(pexpect.EOF)
