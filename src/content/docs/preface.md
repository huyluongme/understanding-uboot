---
title: Preface
description: What this book is about, who it is for, what you need and how to read it.
---

U-Boot is the bootloader on many embedded Linux boards. It runs before the Linux kernel, sets up
the hardware, loads the kernel and starts it. When it works, nobody looks at it. When a board does
not boot, or a new board needs U-Boot, someone has to read its code, and there is a lot of it. The
v2026.10 release has about four million lines of C and assembly, and 1,534 ready-made board
configurations.

This book explains that code. It follows U-Boot from the first instruction after reset to the
command prompt, then covers the parts you work on when you change it: the build system, how U-Boot
describes hardware and binds drivers to it, its subsystems, the small first stage that some chips
need, booting the kernel, and board ports. The goal is that after reading it in order you
understand how U-Boot's code is organised and written, and can write and change it yourself: a
driver, a command, a port to a new board.

## Who this book is for

The book is for engineers and students who work with embedded Linux and want to understand the
bootloader, not only use it. You need to be at home on a Linux command line and able to read C.
You do not need to know U-Boot, ARM assembly or how a board boots. The book explains each of these
where it first comes up.

## What you need

You need a Linux PC. The book uses Ubuntu, and [Section 1.2](/understanding-uboot/intro/lab-setup/)
lists the packages to install. The first nine chapters need no board, because their labs run U-Boot
in three ways on your own machine:

- **sandbox**, U-Boot built as an ordinary Linux program,
- **qemu_arm**, U-Boot on `virt`, a 32-bit Arm machine in QEMU, a program that emulates a whole
  computer,
- **orangepi_pc**, U-Boot on QEMU's model of the Orange Pi PC board.

Chapter 10 moves to a real board. To follow it you need an Orange Pi PC, the same board that QEMU
emulates above.

## How the book is organised

The book has ten chapters and an appendix:

1. Getting started: how a board boots and where U-Boot sits, the lab, the boot log, the source
   tree, and debugging.
2. Build system: how a board configuration turns into a binary, and where everything ends up in
   memory.
3. Boot flow: enough ARM assembly to read the start-up code, then U-Boot's code from the first
   instruction after reset to the command prompt. This chapter is the core of the book.
4. Device tree & Driver Model: how U-Boot describes hardware and binds drivers to it.
5. How the code is organised: the layers of the source tree, how generic code reaches the code of
   one board, and the rules U-Boot code is written by.
6. Writing code: a command, a driver, a uclass and a driver on a bus, each with a test, the clocks,
   resets and GPIOs a driver asks for, then a fix to existing code.
7. Booting an OS: where images come from, how a kernel is started, and how to change the way a
   board boots.
8. SPL: the SPL (Secondary Program Loader), the small first stage that some chips need, and how it
   brings up the main memory.
9. Porting a board: what a board port is made of, and a new board built from scratch on QEMU.
10. On real hardware: the same work on a real board.

The appendix holds reference pages: a glossary, a command cheat sheet and other tables you come
back to. The book uses 32-bit Arm throughout, and one appendix page shows what changes on 64-bit
Arm.

Read the chapters in order. Each section uses only what the sections before it explained. Each
chapter ends with exercises on the lab, with answers.

## Conventions

Commands are shown with the prompt of the program you type them into:

| Prompt | Where you type the command |
|---|---|
| `$` | the shell on your Linux PC |
| `=>` | U-Boot's command line |
| `(gdb)` | GDB, the GNU debugger |

Long output is trimmed, and the lines left out are marked `...`.

Names of functions and files link to U-Boot's source at the release the book uses, for example
[board_init_f](uboot:common/board_f.c#L1073). Figures are numbered by section: Figure 1.2-1 is the
first figure of Section 1.2. Sections and their headings are numbered the same way, so 3.6.2 is the
second part of Section 3.6.

An abbreviation is spelled out the first time the book uses it. Side remarks, such as where QEMU
differs from a real board, sit in boxes like this one:

:::note[A side remark]
Nothing in a box like this is needed to follow the main text.
:::

## Versions

The book is written against U-Boot **v2026.10**. U-Boot makes a release
[about every three months](uboot:doc/develop/release_cycle.rst#L9-L10), so you may be using a
different one. Most of what you read still applies then, but line numbers and addresses will differ.

## Feedback

I co-wrote this book with Claude, an AI model by Anthropic. If you find a mistake, please open an issue on
[GitHub](https://github.com/huyluongme/understanding-uboot).

<p class="preface-signature">Huy D. Luong<br>December 2026</p>
