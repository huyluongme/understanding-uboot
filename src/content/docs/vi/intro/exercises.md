---
title: Bài tập
description: Năm bài tập trên lab của Chương 1, kèm đáp án.
post: "1.6"
uboot_version: v2026.10
sidebar:
  order: 6
---

Các bài tập này cần những bản build từ [Mục 1.2](/understanding-uboot/vi/intro/lab-setup/). Mọi lệnh đều chạy từ `u-boot/`. Hãy viết ra câu trả lời của bạn trước
khi mở đáp án, nhất là ở những câu yêu cầu dự đoán.

## Một nửa RAM

[Mục 1.5](/understanding-uboot/vi/intro/debug-toolkit/#crash-ở-prompt) chạy `qemu_arm` với `-m 1G`. RAM khi
đó trải từ `0x40000000` tới `0x7fffffff`, và `md.l 0x80000000 1` làm U-Boot crash vì `0x80000000` nằm ngoài
vùng RAM. Giờ hãy cho máy ít RAM đi một nửa bằng cách chạy với `-m 512M` thay cho `-m 1G`. Trước khi chạy,
hãy dựa vào các con số trong Mục 1.2 và 1.5 để trả lời:

1. `bdinfo` sẽ in `relocaddr` là bao nhiêu?
2. Địa chỉ cuối cùng của RAM giờ là bao nhiêu, và phải đưa cho `md.l` địa chỉ nào để gặp lại lỗi crash đó?
3. `pc` trong báo cáo crash có thay đổi không? Còn `reloc pc`?

Sau đó chạy thử và so sánh.

<details>
<summary>Đáp án</summary>

**1.** `relocaddr` là `0x5f6c6000`. 512 MiB là `0x20000000` byte, nên đỉnh RAM thấp hơn `0x20000000` so với
khi có 1 GiB. U-Boot copy chính nó lên gần đỉnh RAM, nên bản copy cũng thấp xuống từng đó:
`0x7f6c6000 - 0x20000000 = 0x5f6c6000`.

```
=> bdinfo
...
relocaddr   = 0x5f6c6000
reloc off   = 0x5f6c6000
...
```

**2.** RAM bắt đầu ở `0x40000000` và dài `0x20000000` byte, nên địa chỉ cuối cùng của RAM là `0x5fffffff`.
Địa chỉ kế tiếp, `0x60000000`, đã nằm ngoài vùng RAM, và đọc nó làm U-Boot crash:

```
=> md.l 0x60000000 1
data abort
pc : [<5f75b8b4>]	   lr : [<5f75b830>]
reloc pc : [<000958b4>]	   lr : [<00095830>]
...
```

**3.** `pc` thay đổi, còn `reloc pc` thì không. `pc` là địa chỉ trong bản copy ở RAM, nên nó giảm
`0x20000000`, từ `0x7f75b8b4` xuống `0x5f75b8b4`. `reloc pc` là địa chỉ trong file ELF, và bạn chạy cùng một
bản build, nên nó vẫn là `0x958b4`. Nhờ vậy `addr2line` cho ra cùng một dòng code, dù board có bao nhiêu RAM.

</details>

## Giữ lại environment

Cho tới giờ, những gì `saveenv` ghi đều mất khi thoát QEMU. Muốn giữ lại, hãy gắn cho bank flash thứ hai một file trên PC. QEMU chỉ nhận file 64 MiB ở đây
([`qemu-arm.rst`](uboot:doc/board/emulation/qemu-arm.rst#L137-L145)):

```sh
truncate -s 64M env.img
qemu-system-arm -machine virt -m 1G -nographic -bios build-qemu_arm/u-boot.bin \
    -drive if=pflash,format=raw,index=1,file=env.img
```

`pflash` là tên QEMU đặt cho loại flash này, còn `index=1` là bank thứ hai, vì bank đầu tiên mang số 0.

1. Đặt `bootdelay` thành 5, lưu environment rồi thoát QEMU. Chạy lại cùng lệnh `qemu-system-arm` đó. Dòng
   nào trong log cho biết U-Boot đã dùng environment được lưu?
2. Thoát QEMU rồi xem file bằng `hexdump -C env.img | head`. Tìm `bootdelay=5`. Bốn byte nằm trước biến
   đầu tiên dùng để làm gì?
3. Đổi `5` thành `9` trong file. Đó là byte ở offset `0x8f`, hệ thập phân là 143:

   ```sh
   printf 9 | dd of=env.img bs=1 seek=143 conv=notrunc
   ```

   Lần boot sau, đếm ngược sẽ bắt đầu từ mấy?

<details>
<summary>Đáp án</summary>

**1.** Cảnh báo `bad CRC` không còn, và đếm ngược bắt đầu từ 5:

```
Loading Environment from Flash... OK
...
Hit any key to stop autoboot: 5
```

**2.** Đó là CRC của environment đã lưu. Lần boot sau, U-Boot dùng nó để kiểm tra nội dung trong flash có
còn nguyên vẹn không:

```
$ hexdump -C env.img | head
00000000  64 f3 30 e8 61 72 63 68  3d 61 72 6d 00 62 61 75  |d.0.arch=arm.bau|
00000010  64 72 61 74 65 3d 31 31  35 32 30 30 00 62 6f 61  |drate=115200.boa|
...
00000080  20 2d 6c 62 00 62 6f 6f  74 64 65 6c 61 79 3d 35  | -lb.bootdelay=5|
...
```

CRC là một con số được tính từ một dãy byte. Chỉ cần một byte trong dãy thay đổi, CRC tính ra sẽ khác.
[Hình 1.6-1](#fig-envpack) cho thấy `saveenv` ghép CRC và các biến lại với nhau như thế nào
([`env_export()`](uboot:env/common.c#L582-L601)). Để dễ theo dõi, environment trong hình chỉ dài 16 byte và
có hai biến, `a=1` và `b=2`.

<figure class="figure" id="fig-envpack" data-fig="envpack"><svg viewBox="0 0 770 322" role="img" aria-label="Đóng gói một environment 16 byte"><defs><marker id="ah-envpack" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><text x="75" y="18" text-anchor="middle" class="ts">các biến trong RAM</text><rect x="10" y="28" width="130" height="42" rx="4" class="mem"/><text x="75" y="45" text-anchor="middle" class="ts mono">a=1</text><text x="75" y="62" text-anchor="middle" class="ts mono">b=2</text><path d="M140,49 L268,49" class="ln" marker-end="url(#ah-envpack)"/><circle cx="205" cy="49" r="9" class="step"/><text x="205" y="53" text-anchor="middle" class="stept">1</text><text x="270" y="18" class="ts">12 byte dữ liệu</text><rect x="270" y="28" width="40" height="42" rx="0" class="mem"/><text x="290" y="46" text-anchor="middle" class="ts mono">61</text><text x="290" y="63" text-anchor="middle" class="ts mono">a</text><rect x="310" y="28" width="40" height="42" rx="0" class="mem"/><text x="330" y="46" text-anchor="middle" class="ts mono">3d</text><text x="330" y="63" text-anchor="middle" class="ts mono">=</text><rect x="350" y="28" width="40" height="42" rx="0" class="mem"/><text x="370" y="46" text-anchor="middle" class="ts mono">31</text><text x="370" y="63" text-anchor="middle" class="ts mono">1</text><rect x="390" y="28" width="40" height="42" rx="0" class="mem"/><text x="410" y="46" text-anchor="middle" class="ts mono">00</text><rect x="430" y="28" width="40" height="42" rx="0" class="mem"/><text x="450" y="46" text-anchor="middle" class="ts mono">62</text><text x="450" y="63" text-anchor="middle" class="ts mono">b</text><rect x="470" y="28" width="40" height="42" rx="0" class="mem"/><text x="490" y="46" text-anchor="middle" class="ts mono">3d</text><text x="490" y="63" text-anchor="middle" class="ts mono">=</text><rect x="510" y="28" width="40" height="42" rx="0" class="mem"/><text x="530" y="46" text-anchor="middle" class="ts mono">32</text><text x="530" y="63" text-anchor="middle" class="ts mono">2</text><rect x="550" y="28" width="40" height="42" rx="0" class="mem"/><text x="570" y="46" text-anchor="middle" class="ts mono">00</text><rect x="590" y="28" width="40" height="42" rx="0" class="mem"/><text x="610" y="46" text-anchor="middle" class="ts mono">00</text><rect x="630" y="28" width="40" height="42" rx="0" class="mem"/><text x="650" y="46" text-anchor="middle" class="ts mono">00</text><rect x="670" y="28" width="40" height="42" rx="0" class="mem"/><text x="690" y="46" text-anchor="middle" class="ts mono">00</text><rect x="710" y="28" width="40" height="42" rx="0" class="mem"/><text x="730" y="46" text-anchor="middle" class="ts mono">00</text><rect x="120" y="112" width="140" height="34" rx="4" class="ub"/><text x="190" y="134" text-anchor="middle" class="ts">tính CRC</text><path d="M330,70 L330,129 L262,129" class="ln" marker-end="url(#ah-envpack)"/><circle cx="295" cy="129" r="9" class="step"/><text x="295" y="133" text-anchor="middle" class="stept">2</text><path d="M190,146 L190,196" class="ln" marker-end="url(#ah-envpack)"/><path d="M510,70 L510,196" class="ln" marker-end="url(#ah-envpack)"/><circle cx="190" cy="170" r="9" class="step"/><text x="190" y="174" text-anchor="middle" class="stept">3</text><circle cx="510" cy="129" r="9" class="step"/><text x="510" y="133" text-anchor="middle" class="stept">3</text><text x="100" y="222" text-anchor="end" class="ts mono">0xbe25cce7</text><rect x="110" y="198" width="40" height="42" rx="0" class="ub"/><text x="130" y="216" text-anchor="middle" class="ts mono">e7</text><rect x="150" y="198" width="40" height="42" rx="0" class="ub"/><text x="170" y="216" text-anchor="middle" class="ts mono">cc</text><rect x="190" y="198" width="40" height="42" rx="0" class="ub"/><text x="210" y="216" text-anchor="middle" class="ts mono">25</text><rect x="230" y="198" width="40" height="42" rx="0" class="ub"/><text x="250" y="216" text-anchor="middle" class="ts mono">be</text><rect x="270" y="198" width="40" height="42" rx="0" class="mem"/><text x="290" y="216" text-anchor="middle" class="ts mono">61</text><text x="290" y="233" text-anchor="middle" class="ts mono">a</text><rect x="310" y="198" width="40" height="42" rx="0" class="mem"/><text x="330" y="216" text-anchor="middle" class="ts mono">3d</text><text x="330" y="233" text-anchor="middle" class="ts mono">=</text><rect x="350" y="198" width="40" height="42" rx="0" class="mem"/><text x="370" y="216" text-anchor="middle" class="ts mono">31</text><text x="370" y="233" text-anchor="middle" class="ts mono">1</text><rect x="390" y="198" width="40" height="42" rx="0" class="mem"/><text x="410" y="216" text-anchor="middle" class="ts mono">00</text><rect x="430" y="198" width="40" height="42" rx="0" class="mem"/><text x="450" y="216" text-anchor="middle" class="ts mono">62</text><text x="450" y="233" text-anchor="middle" class="ts mono">b</text><rect x="470" y="198" width="40" height="42" rx="0" class="mem"/><text x="490" y="216" text-anchor="middle" class="ts mono">3d</text><text x="490" y="233" text-anchor="middle" class="ts mono">=</text><rect x="510" y="198" width="40" height="42" rx="0" class="mem"/><text x="530" y="216" text-anchor="middle" class="ts mono">32</text><text x="530" y="233" text-anchor="middle" class="ts mono">2</text><rect x="550" y="198" width="40" height="42" rx="0" class="mem"/><text x="570" y="216" text-anchor="middle" class="ts mono">00</text><rect x="590" y="198" width="40" height="42" rx="0" class="mem"/><text x="610" y="216" text-anchor="middle" class="ts mono">00</text><rect x="630" y="198" width="40" height="42" rx="0" class="mem"/><text x="650" y="216" text-anchor="middle" class="ts mono">00</text><rect x="670" y="198" width="40" height="42" rx="0" class="mem"/><text x="690" y="216" text-anchor="middle" class="ts mono">00</text><rect x="710" y="198" width="40" height="42" rx="0" class="mem"/><text x="730" y="216" text-anchor="middle" class="ts mono">00</text><text x="526" y="180" class="ts">16 byte cần lưu</text><path d="M430,240 L430,280" class="ln" marker-end="url(#ah-envpack)"/><circle cx="430" cy="259" r="9" class="step"/><text x="430" y="263" text-anchor="middle" class="stept">4</text><rect x="110" y="282" width="640" height="34" rx="4" class="mem"/><text x="430" y="304" text-anchor="middle" class="ts">flash</text></svg><figcaption><span class="fig-num">Hình 1.6-1.</span> Đóng gói một environment 16 byte.<ol><li>Ghi các biến nối tiếp nhau, mỗi biến kết thúc bằng một byte 0, rồi điền 0 vào chỗ còn lại.</li><li>Tính CRC của cả 12 byte. Kết quả là 0xbe25cce7.</li><li>Đặt CRC vào trước dữ liệu, byte thấp nhất đứng trước.</li><li>Ghi kết quả vào flash.</li></ol></figcaption></figure>

Environment trong `env.img` được đóng gói theo cùng cách đó, với 262140 byte dành cho các biến thay vì 12.

**3.** Đếm ngược bắt đầu từ 2, không phải 5 và cũng không phải 9:

```
*** Warning - bad CRC, using default environment
...
Hit any key to stop autoboot: 2
```

Lúc khởi động, U-Boot tính lại CRC của các biến và so với CRC đã lưu. Bạn đã sửa một biến mà không sửa CRC,
nên hai số khác nhau. U-Boot không biết byte nào sai, nên nó bỏ hết các biến đã lưu và dùng environment mặc
định. Muốn đổi một biến đã lưu, hãy dùng `setenv` rồi `saveenv`, vì `saveenv` tính lại CRC.

</details>

## Vì sao Orange Pi PC không có flinfo

Bài này so sánh hai bản build Arm. `flinfo` in thông tin về NOR flash. Lệnh này chạy được trên
`qemu_arm`:

```
=> flinfo

Bank # 1: CFI conformant flash (16 x 16)  Size: 32 MB in 256 Sectors
...
```

Gõ lệnh này ở prompt của Orange Pi PC thì U-Boot báo không có lệnh đó:

```
=> flinfo
Unknown command 'flinfo' - try 'help'
```

Bạn đã build cả hai từ cùng một cây mã nguồn. Hãy tìm xem vì sao chỉ một bên có lệnh này:

1. File C nào khai báo `flinfo`? Dòng trợ giúp ngắn của lệnh là `print FLASH memory information`.
2. File đó có được biên dịch cho `qemu_arm` không? Còn cho Orange Pi PC?
3. `CONFIG_CMD_FLASH` là setting đưa file này vào bản build. Nó có được bật trong `.config` của từng board
   không? Dựa vào phần cứng của hai board, vì sao lại như vậy?

<details>
<summary>Đáp án</summary>

**1.** `cmd/flash.c`. Tìm dòng trợ giúp, kèm cả dấu ngoặc kép:

```
$ git grep -n '"print FLASH memory information"'
cmd/flash.c:657:	"print FLASH memory information",
```

**2.** Chỉ được biên dịch cho `qemu_arm`. Khi `cmd/flash.c` được biên dịch, thư mục build có thêm file
`cmd/flash.o`, và chỉ một trong hai thư mục có file này:

```
$ ls build-qemu_arm/cmd/flash.o
build-qemu_arm/cmd/flash.o
$ ls build-orangepi_pc/cmd/flash.o
ls: cannot access 'build-orangepi_pc/cmd/flash.o': No such file or directory
```

Vậy code của `flinfo` có trong cây mã nguồn, nhưng không có trong U-Boot chạy trên Orange Pi PC. Vì thế
U-Boot ở đó không biết lệnh này.

**3.** Setting này bật ở `qemu_arm` và tắt ở Orange Pi PC. `.config` của Orange Pi PC không có dòng nào nhắc
tới nó:

```
$ grep CONFIG_CMD_FLASH build-qemu_arm/.config
CONFIG_CMD_FLASH=y
$ grep CONFIG_CMD_FLASH build-orangepi_pc/.config
```

Không có dòng nào nghĩa là board này không bật được setting đó, vì nó phụ thuộc vào một setting khác đang tắt.
Nếu board bật được mà setting đang tắt thì vẫn có một dòng. Lệnh `poweroff`, cũng không có trong bản build
này, là một ví dụ:

```
$ grep CONFIG_CMD_POWEROFF build-orangepi_pc/.config
# CONFIG_CMD_POWEROFF is not set
```

`CONFIG_CMD_FLASH` phụ thuộc vào driver NOR flash ([`cmd/Kconfig`](uboot:cmd/Kconfig#L1218-L1221)).
`qemu_arm` chạy từ NOR flash và lưu environment ở đó, nên bản build của nó có driver này. Orange Pi PC boot từ
thẻ SD, và bản build của nó không có. [Mục 2.1](/understanding-uboot/vi/build-system/kconfig/#những-setting-cần-nhau) giải thích các setting phụ thuộc vào nhau ra sao.

Khi một board không biết một lệnh mà bạn đọc được ở đâu đó, hãy kiểm tra ba thứ vừa rồi: file C, file `.o`
và setting.

</details>

## Hai dòng trong log

Ở bài này bạn dừng U-Boot hai lần trong một lần chạy. Lần đầu ngay trước khi nó in `DRAM:`, lần sau ngay
trước khi nó in `Net:`.

1. Hai hàm nào in ra hai dòng này trong boot log của `qemu_arm`? Cả hai đều nằm trong `common/`.
2. Lúc in mỗi dòng, U-Boot đang chạy trong flash hay trong RAM? Xem lại
   [Hình 1.3-1](/understanding-uboot/vi/intro/first-boot/#fig-log).
3. Chạy QEMU với `-s -S` rồi dùng GDB dừng ở cả hai hàm. Giữa hai lần dừng, bạn phải làm thêm việc gì?

<details>
<summary>Đáp án</summary>

**1.** [`announce_dram_init()`](uboot:common/board_f.c#L184-L188) và
[`initr_net()`](uboot:common/board_r.c#L499-L508). Tìm đoạn chữ được in, rồi từ dòng tìm thấy nhìn lên trên để
biết tên hàm:

```
$ git grep -n '"DRAM:' common/
common/board_f.c:186:	puts("DRAM:  ");
$ git grep -n '"Net:' common/
common/board_r.c:501:	puts("Net:   ");
```

**2.** U-Boot in `DRAM:` khi còn chạy trong flash, trước relocation. Nó in `Net:` từ bản copy trong RAM, sau
relocation.

**3.** Phải nạp lại symbol với `reloc off` cộng thêm vào. Ở lần dừng đầu, địa chỉ trong file ELF vẫn đúng, vì
U-Boot còn chạy trong flash:

```
(gdb) target remote :1234
...
(gdb) break announce_dram_init
Breakpoint 1 at 0x2acc8: file ../common/board_f.c, line 186.
(gdb) continue

Breakpoint 1, announce_dram_init () at ../common/board_f.c:186
186		puts("DRAM:  ");
```

Lúc này terminal của QEMU mới chỉ có banner. `initr_net()` sẽ chạy từ bản copy trong RAM, nên hãy nạp lại
symbol rồi đặt breakpoint thứ hai:

```
(gdb) symbol-file
...
(gdb) add-symbol-file build-qemu_arm/u-boot -o 0x7f6c6000
...
(gdb) break initr_net
Breakpoint 2 at 0x7f6f1400: file ../common/board_r.c, line 501.
(gdb) continue

Breakpoint 2, initr_net () at ../common/board_r.c:501
501		puts("Net:   ");
```

Dòng cuối trong terminal của QEMU giờ là `No USB controllers found`, dòng ngay trước `Net:`. Địa chỉ của
hai breakpoint cũng cho biết U-Boot ở đâu trong mỗi lần dừng: `0x2acc8` nằm trong flash, còn `0x7f6f1400`
nằm gần đỉnh RAM. Nếu không nạp lại symbol, breakpoint thứ hai sẽ nằm ở một địa chỉ trong flash và không
bao giờ dừng.

</details>

## Ghi vượt quá cuối RAM

Chạy lại `qemu_arm` với `-m 1G`. Tham số thứ ba của `mw` cho biết cần ghi bao nhiêu số, nên lệnh dưới đây
ghi `0x12345678` tám lần, bắt đầu từ `0x7ffffff0`. Địa chỉ này nằm trong RAM, nhưng U-Boot vẫn crash:

```
=> mw.l 0x7ffffff0 0x12345678 8
data abort
pc : [<7f6e22c4>]	   lr : [<7f75fa74>]
reloc pc : [<0001c2c4>]	   lr : [<00099a74>]
sp : 7e564e98  ip : 00000098	 fp : 7f6fa448
r10: 00000004  r9 : 7e685e80	 r8 : 00000004
r7 : 7e6b9c58  r6 : 12345678	 r5 : 00000004  r4 : 7ffffff0
r3 : 80000000  r2 : 00000010	 r1 : 00000000  r0 : 00000003
...
```

1. Dòng code nào gây lỗi?
2. Trong các thanh ghi `r0` tới `r10`, thanh ghi nào chứa địa chỉ mà CPU không ghi được? Vì sao bạn biết?
3. U-Boot đã ghi được mấy trong tám số trước khi crash?

Với câu 3, hãy tính trước, rồi kiểm tra bằng `md.l` ở prompt sau khi reset. QEMU giữ nguyên nội dung của RAM
khi reset.

<details>
<summary>Đáp án</summary>

**1.** Dòng 170 của `cmd/mem.c`. Tra `reloc pc` trong file ELF:

```
$ arm-linux-gnueabihf-addr2line -f -e build-qemu_arm/u-boot 0x1c2c4
do_mem_mw
.../u-boot/build-qemu_arm/../cmd/mem.c:170
```

Dòng này nằm trong vòng lặp của [`do_mem_mw()`](uboot:cmd/mem.c#L168-L178), hàm đằng sau `mw`:

```c showLineNumbers startLineNumber=168
	while (count-- > 0) {
		if (size == 4)
			*((u32 *)buf) = (u32)writeval;
```

Mỗi vòng lặp ghi một số vào địa chỉ trong `buf`, rồi tăng `buf` thêm kích thước của số đó, ở đây là bốn byte.

**2.** `r3`, với giá trị `0x80000000`. RAM kết thúc ở `0x7fffffff`, nên địa chỉ này nằm ngoài vùng RAM. Có hai
thanh ghi khác cũng dễ nhận ra. `r4` chứa `0x7ffffff0`, địa chỉ bạn đã gõ, và nó nằm trong RAM. `r6` chứa
`0x12345678`, số đang được ghi.

**3.** Bốn. Từ `0x7ffffff0` tới cuối RAM ở `0x7fffffff` có 16 byte, đủ chỗ cho bốn số, mỗi số bốn byte. Số thứ năm
phải ghi vào `0x80000000`, và U-Boot crash ở đó. Sau khi reset, bốn số đầu vẫn còn trong RAM:

```
=> md.l 0x7ffffff0 4
7ffffff0: 12345678 12345678 12345678 12345678  xV4.xV4.xV4.xV4.
```

Địa chỉ bắt đầu đúng, nhưng số lượng quá lớn. Trong code của U-Boot, một vòng lặp chạy quá cuối buffer cũng
có thể crash như vậy, ở một dòng code trông không có gì sai. Khi gặp lỗi kiểu này, hãy kiểm tra vòng lặp bắt
đầu từ đâu và được yêu cầu chạy bao xa.

</details>
