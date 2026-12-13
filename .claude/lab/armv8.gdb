set pagination off
set confirm off
echo +target remote :1234\n
target remote :1234
echo +info registers pc cpsr\n
info registers pc cpsr
echo +x/4i $pc\n
x/4i $pc
echo +break apply_core_errata\n
break apply_core_errata
echo +continue\n
continue
echo +info registers x0 x1 x9 VBAR_EL1 CPACR_EL1\n
info registers x0 x1 x9 VBAR_EL1 CPACR_EL1
echo +x/6i $pc\n
x/6i $pc
echo +stepi 2\n
stepi 2
echo +p/x $x0\n
p/x $x0
echo +stepi\n
stepi
echo +p/x $x0\n
p/x $x0
echo +stepi\n
stepi
echo +p/x $x0\n
p/x $x0
echo +p/x $x29\n
p/x $x29
echo +p/x $x30\n
p/x $x30
echo +break _main\n
break _main
echo +continue\n
continue
echo +p/x $sp\n
p/x $sp
echo +x/12i $pc\n
x/12i $pc
echo +break board_init_f\n
break board_init_f
echo +continue\n
continue
echo +info registers x0 x18 x29 x30 sp\n
info registers x0 x18 x29 x30 sp
echo +x/i $x30 - 4\n
x/i $x30 - 4
