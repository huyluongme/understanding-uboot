---
title: Lời nói đầu
description: Sách viết về gì, dành cho ai, cần chuẩn bị gì và đọc thế nào.
---

U-Boot là bootloader trên nhiều board Linux nhúng. Nó chạy trước Linux kernel, khởi tạo
phần cứng, nạp kernel vào bộ nhớ rồi khởi động kernel. Khi mọi thứ chạy tốt, không ai để ý tới nó.
Nhưng khi board không boot được, hoặc khi cần đưa U-Boot lên một board mới, sẽ có người phải đọc
code của nó, và code đó rất nhiều. Bản v2026.10 có khoảng bốn triệu dòng C và assembly, cùng 1.534
cấu hình board có sẵn.

Sách này giải thích phần code đó. Sách đi theo U-Boot từ lệnh đầu tiên sau reset tới dấu nhắc
lệnh, rồi đi qua những phần bạn đụng tới khi sửa U-Boot: hệ thống build, cách U-Boot mô tả phần
cứng và gắn driver vào đó, các subsystem, tầng khởi động nhỏ đầu tiên mà một số chip cần, cách boot
kernel và cách port board. Mục tiêu là sau khi đọc hết theo thứ tự, bạn hiểu code U-Boot được tổ
chức và viết ra sao, và tự viết, tự sửa được nó: một driver, một command, một bản port cho board
mới.

## Sách dành cho ai

Sách dành cho kỹ sư và sinh viên làm việc với Linux nhúng, muốn hiểu bootloader chứ không chỉ dùng
nó. Bạn cần biết dùng dòng lệnh Linux và đọc hiểu được code C. Bạn không cần biết trước U-Boot,
assembly ARM hoặc cách một board khởi động. Sách giải thích từng thứ đó ở chỗ nó xuất hiện lần đầu.

## Cần chuẩn bị gì

Bạn cần một máy tính chạy Linux. Sách dùng Ubuntu, và [Mục 1.2](/understanding-uboot/vi/intro/lab-setup/)
liệt kê các gói cần cài. Chín chương đầu không cần board, vì các bài lab chạy U-Boot theo ba cách
trên máy của bạn:

- **sandbox**, U-Boot được build thành một chương trình Linux bình thường,
- **qemu_arm**, U-Boot chạy trên `virt`, một máy Arm 32-bit của QEMU, chương trình giả lập cả một
  chiếc máy tính,
- **orangepi_pc**, U-Boot chạy trên mô hình board Orange Pi PC của QEMU.

Chương 10 chuyển sang board thật. Muốn làm theo chương này, bạn cần một board Orange Pi PC, cùng
loại board mà QEMU giả lập ở trên.

## Sách được tổ chức thế nào

Sách có mười chương và một phụ lục:

1. Nhập môn: một board khởi động thế nào và U-Boot nằm ở đâu, lab, boot log, cây mã nguồn, và
   cách debug.
2. Hệ thống build: một cấu hình board trở thành file binary ra sao, và mọi thứ nằm ở đâu trong bộ
   nhớ.
3. Quy trình boot: đủ assembly ARM để đọc code khởi động, rồi code của U-Boot từ lệnh đầu tiên
   sau reset tới dấu nhắc lệnh. Đây là chương trọng tâm của sách.
4. Device tree và Driver Model: U-Boot mô tả phần cứng và gắn driver vào nó thế nào.
5. Code được tổ chức thế nào: các lớp của cây mã nguồn, cách code chung gọi tới code của một board,
   và các quy tắc viết code của U-Boot.
6. Viết code: một command, một driver, một uclass và một driver trên bus, mỗi thứ kèm test, các
   clock, reset và GPIO mà driver cần, rồi sửa một lỗi trong code có sẵn.
7. Boot hệ điều hành: image đến từ đâu, kernel được khởi động thế nào, và cách thay đổi cách một
   board boot.
8. SPL: SPL (Secondary Program Loader), tầng khởi động nhỏ đầu tiên mà một số chip cần, và cách nó
   khởi tạo bộ nhớ chính.
9. Port board: một bản port board gồm những gì, và một board mới dựng từ đầu trên QEMU.
10. Trên board thật: làm lại những việc đó trên một board thật.

Phụ lục gồm các trang tra cứu: bảng thuật ngữ, bảng tóm tắt command và những bảng khác bạn sẽ quay
lại xem. Sách dùng Arm 32-bit xuyên suốt, và một trang trong phụ lục cho biết những gì thay đổi trên
Arm 64-bit.

Hãy đọc các chương theo thứ tự. Mỗi mục chỉ dùng những gì các mục trước đã giải thích. Cuối mỗi
chương có bài tập trên lab, kèm đáp án.

## Quy ước

Mỗi lệnh được ghi kèm dấu nhắc của chương trình mà bạn gõ lệnh vào:

| Dấu nhắc | Gõ lệnh ở đâu |
|---|---|
| `$` | shell trên máy Linux của bạn |
| `=>` | dòng lệnh của U-Boot |
| `(gdb)` | GDB, trình debug của GNU |

Output dài được cắt bớt, và chỗ lược đi được đánh dấu `...`.

Tên hàm và tên file có link tới mã nguồn U-Boot ở phiên bản sách dùng, ví dụ
[board_init_f](uboot:common/board_f.c#L1073). Hình được đánh số theo mục: Hình 1.2-1 là hình đầu
tiên của Mục 1.2. Các mục và đề mục bên trong cũng được đánh số như vậy, nên 3.6.2 là phần thứ hai
của Mục 3.6.

Mỗi từ viết tắt được viết đầy đủ ở lần đầu sách dùng tới. Các nhận xét bên lề, như chỗ QEMU khác
với board thật, nằm trong những hộp như thế này:

:::note[Một nhận xét bên lề]
Không cần đọc hộp như thế này để theo kịp phần chính.
:::

## Phiên bản

Sách được viết dựa trên U-Boot **v2026.10**. U-Boot ra một bản phát hành
[khoảng ba tháng một lần](uboot:doc/develop/release_cycle.rst#L9-L10), nên bạn có thể đang dùng một
bản khác. Khi đó phần lớn nội dung vẫn đúng, nhưng số dòng và địa chỉ sẽ khác.

## Góp ý

Tôi viết cuốn sách này chung với Claude, một mô hình AI của Anthropic. Nếu bạn thấy lỗi, hãy mở một issue trên
[GitHub](https://github.com/huyluongme/understanding-uboot).

<p class="preface-signature">Lương Đức Huy<br>Tháng 12 năm 2026</p>
