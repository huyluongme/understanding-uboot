set pagination off
set confirm off
target remote :1234
break relocate_code
continue
set $g = (gd_t *)$x18
print/x $g->ram_top
print/x $g->arch.tlb_addr
print/x $g->arch.tlb_size
print/x $g->video_top
print/x $g->video_bottom
print/x $g->relocaddr
print/x $g->mon_len
print/x $g->bd
print/x $g->new_gd
print/x $g->fdt_blob
print/x $g->start_addr_sp
kill
quit
