---
title: "Chương 2: Hệ thống build"
description: "Một cấu hình board trở thành file binary ra sao: Kconfig, Kbuild, binman và linker script."
sidebar:
  order: 0
  label: Tổng quan
---

Build U-Boot cần hai lệnh `make`, một lệnh chọn board và một lệnh biên dịch. Chương này giải thích hai lệnh đó
làm gì: một defconfig chỉ vài dòng trở thành hàng trăm setting ra sao, các setting đó quyết định những file nào
được biên dịch, và kết quả được ghép lại thành image để đưa lên board như thế nào. Phần cuối chương nói về
linker script, file quyết định mỗi phần của U-Boot nằm ở đâu trong bộ nhớ.

Bạn cần những kiến thức này mỗi khi sửa U-Boot. Một command hoặc driver mới cần một setting và một dòng trong
Makefile, còn một board mới cần một defconfig. Chương 3 cũng cần tới chúng, vì code khởi động dùng các địa chỉ
lấy từ linker script.

Hãy đọc các mục theo thứ tự. Các mục dùng bản build `qemu_arm` và Orange Pi PC từ
[Mục 1.2](/understanding-uboot/vi/intro/lab-setup/), và cuối chương có bài tập cho cả chương.

## Sau chương này bạn làm được gì

- Bật hoặc tắt một tính năng cho một board, và tìm ra vì sao một setting không chịu đổi.
- Thêm một file mã nguồn vào bản build, cho U-Boot proper, cho SPL hoặc cho cả hai.
- Biết các file trong thư mục build là gì, và file nào được đưa lên board.
- Tìm được một hàm hoặc một biến nằm ở đâu trong bộ nhớ.
