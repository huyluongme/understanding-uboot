import pexpect, sys
out, img = sys.argv[1], sys.argv[2]; cmds = sys.argv[3:]
p = pexpect.spawn(f"qemu-system-arm -M orangepi-pc -nographic -drive if=sd,format=raw,file={img}", encoding="utf-8", timeout=60)
log = open(out, "w"); p.logfile_read = log
p.expect("Hit any key"); p.send("\r"); p.expect("=> ")
for c in cmds:
    p.sendline(c); p.expect("=> ", timeout=20)
p.sendcontrol('a'); p.send('x'); p.expect(pexpect.EOF)
