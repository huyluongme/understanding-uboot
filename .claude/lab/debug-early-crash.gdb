set pagination off
set confirm off
echo +target remote :1234\n
target remote :1234
echo +break do_sync\n
break do_sync
echo +continue\n
continue
echo +p/x pt_regs->esr\n
p/x pt_regs->esr
echo +info line *pt_regs->elr\n
info line *pt_regs->elr
echo +p efi_gd\n
p efi_gd
echo +p/x $x18\n
p/x $x18
echo +next\n
next
echo +p/x $x18\n
p/x $x18
echo +continue\n
continue
echo +p/x pt_regs->esr\n
p/x pt_regs->esr
echo +info line *pt_regs->elr\n
info line *pt_regs->elr
echo +p/x pt_regs->regs[18]\n
p/x pt_regs->regs[18]
echo +x/i pt_regs->elr\n
x/i pt_regs->elr
