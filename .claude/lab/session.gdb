set pagination off
set confirm off
target remote :1234
info registers pc
break board_init_f
continue
bt
info registers x18 sp
print *(gd_t *)$x18
print/x ((gd_t *)$x18)->flags
break relocate_code
continue
bt
info registers x0 sp x18
print/x ((gd_t *)$x18)->relocaddr
print/x ((gd_t *)$x18)->reloc_off
print/x ((gd_t *)$x18)->start_addr_sp
print/x ((gd_t *)$x18)->new_gd
add-symbol-file build-qemu_arm64/u-boot -o 0x7f48f000
break *(0x7f48f000 + (unsigned long)&board_init_r)
continue
bt
info registers pc x0 x1 sp x18
print/x ((gd_t *)$x18)->flags
print/x ((gd_t *)$x18)->relocaddr
kill
quit
