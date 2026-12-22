# Glossary (EN → VI)

How terms are written in the Vietnamese pages. Most U-Boot terms stay in English because that is
what Vietnamese engineers say and search for; explain them on first use instead of translating.
Add new terms here as sections introduce them.

## Kept in English

boot ROM, bootloader, SPL, TPL, VPL, relocation, relocate, device tree, Driver Model, uclass,
udevice, driver, probe, bind, global data (`gd`), early malloc, linker script, section, BSS,
stack, heap, cache, MMU, exception level (EL), defconfig, Kconfig, Kbuild, environment (env),
bootcmd, bootflow, bootdev, bootmeth, FIT image, payload, handoff, bloblist, board, SoC, DRAM,
SRAM, flash, eMMC, UART, console, debug UART, breakpoint, backtrace, patch, upstream, mainline,
port, bring-up, lab, target, host, cross compiler, out-of-tree, symbol, offset, prompt,
banner, warning, option, inline, stage, boot device, BootROM (as the vendor docs write it),
boot log, command, command line, autoboot, heap, sector, bank (flash), magic number, big-endian,
little-endian, alias, framework, bootdev, bootmeth, standard boot,
exception level (EL), stack pointer, program counter, frame pointer, link register (in prose),
platform register, callee-saved, literal pool, disassembler, disassemble, preprocessor, errata,
interrupt, exception, handler, panic, trap, alias (instruction), offset, inline assembly, hypervisor,
secure monitor, secure / non-secure, load, store, revision,
synchronous exception, data abort, exception class, translation fault, permission fault,
alignment fault, external abort, frame record, unwind (thông tin unwind), entry (vector table),
pre-console buffer, init call, attach (GDB), trace, guest, monitor (QEMU), device memory, imply (Kconfig),
JTAG probe, symbol (GDB), prefetch abort, debugger, setting (Kconfig), entry (Kconfig, linker list), menu, macro,
object file, archive, linker, linker list, image, header, checksum, flag, undefined instruction,
controller (DRAM controller, MMC controller; "bộ điều khiển" only to explain it once)

## Translated

| English | Tiếng Việt |
|---|---|
| boot flow | quy trình boot |
| embedded board | board nhúng |
| boot chain | chuỗi boot |
| memory map | sơ đồ bộ nhớ |
| source code | mã nguồn |
| (to) initialize | khởi tạo |
| reset | reset (verb), lúc reset |
| register (CPU) | thanh ghi |
| instruction | lệnh |
| address | địa chỉ |
| function | hàm |
| file | file |
| folder / directory | thư mục |
| (to) build | build |
| (to) emulate / emulator | giả lập / trình giả lập |
| real hardware | phần cứng thật |
| step | bước |
| overview | tổng quan |
| chapter | chương |
| section (of a chapter, e.g. 1.6) | mục |
| book | sách |
| preface | lời nói đầu |
| title page | trang tiêu đề |
| copyright page | trang bản quyền |
| edition | ấn bản |
| exercises | bài tập |
| side remark (note box) | nhận xét bên lề |
| contents (the Contents page) | mục lục |
| key points (box) | điểm chính |
| storage | lưu trữ |
| security | bảo mật |
| signature | chữ ký |
| link address | địa chỉ link |
| regulator (power) | chip ổn áp |
| core voltage | điện áp nhân CPU |
| clock frequency | xung nhịp |
| partition | phân vùng |
| power of two | lũy thừa của 2 |
| link register | thanh ghi link |
| peripheral | ngoại vi |
| filesystem | filesystem (kept) |
| countdown | đếm ngược |
| real-time clock (RTC) | đồng hồ thời gian thực (RTC) |
| Tab completion | Tab để tự hoàn thành |
| general-purpose register | thanh ghi đa dụng |
| system register | thanh ghi hệ thống |
| condition flags | cờ điều kiện |
| (to) branch / branch instruction | nhảy / lệnh nhảy |
| calling convention | quy ước gọi hàm |
| return address | địa chỉ trả về |
| operand / destination operand | toán hạng / toán hạng đích |
| floating point | dấu phẩy động |
| mask (interrupt) bit | bit che (interrupt) |
| shift right | dịch phải |
| fault status code | mã trạng thái lỗi (fault status code) |
| crash report | báo cáo crash |
| vector table | bảng vector |
| (to) step through (code) | chạy từng lệnh |
| unaligned access | truy cập không căn chỉnh (unaligned) |
| translation tables (MMU) | bảng dịch địa chỉ |
| caller | hàm gọi / hàm đã gọi |
| debug port | cổng debug |
| (to) hang | bị treo |
| placeholder value | giá trị tạm |
| debug message | thông báo debug |
| map file (`u-boot.map`) | file map |
| compiler | trình biên dịch |
| start-up code | code khởi động |
| copy (of U-Boot in RAM) | bản chép |
| padding | phần đệm |
| array | mảng |
| counter | bộ đếm |
| initial value | giá trị ban đầu |
