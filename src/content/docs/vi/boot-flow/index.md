---
title: "Chương 3: Quy trình boot"
description: "Code của U-Boot từ lệnh đầu tiên sau reset, qua board_init_f, relocation và board_init_r, tới dấu nhắc lệnh."
draft: true
sidebar:
  order: 0
  label: Tổng quan
---

Code của U-Boot từ lệnh đầu tiên sau reset, qua board_init_f, relocation và board_init_r, tới dấu nhắc lệnh.

## Trong chương này

- 3.1 Bức tranh tổng thể: board_init_f, relocation và board_init_r
- 3.2 Vừa đủ Armv7 để đọc U-Boot
- 3.3 Từ reset tới _main
- 3.4 _main, global data và early malloc
- 3.5 board_init_f và sơ đồ bộ nhớ
- 3.6 Relocation
- 3.7 board_init_r
- 3.8 main_loop, autoboot và dòng lệnh
- 3.9 MMU và cache
- 3.10 Bài tập

Các mục sẽ xuất hiện ở đây khi được viết xong.
