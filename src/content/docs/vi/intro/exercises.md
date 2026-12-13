---
draft: true
title: Bài tập
description: Hai bài tập trên qemu_arm64 dùng những gì Phần 1 đã dạy, kèm đáp án.
post: "1.7"
uboot_version: v2026.10
sidebar:
  order: 7
---

Hai bài tập trên `qemu_arm64`. Mỗi bài dùng kiến thức của vài bài trong Phần 1, nên hãy làm sau bài
1.6. Hãy tự làm trước khi mở đáp án.

## Một lệnh ghi gây crash

Ở prompt, ghi vào chính địa chỉ mà bài 1.6 đã đọc:

```
=> mw.l 0x5000000000 0
```

Trước khi xem kỹ báo cáo, hãy đoán `esr` sẽ khác với ở bài 1.6 thế nào và vì sao. Sau đó tìm hàm,
dòng code và lệnh gây lỗi, rồi đối chiếu với dòng `Code:`.

<details>
<summary>Đáp án</summary>

```
"Synchronous Abort" handler, esr 0x96000045, far 0x5000000000
elr: 000000000002089c lr : 0000000000020854 (reloc)
...
Code: 17fffff8 d1000400 710012df 54000081 (b9000034) 
```

`0x96000045` là `0x96000005` có thêm bit 6: bit "ghi chứ không phải đọc", vì `mw` là lệnh ghi.
Exception class và mã trạng thái lỗi (translation fault, level 1) vẫn như cũ.

```
$ gdb-multiarch -q -batch -ex 'info line *0x2089c' -ex 'x/i 0x2089c' build-qemu_arm64/u-boot
Line 170 of "../cmd/mem.c" starts at address 0x2089c <do_mem_mw+176> and ends at 0x208a0 <do_mem_mw+180>.
   0x2089c <do_mem_mw+176>:	str	w20, [x1]
```

Lệnh store nằm trong [`do_mem_mw()`](uboot:cmd/mem.c#L168-L170), chính là hàm của command, và
`b9000034` trong dòng `Code:` là lệnh `str` đó. `x1` trong báo cáo chứa `0x5000000000`.

</details>

## Một dòng log đến từ đâu

Tìm hàm in ra `DRAM:` trong boot log. Dừng ở đó bằng GDB và trả
lời: hàm nào gọi nó, và U-Boot đã relocate chưa? Trả lời câu thứ hai theo hai cách: từ địa chỉ GDB
dừng lại, và từ `gd->flags`.

<details>
<summary>Đáp án</summary>

`git grep -n '"DRAM:' common/` tìm ra `puts("DRAM:  ");` trong
[`announce_dram_init()`](uboot:common/board_f.c#L184-L188).

```
+break announce_dram_init
Breakpoint 1 at 0x31360: file ../common/board_f.c, line 186.
+continue

Breakpoint 1, announce_dram_init () at ../common/board_f.c:186
186		puts("DRAM:  ");
+bt
#0  announce_dram_init () at ../common/board_f.c:186
#1  initcall_run_f () at ../common/board_f.c:985
#2  board_init_f (boot_flags=<optimized out>) at ../common/board_f.c:1081
#3  0x00000000000032e0 in _main () at ../arch/arm/lib/crt0_64.S:98
+p/x $pc
$1 = 0x31360
+p/x ((gd_t *)$x18)->flags & 1
$2 = 0x0
```

Đây là một trong các init call mà `board_init_f()` chạy, và đã được inline vào hàm đó giống
`initf_dm()` ở bài 1.6. U-Boot chưa relocate: `pc` là một địa chỉ link trong flash, breakpoint vẫn
trúng dù chưa nạp symbol ở offset nào, và `GD_FLG_RELOC` (bit 0) chưa được bật.

</details>

Phần 2 giải thích build quyết định những gì được đưa vào file binary này, bắt đầu từ Kconfig.
