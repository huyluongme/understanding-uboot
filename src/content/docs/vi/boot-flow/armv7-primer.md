---
draft: true
title: ARMv8 tối thiểu để đọc U-Boot
description: Các thanh ghi, exception level, lệnh và thanh ghi hệ thống của AArch64 mà code khởi động của U-Boot dùng tới, chạy thử trên qemu_arm64.
post: "3.2"
uboot_version: v2026.10
sidebar:
  order: 2
---

[Bài 1.3](/understanding-uboot/vi/intro/first-boot/) đọc hai word trong flash ở `0x100` và nói rằng đó
là lệnh của chính U-Boot:

```
=> md.l 0x100 2
00000100: d344fc00 92402c00                    ..D..,@.
```

Một disassembler sẽ dịch ngược chúng thành lệnh. Toolchain cross-compile ở
[bài 1.2](/understanding-uboot/vi/intro/lab-setup/) có sẵn một cái, `objdump`. Chạy nó trên file ELF của
bản build `qemu_arm64`, từ thư mục `u-boot/`:

```
$ aarch64-linux-gnu-objdump -d --start-address=0xf8 --stop-address=0x114 build-qemu_arm64/u-boot
...
00000000000000f8 <apply_core_errata>:
  f8:	aa1e03fd 	mov	x29, x30
  fc:	d5380000 	mrs	x0, midr_el1
 100:	d344fc00 	lsr	x0, x0, #4
 104:	92402c00 	and	x0, x0, #0xfff
 108:	f1340c1f 	cmp	x0, #0xd03
 10c:	54000100 	b.eq	12c <apply_a53_core_errata>  // b.none
 110:	d5380000 	mrs	x0, midr_el1
```

