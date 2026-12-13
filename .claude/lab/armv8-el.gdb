set pagination off
set confirm off
target remote :1234
info registers cpsr
break pie_fixup_done
continue
stepi 2
x/i $pc
p/x $x1
