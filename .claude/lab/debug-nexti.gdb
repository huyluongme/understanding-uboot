set pagination off
set confirm off
echo +target remote :1234\n
target remote :1234
echo +break *0xe8\n
break *0xe8
echo +continue\n
continue
echo +x/i $pc\n
x/i $pc
echo +nexti\n
nexti
echo +x/i $pc\n
x/i $pc
echo +p/x $x0\n
p/x $x0
echo +info registers pc cpsr\n
info registers pc cpsr
echo +p/x $x30\n
p/x $x30
echo +advance *0xec\n
advance *0xec
echo +x/i $pc\n
x/i $pc
echo +break board_init_f\n
break board_init_f
echo +continue\n
continue
echo +x/3i $pc\n
x/3i $pc