Mỗi dòng gồm địa chỉ, mã máy của lệnh và chính lệnh đó. Lệnh nào cũng dài đúng bốn byte, nên `md.l`
hiện mỗi word là một lệnh: `lsr x0, x0, #4` và `and x0, x0, #0xfff`. Chúng nằm trong
[`apply_core_errata`](uboot:arch/arm/cpu/armv8/start.S#L212-L224) của `start.S`, đoạn U-Boot hỏi
CPU xem mình đang chạy trên core nào để né các lỗi phần cứng đã biết (errata) của Cortex-A53 và
A57.

Bảy dòng này đã chứa phần lớn những gì bài này nói tới: thanh ghi đa dụng (`x0`, `x29`, `x30`), một
lần đọc thanh ghi hệ thống (`mrs`), phép tính, một phép so sánh và một lệnh nhảy có điều kiện. Phần
2 đọc từng dòng code khởi động của U-Boot, tức là những đoạn chạy trước khi có C:
[`start.S`](uboot:arch/arm/cpu/armv8/start.S), [`crt0_64.S`](uboot:arch/arm/lib/crt0_64.S) và
[`relocate_64.S`](uboot:arch/arm/lib/relocate_64.S). Bài này cho bạn đủ để đọc chúng: các thanh ghi
dùng vào việc gì, exception level là gì và U-Boot chạy ở level nào trong lab, đọc các lệnh trong
những file đó ra sao, và thanh ghi hệ thống là gì.

Vài cái tên cần phân biệt. ARMv8-A là kiến trúc. AArch64 là trạng thái thực thi 64-bit của nó, còn
A64 là tập lệnh dùng trong trạng thái đó. CPU ARMv8 cũng chạy được code 32-bit (AArch32). Orange Pi
PC trong lab là thiết kế ARMv7 32-bit đời cũ hơn, tên thanh ghi và tập lệnh đều khác. Code khởi động
của nó nằm trong `arch/arm/cpu/armv7/`. Mọi thứ dưới đây là AArch64,
trên `qemu_arm64`.

## Thanh ghi

AArch64 có 31 thanh ghi đa dụng, từ `x0` tới `x30`, mỗi thanh ghi rộng 64 bit. Cũng các thanh ghi
đó có thể dùng ở dạng 32-bit, `w0` tới `w30`, là nửa thấp của chúng. Ghi vào một thanh ghi `w` sẽ
xóa 32 bit cao. Còn hai cái tên nữa dùng chung mã của thanh ghi số 31, và tùy lệnh mà nó mang nghĩa
nào: `sp`, stack pointer, và `xzr` (hay `wzr`), luôn đọc ra 0 và bỏ qua mọi giá trị ghi vào. Program
counter `pc` không phải thanh ghi đa dụng: các lệnh nhảy thay đổi nó, còn code chỉ đọc được nó gián
tiếp, qua những lệnh như `adr` tính địa chỉ tương đối so với `pc`.

Với phần cứng, `x0` tới `x29` như nhau, còn `x30` đặc biệt chỉ vì `bl` ghi địa chỉ trả về vào đó và
`ret` quay về địa chỉ trong đó. Vai trò của từng thanh ghi đến từ một quy ước, tài liệu
[Procedure Call Standard for AArch64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst)
(AAPCS64). GCC tuân theo nó, và code assembly cũng phải tuân theo ở bất cứ chỗ nào gọi sang C hoặc
được C gọi:

| Thanh ghi | Vai trò |
|---|---|
| `x0`–`x7` | Tham số, theo thứ tự. `x0` còn mang giá trị trả về |
| `x8` | Địa chỉ mà hàm phải ghi giá trị trả về lớn vào |
| `x9`–`x15` | Thanh ghi tạm. Hàm được gọi có thể ghi đè |
| `x16`, `x17` | Thanh ghi tạm mà linker được dùng trong đoạn code nó chèn giữa lời gọi và hàm đích |
| `x18` | Platform register, dành cho platform tự dùng |
| `x19`–`x28` | Callee-saved: hàm nào dùng thì phải khôi phục trước khi return |
| `x29` | Frame pointer (`fp`) |
| `x30` | Link register (`lr`): địa chỉ trả về của lần gọi hàm gần nhất |

`_main` tuân theo quy ước này khi gọi sang C
([crt0_64.S](uboot:arch/arm/lib/crt0_64.S#L83-L98)):

```
	ldr	x0, =(SYS_INIT_SP_ADDR)
	bic	sp, x0, #0xf	/* 16-byte alignment for ABI compliance */
	mov	x0, sp
	bl	board_init_f_alloc_reserve
	mov	sp, x0
	/* set up gd here, outside any C code */
	mov	x18, x0
	bl	board_init_f_init_reserve
	...
	mov	x0, #0
	bl	board_init_f
```

[`board_init_f_alloc_reserve(top)`](uboot:common/init/board_init.c#L81-L93) nhận địa chỉ stack ban
đầu trong `x0` và trả về, cũng trong `x0`, một địa chỉ thấp hơn. Khoảng giữa hai địa chỉ giờ chứa
`gd` và vùng early `malloc()`. Địa chỉ trả về trở thành stack pointer. Sau đó `board_init_f(0)` nhận
tham số duy nhất của nó trong `x0`. Bài 3.4 xem kỹ vùng được giữ lại đó chứa gì và vì sao.

### x18 giữ gd

Platform register chính là thanh ghi U-Boot giữ cho riêng mình. Ở bài 1.2 ta in `$x18` trong GDB để
tìm `gd`, cấu trúc global data. Đây là lý do cách đó dùng được. Toàn bộ code C của U-Boot cho arm64
được biên dịch với `-ffixed-x18` ([arch/arm/config.mk](uboot:arch/arm/config.mk#L6-L10)), tức là bảo
GCC không bao giờ dùng `x18` vào việc của nó, còn `gd` được khai báo là một biến nằm luôn trong thanh
ghi đó ([global_data.h](uboot:arch/arm/include/asm/global_data.h#L135-L136)):

```c
#define DECLARE_GLOBAL_DATA_PTR		register gd_t *gd asm ("x18")
```

Vì vậy bản thân `gd` không tốn bộ nhớ, cũng không tốn lệnh load nào, và mỗi `gd->field` trong C trở
thành một lần truy cập tại một offset tính từ `x18`. Mấy dòng đầu của `board_init_f()`
([board_f.c](uboot:common/board_f.c#L1073-L1079))

```c
	gd->flags = boot_flags;
	gd->flags &= ~GD_FLG_HAVE_CONSOLE;
	gd->boardf = &boardf;
```

được biên dịch thành (lấy từ `objdump`, đã cắt bớt):

```
   31184:	9264f800 	and	x0, x0, #0xfffffffff7ffffff
   ...
   31198:	f9002240 	str	x0, [x18, #64]
   3119c:	9100c3e0 	add	x0, sp, #0x30
   311a0:	f9001640 	str	x0, [x18, #40]
```

`boot_flags` được truyền vào trong `x0`. Compiler đã gộp hai phép gán thành một lệnh `and` xóa bit 27
(`GD_FLG_HAVE_CONSOLE` là `0x8000000`) và một lệnh store vào `x18 + 64`, offset của `flags` trong
`struct global_data`. Lệnh store tiếp theo ghi địa chỉ của biến cục bộ `boardf`, nằm trên stack, vào
`x18 + 40`. Không cái nào chạy đúng được nếu `x18` chưa trỏ tới `gd`. Đó là lý do `_main` gán nó bằng
`mov x18, x0` "outside any C code", trước khi hàm C đầu tiên chạy.

Khi U-Boot được build bằng Clang hoặc bật LTO, `gd` lại là một hàm inline đọc `x18` bằng một lệnh
([global_data.h](uboot:arch/arm/include/asm/global_data.h#L115-L131)). Thanh ghi vẫn là thanh ghi
đó. Các kiến trúc khác dùng thanh ghi khác, liệt kê trong
[`doc/develop/global_data.rst`](uboot:doc/develop/global_data.rst#L13-L37).

## Đọc lệnh

Các file khởi động có đuôi `.S` viết hoa, nghĩa là chúng đi qua C preprocessor trước khi tới
assembler. Nhờ vậy chúng `#include` được header, kiểm tra được `#if defined(CONFIG_...)` và dùng
được comment kiểu C. Ba macro trong
[`include/linux/linkage.h`](uboot:include/linux/linkage.h#L53-L70) đánh dấu hàm: `ENTRY(name)` mở đầu
một hàm global, `ENDPROC(name)` kết thúc hàm, còn `WEAK(name)` mở đầu một hàm mà board hay SoC có
thể thay bằng bản của riêng nó, chỉ cần định nghĩa một hàm cùng tên. `apply_core_errata`,
`lowlevel_init` và `save_boot_params` trong `start.S` là weak vì lý do đó. Các macro của assembler
(`.macro`), chẳng hạn `switch_el`, nằm trong
[`asm/macro.h`](uboot:arch/arm/include/asm/macro.h).

Vì có các khối `#if`, mã nguồn chứa nhiều hơn những gì một bản build thực sự chạy. `lowlevel_init`
([start.S](uboot:arch/arm/cpu/armv8/start.S#L301-L358)) dài 58 dòng mã nguồn. `qemu_arm64` không bật
`CONFIG_GICV2`/`CONFIG_GICV3`, cũng không bật `CONFIG_ARMV8_MULTIENTRY`, nên trong binary của nó hàm
này chỉ còn ba lệnh:

```
0000000000000134 <lowlevel_init>:
 134:	aa1e03fd 	mov	x29, x30
 138:	aa1d03fe 	mov	x30, x29
 13c:	d65f03c0 	ret
```

Khi nhìn mã nguồn và cấu hình mà khó biết cái gì thực sự chạy, hãy disassemble chính bản build của
bạn. Disassembler có thể viết một số lệnh khác với mã nguồn, vì A64 có alias: `mov x29, lr` trong mã
nguồn được in ra thành `mov x29, x30` (`lr` chỉ là tên khác của `x30`,
[macro.h](uboot:arch/arm/include/asm/macro.h#L65)), `bic sp, x0, #0xf` in ra thành
`and sp, x0, #0xfffffffffffffff0`, còn `b.lo` in ra thành `b.cc`, các tên khác của nó nằm trong
comment.

### Cú pháp

Một lệnh gồm tên lệnh và các toán hạng, toán hạng đích đứng đầu: `subs x9, x0, x1` tính `x0 - x1`
rồi ghi vào `x9`. Dấu `#` đánh dấu hằng số, ngoặc vuông đánh dấu địa chỉ bộ nhớ, còn `//` mở đầu
comment theo cú pháp GNU assembler cho AArch64 (các comment `/* */` trong file của U-Boot đã bị
preprocessor bỏ đi). Label là một cái tên theo sau bởi dấu hai chấm. Label dạng số như `1:` được dùng
lại nhiều lần, và khi tham chiếu thì phải nói tìm theo hướng nào: `1f` là `1:` kế tiếp phía sau, `0b`
là `0:` gần nhất phía trước. `switch_el x1, 3f, 2f, 1f`
([start.S](uboot:arch/arm/cpu/armv8/start.S#L120-L138)) nhảy tới một trong ba label ngay bên dưới
nó.

### Các lệnh trong code khởi động

Những lệnh này phủ gần hết các dòng của `start.S`, `crt0_64.S` và `relocate_64.S`:

| Ví dụ trong mã nguồn | Ý nghĩa |
|---|---|
| [`mov x0, #0`](uboot:arch/arm/lib/crt0_64.S#L97) | `mov` copy một thanh ghi hoặc một hằng số |
| [`add lr, lr, x9`](uboot:arch/arm/lib/crt0_64.S#L130) | `add` và `sub` cộng và trừ |
| [`subs x9, x0, x1`](uboot:arch/arm/cpu/armv8/start.S#L86) | `subs` và `ands` làm giống `sub` và `and`, đồng thời đặt các cờ điều kiện |
| [`cmp x2, x3`](uboot:arch/arm/cpu/armv8/start.S#L102) | `cmp` và `tst` là `subs` và `ands` chỉ giữ lại cờ |
| [`orr x0, x0, #0xf`](uboot:arch/arm/cpu/armv8/start.S#L123) | `and`, `orr` và `bic` là AND, OR và AND NOT theo bit |
| [`lsr \xreg, \xreg, #4`](uboot:arch/arm/include/asm/macro.h#L101) | `lsr` dịch phải |
| [`ldr x0, [x18, #GD_FLAGS]`](uboot:arch/arm/lib/crt0_64.S#L111) | `ldr` và `str` load và store một thanh ghi |
| [`ldp x10, x11, [x1], #16`](uboot:arch/arm/lib/relocate_64.S#L51) | `ldp` và `stp` load và store hai thanh ghi, 16 byte |
| [`b relocate_code`](uboot:arch/arm/lib/crt0_64.S#L132) | `b` nhảy |
| [`bl board_init_f`](uboot:arch/arm/lib/crt0_64.S#L98) | `bl` nhảy và ghi địa chỉ trả về vào `x30` |
| [`ret`](uboot:arch/arm/lib/relocate_64.S#L95) | `ret` nhảy tới địa chỉ trong `x30` |
| [`br x0`](uboot:arch/arm/cpu/armv8/start.S#L204) | `br` nhảy tới địa chỉ nằm trong một thanh ghi |
| [`b.lo pie_fix_loop`](uboot:arch/arm/cpu/armv8/start.S#L103) | `b.eq`, `b.ne`, `b.lo`, `b.gt`, `b.lt` nhảy nếu cờ báo bằng, khác, nhỏ hơn (không dấu), lớn hơn hoặc nhỏ hơn (có dấu) |
| [`cbz x0, slave_cpu`](uboot:arch/arm/cpu/armv8/start.S#L203) | `cbz` và `cbnz` nhảy nếu thanh ghi bằng 0, khác 0 |
| [`tbnz x0, 11, ...`](uboot:arch/arm/lib/crt0_64.S#L112) | `tbz` và `tbnz` nhảy nếu một bit của thanh ghi là 0, là 1 |
| [`adr x0, _start`](uboot:arch/arm/cpu/armv8/start.S#L84) | `adr` và `adrp` tính địa chỉ tương đối so với `pc` (mục sau) |
| [`mrs x0, scr_el3`](uboot:arch/arm/cpu/armv8/start.S#L122) | `mrs` và `msr` đọc và ghi thanh ghi hệ thống ([bên dưới](#thanh-ghi-hệ-thống)) |
| [`isb`](uboot:arch/arm/cpu/armv8/start.S#L147) | `isb` bảo đảm các lệnh phía sau thấy được những lần ghi thanh ghi hệ thống phía trước |
| [`wfi`](uboot:arch/arm/cpu/armv8/start.S#L75) | `wfi` và `wfe` chờ, ở chế độ tiết kiệm điện, cho tới khi có interrupt hoặc event |

Cờ điều kiện là bốn bit trong trạng thái của CPU: N (âm), Z (bằng 0), C (nhớ) và V (tràn). `cmp`
đặt cờ, `b.<cond>` đọc cờ. `cbz` và `tbnz` kiểm tra thẳng thanh ghi và không đụng tới cờ.

Toán hạng bộ nhớ có ba dạng. `[x18, #64]` là địa chỉ `x18 + 64`, và `x18` giữ nguyên. `[x0], #8`
dùng `x0` rồi cộng thêm 8 vào nó. Vòng lặp xóa BSS (section chứa các biến
toàn cục có giá trị đầu bằng 0) đi qua bộ nhớ theo cách này
([crt0_64.S](uboot:arch/arm/lib/crt0_64.S#L165-L168)):

```
clear_loop:
	str	xzr, [x0], #8
	cmp	x0, x1
	b.lo	clear_loop
```

Ghi 0 vào `x0`, tiến thêm 8, lặp lại chừng nào `x0` còn nhỏ hơn `x1`. Dạng thứ ba, `[sp, #-32]!`,
trừ 32 khỏi `sp` trước rồi mới dùng: đó là cách tạo một stack frame, xem ở dưới.

Hai dòng trong `_main` cho thấy assembly truy cập field của một struct C như thế nào
([crt0_64.S](uboot:arch/arm/lib/crt0_64.S#L110-L112)):

```
	/* Skip relocation in case gd->gd_flags & GD_FLG_SKIP_RELOC */
	ldr	x0, [x18, #GD_FLAGS]		/* x0 <- gd->flags */
	tbnz	x0, 11, relocation_return	/* GD_FLG_SKIP_RELOC is bit 11 */
```

`GD_FLAGS` không phải do ai viết tay. Hệ thống build biên dịch
[`lib/asm-offsets.c`](uboot:lib/asm-offsets.c#L33), file khai báo `offsetof(struct global_data,
flags)`, rồi biến kết quả thành một header mà assembly include được,
`include/generated/generic-asm-offsets.h` trong thư mục build:

```
#define GD_FLAGS 64 /* offsetof(struct global_data, flags) */
```

Đó cũng chính là con số 64 mà compiler dùng cho `gd->flags` trong `board_init_f()` ở trên.

### Code đang chạy ở đâu, và được link ở đâu

Phần 3 dựa vào mục này nhiều hơn mọi thứ khác trong bài. Có ba cách đưa một địa chỉ vào thanh ghi,
và chúng không cho cùng kết quả khi U-Boot chạy ở một chỗ khác với địa chỉ nó được link.

`adr x0, label` cộng khoảng cách tới `label` vào `pc`, nên nó cho địa chỉ của label ở nơi code đang
chạy. Tầm với của nó là 1 MiB về mỗi phía. `adrp` đi cùng `add` làm điều tương tự trong phạm vi
±4 GiB: `adrp x2, label` cho trang 4 KiB chứa `label`, tính tương đối so với trang mà `pc` đang ở, rồi
`add x2, x2, #:lo12:label` cộng thêm 12 bit thấp của địa chỉ. 12 bit này được chốt lúc link image, nên
cặp lệnh chỉ đúng khi U-Boot chạy ở cùng vị trí bên trong một trang 4 KiB như lúc được link. Đó là lý
do `start.S` kiểm tra trước tiên xem nó có được nạp ở địa chỉ căn 4 KiB không, và nếu không thì dừng
trong một vòng `wfi` ([start.S](uboot:arch/arm/cpu/armv8/start.S#L61-L77)).

`ldr x1, label` thì khác: nó load giá trị được lưu tại `label`, và giá trị đó là thứ linker đã ghi
vào. `ldr x0, =value` là cách viết tắt cho cùng việc đó: assembler cất `value` vào một literal pool
sau hàm rồi load từ đó. Lệnh đầu tiên của `_main`, `ldr x0, =(SYS_INIT_SP_ADDR)`, trong binary trông
như sau:

```
00000000000032b8 <_main>:
    32b8:	58000480 	ldr	x0, 3348 <clear_loop+0x18>
    ...
    3348:	40200000 	.word	0x40200000
    334c:	00000000 	.word	0x00000000
```

Word 64-bit ở `0x3348` chứa `0x40200000`, địa chỉ stack ban đầu (`CONFIG_CUSTOM_SYS_INIT_SP_ADDR`) ở
bài 1.2.

`pie_fixup` trong `start.S` đặt hai kiểu này cạnh nhau
([start.S](uboot:arch/arm/cpu/armv8/start.S#L83-L87)):

```
pie_fixup:
	adr	x0, _start		/* x0 <- Runtime value of _start */
	ldr	x1, _TEXT_BASE		/* x1 <- Linked value of _start */
	subs	x9, x0, x1		/* x9 <- Run-vs-link offset */
	beq	pie_fixup_done
```

`_TEXT_BASE` là một word 64-bit gần đầu image, chứa `CONFIG_TEXT_BASE`
([start.S](uboot:arch/arm/cpu/armv8/start.S#L36-L38)). Cuối cùng `x9` là độ chênh giữa nơi U-Boot
đang chạy và nơi nó được link, và khi độ chênh bằng 0 thì không có gì phải sửa. Trên `qemu_arm64` cả
hai đều là 0, như GDB cho thấy ở dưới. Relocation, bài 3.6, được xây đúng trên độ chênh này.

## Gọi hàm và stack

`bl` ghi địa chỉ của lệnh kế tiếp vào `x30` rồi nhảy. `ret` nhảy tới `x30`. Chỉ có một `x30`, nên hàm
nào gọi hàm khác thì phải cất địa chỉ trả về của chính nó trước. Khi đã có stack, cách thường dùng là
store một cặp thanh ghi ở đầu hàm và load lại cặp đó ở cuối, như trong
[`relocate_code`](uboot:arch/arm/lib/relocate_64.S#L22-L96):

```
	stp	x29, x30, [sp, #-32]!	/* create a stack frame */
	mov	x29, sp
	...
	ldp	x29, x30, [sp],#32
	ret
```

Hàm C do GCC biên dịch cũng làm vậy. `board_init_f()` mở đầu bằng `stp x29, x30, [sp, #-80]!`. Stack
mọc xuống dưới, và `sp` phải luôn là bội số của 16 mỗi khi được dùng để truy cập bộ nhớ: AAPCS64 yêu
cầu như vậy, và CPU có thể được cấu hình để báo lỗi nếu không. Đó là lý do có `bic sp, x0, #0xf`
trong `_main`.

Trước khi `_main` gán `sp` thì chưa có stack nào cả. Các hàm phụ trong `start.S` giữ địa chỉ trả về
trong `x29` thay vì trên stack: `mov x29, lr` khi vào hàm, `mov lr, x29` trước `ret`
([start.S](uboot:arch/arm/cpu/armv8/start.S#L212-L224)). Cách này chạy được vì những hàm đó không gọi
hàm nào khác cũng dùng `x29` theo kiểu này.

GDB cho thấy tất cả những điều trên. Chạy QEMU với `-s -S` và gắn GDB vào như ở
[bài 1.2](/understanding-uboot/vi/intro/lab-setup/#gdb-trên-qemu). Các dòng bắt đầu bằng `+` là lệnh gõ
vào. Dừng ở `apply_core_errata`, bước qua lệnh `mov`, rồi xem `x29` và `x30`:

```
+target remote :1234
_start () at ../arch/arm/cpu/armv8/start.S:31
31		b	reset
+break apply_core_errata
Breakpoint 1 at 0xf8: file ../arch/arm/cpu/armv8/start.S, line 214.
+continue

Breakpoint 1, apply_core_errata () at ../arch/arm/cpu/armv8/start.S:214
214		mov	x29, lr			/* Save LR */
+stepi
218		branch_if_a53_core x0, apply_a53_core_errata
+p/x $x29
$1 = 0xec
+p/x $x30
$2 = 0xec
```

`0xec` là lệnh ngay sau `bl apply_core_errata` ở `0xe8`. Dòng 218 là một macro, nên GDB hiện tên
macro cho mọi lệnh mà nó sinh ra. Giờ chạy tiếp tới hàm C đầu tiên:

```
+break board_init_f
Breakpoint 2 at 0x31180: file ../common/board_f.c, line 1078.
+continue

Breakpoint 2, board_init_f (boot_flags=0) at ../common/board_f.c:1078
1078		gd->flags &= ~GD_FLG_HAVE_CONSOLE;
+info registers x0 x18 x29 x30 sp
x0             0x0                 0
x18            0x401fddf0          1075830256
x29            0xf0                240
x30            0x32e0              13024
sp             0x401fddf0          0x401fddf0
+x/i $x30 - 4
   0x32dc <_main+36>:	bl	0x31180 <board_init_f>
```

`x0` là tham số, bằng 0. `x18` và `sp` cùng một địa chỉ: `board_init_f_alloc_reserve()` trả về điểm
bắt đầu của vùng nó giữ lại, `gd` bắt đầu ở đó, và stack mọc xuống từ chính địa chỉ đó. `x30` trỏ ngay
sau lệnh `bl` trong `_main`, và GDB dựa vào nó để tìm ra frame gọi `_main () at crt0_64.S:98` trong
backtrace ở bài 1.2. `x29` chưa phải frame pointer: `0xf0` là giá trị còn sót lại từ `lowlevel_init`,
hàm đã cất địa chỉ trả về của nó ở đó. Đó là một lý do khiến backtrace ở đoạn code sớm nhất không
đáng tin. Bài 1.5 nói thêm.

Bài 1.2 cũng đã giải thích vì sao `_main` kết thúc bằng `b board_init_r` chứ không phải `bl`: nó không
bao giờ định quay lại, nên không cần địa chỉ trả về.

## Exception level

Code AArch64 luôn chạy ở một trong bốn exception level, từ EL0 tới EL3. Số càng lớn thì quyền càng
cao: EL0 dành cho ứng dụng, EL1 cho kernel của OS, EL2 cho hypervisor và EL3 cho secure monitor, lớp
firmware nằm trên tất cả và chuyển qua lại giữa thế giới secure và non-secure. BL31 của TF-A, ở
[bài 1.1](/understanding-uboot/vi/intro/what-is-uboot/), chạy ở đó. Mỗi level có stack pointer riêng và bản
riêng của những thanh ghi điều khiển quan trọng nhất. CPU ra khỏi reset ở level cao nhất mà nó có.
Code xuống level thấp hơn bằng lệnh `eret`, và cách duy nhất để đi lên lại là một exception: một
interrupt, một lỗi, hoặc một lời gọi chủ động lên level trên (`svc`, `hvc`, `smc`).

<figure class="figure"><svg viewBox="0 0 700 272" role="img" aria-label="Các exception level của AArch64 và nơi U-Boot chạy"><defs><marker id="ah5" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><path d="M24,254 L24,14" class="ln" marker-end="url(#ah5)"/><path d="M56,14 L56,254" class="ln" marker-end="url(#ah5)"/><text x="14" y="134" transform="rotate(-90 14 134)" text-anchor="middle" class="ts">exception</text><text x="70" y="134" transform="rotate(90 70 134)" text-anchor="middle" class="ts mono">eret</text><rect x="84" y="10" width="604" height="56" rx="6" class="mem"/><text x="100" y="43" class="tb">EL3</text><text x="146" y="43" class="t">secure monitor (TF-A BL31)</text><rect x="400" y="16" width="280" height="44" rx="6" class="ub"/><text x="412" y="35" class="t">U-Boot là firmware đầu tiên</text><text x="412" y="52" class="ts mono">QEMU: -machine virt,secure=on</text><rect x="84" y="74" width="604" height="56" rx="6" class="mem"/><text x="100" y="107" class="tb">EL2</text><text x="146" y="107" class="t">hypervisor</text><rect x="400" y="80" width="280" height="44" rx="6" class="ub"/><text x="412" y="99" class="t">U-Boot chạy sau TF-A (BL33)</text><text x="412" y="116" class="ts mono">QEMU: -machine virt,virtualization=on</text><rect x="84" y="138" width="604" height="56" rx="6" class="mem"/><text x="100" y="171" class="tb">EL1</text><text x="146" y="171" class="t">kernel của OS</text><rect x="400" y="144" width="280" height="44" rx="6" class="ub"/><text x="412" y="163" class="t">U-Boot trong lab của handbook</text><text x="412" y="180" class="ts mono">QEMU: -machine virt</text><rect x="84" y="202" width="604" height="56" rx="6" class="mem"/><text x="100" y="235" class="tb">EL0</text><text x="146" y="235" class="t">ứng dụng</text></svg><figcaption>EL càng cao thì càng nhiều quyền. Code chỉ đi lên bằng cách nhận một exception và đi xuống bằng <code>eret</code>. Các ô màu xanh là nơi U-Boot bắt đầu chạy, tùy vào thứ chạy trước nó. Option QEMU cho từng trường hợp trong lab.</figcaption></figure>

U-Boot không đòi một level cụ thể nào. Ghi chú về arm64 của nó nói nó "can run at any exception level
it is entered in", khuyên dùng EL3 khi U-Boot làm công việc của firmware đầu tiên (khởi tạo phần
cứng, errata của CPU, khởi động các core khác) và EL2 khi nó chủ yếu là bootloader, tức là trường hợp
TF-A chạy trước ([`doc/arch/arm64.rst`](uboot:doc/arch/arm64.rst#L16-L22)). Stage trước để nó ở level
nào thì nó bắt đầu ở level đó.

Trong lab, việc đó do QEMU quyết định. Thanh ghi `cpsr` trong GDB hiện trạng thái hiện tại của CPU
(PSTATE, processor state. Cái tên `cpsr`, Current Program Status Register, lấy từ Arm 32-bit), và GDB giải mã level từ đó. Khởi động lại QEMU và GDB, rồi nhìn
lệnh đầu tiên:

```
+target remote :1234
_start () at ../arch/arm/cpu/armv8/start.S:31
31		b	reset
+info registers pc cpsr
pc             0x0                 0x0 <_start>
cpsr           0x400003c5          [ SP EL=1 F I A D BTYPE=0 Z ]
```

EL1. Máy `virt` không giả lập EL2 lẫn EL3 trừ khi được yêu cầu. Cùng file `u-boot.bin` với các option
máy khác:

| QEMU `-machine` | `cpsr` ở `_start` | U-Boot bắt đầu ở |
|---|---|---|
| `virt` | `0x400003c5` | EL1 |
| `virt,virtualization=on` | `0x400003c9` | EL2 |
| `virt,secure=on` | `0x400003cd` | EL3 |

Cả ba đều boot tới prompt. Lab vẫn dùng `virt` thuần, nghĩa là các nhánh EL3 và EL2 trong code bên
dưới tồn tại cho board thật và không chạy trong lab. Phần còn lại của dòng `cpsr`: `Z` là cờ zero,
`SP` nghĩa là CPU dùng stack pointer của level hiện tại (điều mà `msr SPSel, #1` trong
[`start.S`](uboot:arch/arm/cpu/armv8/start.S#L206-L208) bảo đảm), còn `F I A D` là các bit che
interrupt, nói ở dưới.

Code biết mình đang ở level nào nhờ thanh ghi hệ thống `CurrentEL`, nơi level nằm ở bit [3:2]: `0x4`
là EL1, `0x8` là EL2, `0xc` là EL3. Macro `switch_el` đọc nó rồi rẽ nhánh
([macro.h](uboot:arch/arm/include/asm/macro.h#L70-L76)):

```
.macro	switch_el, xreg, el3_label, el2_label, el1_label
	mrs	\xreg, CurrentEL
	cmp	\xreg, #0x8
	b.gt	\el3_label
	b.eq	\el2_label
	b.lt	\el1_label
.endm
```

Dừng ngay sau lệnh `mrs` trong từng lần chạy ở trên, `x1` lần lượt là `0x4`, `0x8` và `0xc`. Code C
gọi [`current_el()`](uboot:arch/arm/include/asm/system.h#L166-L172), cũng là lệnh `mrs` đó viết bằng
inline assembly.

Code cần biết level vì thanh ghi điều khiển có riêng cho từng level: muốn thiết lập một thanh ghi thì
phải ghi vào bản thuộc về level mình đang đứng. `switch_el` đầu tiên trong `start.S`
([dòng 120-138](uboot:arch/arm/cpu/armv8/start.S#L120-L138)) đặt địa chỉ bảng vector và bật dấu phẩy
động, hoặc trong thanh ghi của EL3, hoặc EL2, hoặc EL1. Level còn quan trọng một lần nữa ở cuối cùng.
Trước khi nhảy vào một kernel Linux 64-bit, `boot_jump_linux()` gọi `armv8_switch_to_el2()`
([bootm.c](uboot:arch/arm/lib/bootm.c#L257-L296)). Hàm này hạ từ EL3 xuống EL2 bằng `eret`, còn nếu
không thì nhảy thẳng vào kernel ([transition.S](uboot:arch/arm/cpu/armv8/transition.S#L19-L40)).
Trong lab, kernel sẽ bắt đầu ở EL1. Phần 7 quay lại chuyện này.

## Thanh ghi hệ thống

Mọi thứ điều khiển bản thân CPU, như MMU, cache, chỗ đặt các exception handler hay tính năng nào
đang bật, đều nằm trong thanh ghi hệ thống. Chúng không phải thanh ghi đa dụng: không tính toán được,
không load hay store được. Cách duy nhất để truy cập là `mrs xN, <reg>` để đọc vào một thanh ghi đa
dụng và `msr <reg>, xN` để ghi. Hậu tố trong tên là level thấp nhất được phép truy cập thanh ghi đó:
`VBAR_EL2` tồn tại cho EL2 và EL1 không với tới được. Vài thanh ghi mô tả trạng thái hiện tại nên
không có hậu tố, như `CurrentEL` và `DAIF`.

Những thanh ghi có mặt trong code khởi động:

| Thanh ghi | Chứa gì | Dùng ở |
|---|---|---|
| `CurrentEL` | Exception level hiện tại, ở bit [3:2] | [`switch_el`](uboot:arch/arm/include/asm/macro.h#L70-L76) |
| `MIDR_EL1` | Main ID Register: đây là CPU nào, hãng, mã sản phẩm, revision | [`apply_core_errata`](uboot:arch/arm/cpu/armv8/start.S#L212-L224) |
| `MPIDR_EL1` | Multiprocessor Affinity Register: đây là core nào, trong CPU nhiều core | [`branch_if_master`](uboot:arch/arm/include/asm/macro.h#L131-L144) |
| `VBAR_EL1/2/3` | Vector Base Address Register: địa chỉ bảng exception vector | [start.S](uboot:arch/arm/cpu/armv8/start.S#L120-L138), [`c_runtime_cpu_setup`](uboot:arch/arm/cpu/armv8/start.S#L371-L385) |
| `SCR_EL3` | Secure Configuration Register, thiết lập của EL3: các level bên dưới có secure không, interrupt đi về đâu | [start.S](uboot:arch/arm/cpu/armv8/start.S#L122-L124) |
| `HCR_EL2` | Hypervisor Configuration Register, thiết lập của EL2 đối với EL1 và EL0 | [start.S](uboot:arch/arm/cpu/armv8/start.S#L127-L130) |
| `CPTR_EL3`, `CPTR_EL2`, `CPACR_EL1` | Architectural Feature Trap và Access Control Register: lệnh dấu phẩy động và SIMD (single instruction, multiple data) có bị trap không | [start.S](uboot:arch/arm/cpu/armv8/start.S#L125-L137) |
| `CNTFRQ_EL0` | Counter-timer Frequency register: tần số của system timer | [start.S](uboot:arch/arm/cpu/armv8/start.S#L141-L145) |
| `DAIF` | Các bit che interrupt: D, A, I và F che debug exception, SError (system error), IRQ (interrupt request) và FIQ (fast interrupt request) | [start.S](uboot:arch/arm/cpu/armv8/start.S#L139) |
| `SCTLR_EL1/2/3` | System Control Register: bật hay tắt MMU, data cache và instruction cache | [relocate_64.S](uboot:arch/arm/lib/relocate_64.S#L80-L88) |

Thanh ghi riêng của một dòng CPU mà assembler không biết tên thì được viết bằng mã của nó, kèm tên
trong comment: `S3_1_c15_c2_1 /* cpuectlr_el1 */`
([start.S](uboot:arch/arm/cpu/armv8/start.S#L154-L162)).

QEMU cho GDB đọc nhiều thanh ghi hệ thống theo tên. Trong một phiên mới, lại dừng ở
`apply_core_errata`, sau khi mọi thứ phía trên nó trong `start.S` đã chạy:

```
+break apply_core_errata
Breakpoint 1 at 0xf8: file ../arch/arm/cpu/armv8/start.S, line 214.
+continue

Breakpoint 1, apply_core_errata () at ../arch/arm/cpu/armv8/start.S:214
214		mov	x29, lr			/* Save LR */
+info registers x1 x9 VBAR_EL1 CPACR_EL1
x1             0x4                 4
x9             0x0                 0
VBAR_EL1       0x2800              10240
CPACR_EL1      0x300000            3145728
```

`x1` vẫn giữ `CurrentEL` từ `switch_el`: EL1. `x9` là độ chênh giữa nơi chạy và nơi link, lấy từ
`pie_fixup`: 0. Vì CPU đang ở EL1, `start.S` đã đi vào nhánh `1:`, nhánh ghi `VBAR_EL1` và
`CPACR_EL1`. `0x300000` là `3 << 20`, giá trị làm cho lệnh dấu phẩy động không bị trap. `0x2800` là
địa chỉ của `vectors`, bảng exception vector của U-Boot.

`MIDR_EL1` không có trong danh sách của QEMU, nên ta đọc nó theo cách code đọc, từng lệnh một:

```
+stepi 2
0x0000000000000100	218		branch_if_a53_core x0, apply_a53_core_errata
+p/x $x0
$1 = 0x411fd070
+stepi
0x0000000000000104	218		branch_if_a53_core x0, apply_a53_core_errata
+p/x $x0
$2 = 0x411fd07
+stepi
0x0000000000000108	218		branch_if_a53_core x0, apply_a53_core_errata
+p/x $x0
$3 = 0xd07
```

`0x411fd070` là toàn bộ thanh ghi: `0x41` ở byte cao nhất là Arm, còn bit [15:4] là mã sản phẩm.
`lsr` 4 bit rồi `and` với `0xfff` tách đúng các bit đó ra, được `0xd07`, mà
[`macro.h`](uboot:arch/arm/include/asm/macro.h#L96-L105) gọi là "Cortex-A57 MPCore processor". Đây
chính là hai lệnh mà bài 1.3 tìm thấy ở `0x100`. Phép so sánh với `0xd03` (Cortex-A53) không khớp,
phép so sánh với `0xd07` khớp, và lệnh nhảy đi tới `apply_a57_core_errata`. Trong bản build này hàm
đó chỉ là một lệnh nhảy quay về, vì không option `CONFIG_ARM_ERRATA_*` nào được bật.

Ba thanh ghi trong số này còn gặp lại ở Phần 3.

**`VBAR`** chứa địa chỉ bảng exception vector. Khi CPU nhận một exception, nó nhảy tới một mục trong
bảng đó: mỗi loại exception (synchronous, như lỗi truy cập hay lệnh không hợp lệ, IRQ, FIQ, SError)
và mỗi nguồn gốc của nó có một mục riêng
([exceptions.S](uboot:arch/arm/cpu/armv8/exceptions.S#L13-L37)). Các handler của U-Boot in ra thanh
ghi rồi panic, và trên bản build này panic sẽ reset board. Đó là báo cáo "Synchronous Abort" bạn gặp
khi U-Boot crash ([`do_sync()`](uboot:arch/arm/lib/interrupts_64.c#L195-L206)), và bài 1.5 sẽ đọc
một báo cáo như vậy. Sau relocation bảng này đã dời chỗ, và `c_runtime_cpu_setup` trỏ `VBAR` sang
bản copy. Dừng ở `main_loop()`, `VBAR_EL1` là `0x7f491800`: `0x2800` cộng `reloc off` `0x7f48f000`
ở bài 1.2.

**`DAIF`** chứa bốn bit che: debug exception, SError (một loại lỗi bất đồng bộ), IRQ và FIQ. Cả bốn
đều bật lúc reset, đó là `F I A D` trong dòng `cpsr` của GDB. `msr daifclr, #0x4`
([start.S](uboot:arch/arm/cpu/armv8/start.S#L139)) gỡ bit che SError, và tới `main_loop()` dòng đó
thành `[ SP EL=1 F I D BTYPE=0 C Z ]`: `A` đã mất, còn IRQ và FIQ vẫn bị che.

**`SCTLR`** bật tắt MMU (bit 0), data cache (bit 2) và instruction cache (bit 12). Comment trong
`start.S` nói CPU khởi động với cả ba đều tắt
([start.S](uboot:arch/arm/cpu/armv8/start.S#L116-L119)), và `relocate_code` kiểm tra bit 2 và bit 12
trước khi flush cache ([relocate_64.S](uboot:arch/arm/lib/relocate_64.S#L87-L88)). Trong GDB,
`p/x $SCTLR_EL1 & 0x1005` là `0x0` ở `_start` và vẫn là `0x0` ở `relocate_code`. Tới `main_loop` thì
thành `0x1005`. Ở đâu đó sau relocation, U-Boot bật MMU và cả hai cache, và bài 3.9 chỉ ra ở đâu
và bằng cách nào.

Lệnh `isb` đứng sau một số lệnh `msr` trong `start.S` vì một lần ghi thanh ghi hệ thống chưa chắc đã
có tác dụng với các lệnh ngay sau nó, những lệnh mà CPU có thể đã fetch sẵn. `isb` buộc CPU fetch lại
chúng, sau khi lần ghi đã có hiệu lực.

## Bài này bỏ qua những gì

MMU và cache để dành cho bài 3.9. Thanh ghi dấu phẩy động và SIMD không đóng vai trò gì: code C của
U-Boot được biên dịch với `-mgeneral-regs-only`
([arch/arm/config.mk](uboot:arch/arm/config.mk#L28-L30)), nên compiler không bao giờ dùng tới chúng.
Phần xử lý exception ngoài bảng vector, và Arm 32-bit, sẽ được nói tới ở chỗ cần. Về bản thân kiến
trúc, tài liệu tham chiếu là
[Arm Architecture Reference Manual](https://developer.arm.com/documentation/ddi0487/latest), dài hàng
nghìn trang. Các hướng dẫn ngắn hơn trong loạt "Learn the architecture" của Arm, về
[tập lệnh A64](https://developer.arm.com/documentation/102374/latest) và
[exception model](https://developer.arm.com/documentation/102412/latest), là chỗ khởi đầu tốt hơn.

Bài 1.5 bổ sung phần còn lại của bộ công cụ debug cho loại code chạy khi chưa có console này: bước
từng lệnh assembly trong GDB, log của chính QEMU, và debug UART.
