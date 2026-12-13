set pagination off
set confirm off
echo +target remote :1234\n
target remote :1234
echo +display/i $pc\n
display/i $pc
echo +stepi\n
stepi
echo +stepi\n
stepi
echo +stepi 3\n
stepi 3
echo +x/6i $pc\n
x/6i $pc
echo +info symbol _TEXT_BASE\n
info symbol _TEXT_BASE
echo +x/2i &_TEXT_BASE\n
x/2i &_TEXT_BASE
echo +x/gx &_TEXT_BASE\n
x/gx &_TEXT_BASE
echo +break lowlevel_init\n
break lowlevel_init
echo +continue\n
continue
echo +bt\n
bt
echo +nexti\n
nexti
echo +nexti\n
nexti
echo +nexti\n
nexti
echo +bt\n
bt
echo +break initf_dm\n
break initf_dm
echo +continue\n
continue
echo +bt\n
bt
echo +info frame\n
info frame
