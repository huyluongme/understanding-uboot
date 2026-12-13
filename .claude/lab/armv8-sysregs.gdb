set pagination off
set confirm off
echo +target remote :1234\n
target remote :1234
echo +break apply_core_errata\n
break apply_core_errata
echo +continue\n
continue
echo +info registers x1 x9 VBAR_EL1 CPACR_EL1\n
info registers x1 x9 VBAR_EL1 CPACR_EL1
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
