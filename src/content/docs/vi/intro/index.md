---
title: "Chương 1: Nhập môn"
description: "Board boot thế nào và U-Boot nằm ở đâu, một lab để chạy nó, boot log và cây mã nguồn, và cách debug."
sidebar:
  order: 0
  label: Tổng quan
---

Chương này đưa bạn từ chỗ chưa biết gì về U-Boot tới chỗ chạy được nó, đọc được những gì nó in ra
và tìm ra code đằng sau. Chương bắt đầu bằng cách một board nhúng khởi động và U-Boot nằm ở đâu
trong quá trình đó, rồi dựng một lab chạy U-Boot trên máy tính của bạn, không cần board.

Từ đó trở đi, mục nào cũng dùng lab. Bạn boot U-Boot và đọc log của nó, tìm đoạn code đứng sau những
gì vừa thấy, và dừng U-Boot trong debugger khi có gì đó hỏng.

Hãy đọc các mục theo thứ tự. Bài tập ở [Mục 1.6](/understanding-uboot/vi/intro/exercises/) dùng tới tất cả các mục trước.

## Sau chương này bạn làm được gì

- Build U-Boot cho ba target, chạy nó trên máy tính của bạn và dừng nó trong debugger.
- Đọc boot log của U-Boot, và tìm ra đoạn code đã in bất kỳ dòng nào trong đó.
- Biết một bản build dùng những file mã nguồn nào.
- Khi U-Boot crash, tìm ra dòng code gây lỗi.
