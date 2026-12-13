set pagination off
set confirm off
set trace-commands on
target remote :1234
break board_init_f
continue
bt
p/x $x18
break relocate_code
continue
p/x $x0
p/x ((gd_t *)$x18)->relocaddr
p/x ((gd_t *)$x18)->reloc_off
delete
symbol-file
add-symbol-file build-qemu_arm64/u-boot -o 0x7f48f000
break board_init_r
continue
bt
kill
