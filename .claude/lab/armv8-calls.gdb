set pagination off
set confirm off
echo +target remote :1234\n
target remote :1234
echo +break apply_core_errata\n
break apply_core_errata
echo +continue\n
continue
echo +stepi\n
stepi
echo +p/x $x29\n
p/x $x29
echo +p/x $x30\n
p/x $x30
echo +break board_init_f\n
break board_init_f
echo +continue\n
continue
echo +info registers x0 x18 x29 x30 sp\n
info registers x0 x18 x29 x30 sp
echo +x/i $x30 - 4\n
x/i $x30 - 4
