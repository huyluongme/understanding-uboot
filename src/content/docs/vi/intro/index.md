---
draft: true
title: "Phần 1: Nhập môn"
description: "Từ lúc board được cấp nguồn tới lúc đọc được code U-Boot: chuỗi boot, lab, cây mã nguồn, assembly ARM và debug."
sidebar:
  order: 0
  label: Tổng quan
---

Phần này đưa bạn từ con số không tới chỗ đọc được code khởi động của U-Boot. Bạn chỉ cần quen dùng
dòng lệnh Linux và đọc được C. Mọi thứ khác, từ cách một board nhúng khởi động tới phần assembly ARM
chạy trước mọi dòng C, đều được giải thích ở chỗ nó xuất hiện lần đầu.

Cách tiếp cận là chạy trước, đọc sau. Bài đầu tiên vẽ bức tranh chung và không cần lab. Bài thứ hai
dựng một lab chạy U-Boot ngay trên máy tính của bạn, không cần board, và mọi bài sau đều dùng lab đó:
để xem U-Boot boot, để tìm đoạn code đứng sau những gì bạn thấy, để đọc assembly của nó, và để debug
khi nó hỏng. [Hình 1-1](#fig-part1) cho thấy lộ trình.

<figure class="figure" id="fig-part1" data-fig="part1"><svg viewBox="0 0 770 280" role="img" aria-label="Lộ trình Phần 1"><defs><marker id="ah-part1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><a href="/understanding-uboot/vi/intro/what-is-uboot/"><rect x="0" y="20" width="170" height="60" rx="4" class="mem"/><text x="85" y="48" text-anchor="middle" class="t">1.1 U-Boot là gì</text><text x="85" y="64" text-anchor="middle" class="ts">bức tranh chuỗi boot</text></a><a href="/understanding-uboot/vi/intro/lab-setup/"><rect x="200" y="20" width="170" height="60" rx="4" class="ub"/><text x="285" y="48" text-anchor="middle" class="t">1.2 Dựng lab</text><text x="285" y="64" text-anchor="middle" class="ts">U-Boot chạy trên QEMU</text></a><a href="/understanding-uboot/vi/intro/first-boot/"><rect x="400" y="20" width="170" height="60" rx="4" class="ub"/><text x="485" y="48" text-anchor="middle" class="t">1.3 Boot lần đầu</text><text x="485" y="64" text-anchor="middle" class="ts">đọc log, dùng prompt</text></a><a href="/understanding-uboot/vi/intro/reading-the-source/"><rect x="600" y="20" width="170" height="60" rx="4" class="ub"/><text x="685" y="48" text-anchor="middle" class="t">1.4 Mã nguồn</text><text x="685" y="64" text-anchor="middle" class="ts">tìm code sau một dòng log</text></a><a href="/understanding-uboot/vi/intro/armv8-primer/"><rect x="0" y="150" width="170" height="60" rx="4" class="ub"/><text x="85" y="178" text-anchor="middle" class="t">1.5 ARMv8</text><text x="85" y="194" text-anchor="middle" class="ts">đọc assembly khởi động</text></a><a href="/understanding-uboot/vi/intro/debug-toolkit/"><rect x="200" y="150" width="170" height="60" rx="4" class="ub"/><text x="285" y="178" text-anchor="middle" class="t">1.6 Debug</text><text x="285" y="194" text-anchor="middle" class="ts">tìm vì sao nó crash</text></a><a href="/understanding-uboot/vi/intro/exercises/"><rect x="400" y="150" width="170" height="60" rx="4" class="note"/><text x="485" y="178" text-anchor="middle" class="t">1.7 Bài tập</text><text x="485" y="194" text-anchor="middle" class="ts">tự làm trên lab</text></a><path d="M170,50.0 L198,50.0" class="ln" marker-end="url(#ah-part1)"/><path d="M370,50.0 L398,50.0" class="ln" marker-end="url(#ah-part1)"/><path d="M570,50.0 L598,50.0" class="ln" marker-end="url(#ah-part1)"/><path d="M170,180.0 L198,180.0" class="ln" marker-end="url(#ah-part1)"/><path d="M370,180.0 L398,180.0" class="ln" marker-end="url(#ah-part1)"/><path d="M685.0,80 L685.0,105 L85.0,105 L85.0,148" class="ln" marker-end="url(#ah-part1)"/><text x="0" y="228" class="ts">đọc lướt nếu đã biết assembly ARM</text><rect x="0" y="254" width="14" height="14" rx="3" class="mem"/><text x="20" y="265" class="ts">chỉ đọc</text><rect x="92.2" y="254" width="14" height="14" rx="3" class="ub"/><text x="112.2" y="265" class="ts">dùng lab</text><rect x="191" y="254" width="14" height="14" rx="3" class="note"/><text x="211" y="265" class="ts">bài tập</text></svg><figcaption><span class="fig-num">Hình 1-1.</span> Lộ trình Phần 1. Mỗi bài dùng các bài trước nó. Bấm vào một ô để mở bài.</figcaption></figure>

Hãy đọc các bài theo thứ tự, vì mỗi bài dựa trên các bài trước. Nếu đã đọc được assembly ARM, bạn có
thể đọc lướt bài 1.5. Bài tập ở bài 1.7 gom cả phần lại. Hãy làm sau bài 1.6.

## Sau phần này bạn làm được gì

- Build U-Boot cho ba target, chạy nó trên máy tính của bạn, và dừng nó trong debugger.
- Đọc boot log của U-Boot, và tìm ra đoạn code đã in bất kỳ dòng nào trong đó.
- Biết một bản build dùng những file mã nguồn nào.
- Đọc phần code assembly đầu tiên mà U-Boot chạy.
- Khi U-Boot crash, tìm ra dòng code gây lỗi.
