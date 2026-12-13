set pagination off
set confirm off
target remote :1234
p/x $SCTLR_EL1
p/x $SCTLR_EL1 & 0x1005
break relocate_code
continue
p/x $SCTLR_EL1 & 0x1005
delete
symbol-file
add-symbol-file build-qemu_arm64/u-boot -o 0x7f48f000
break main_loop
continue
p/x $SCTLR_EL1
p/x $SCTLR_EL1 & 0x1005
p/x $VBAR_EL1
info registers cpsr
