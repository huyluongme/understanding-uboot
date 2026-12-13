set pagination off
set confirm off
echo +target remote :1234\n
target remote :1234
echo +break announce_dram_init\n
break announce_dram_init
echo +continue\n
continue
echo +bt\n
bt
echo +p/x $pc\n
p/x $pc
echo +p/x ((gd_t *)$x18)->flags & 1\n
p/x ((gd_t *)$x18)->flags & 1
