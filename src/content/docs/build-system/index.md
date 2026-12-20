---
title: "Chapter 2: Build system"
description: "How a board configuration turns into a binary: Kconfig, Kbuild, binman and the linker script."
sidebar:
  order: 0
  label: Overview
---

Building U-Boot takes two `make` commands, one to pick a board and one to compile. This chapter explains
what they do: how a defconfig of a few lines becomes hundreds of settings, how those settings decide which
files are compiled, and how the results are put together into the image that goes onto a board. Its last part
is about the linker script, the file that decides where each piece of U-Boot sits in memory.

You need this whenever you change U-Boot. A new command or driver needs a setting and a line in a Makefile,
and a new board needs a defconfig. Chapter 3 needs it too, because the start-up code uses addresses that come
from the linker script.

Read the sections in order. They use the `qemu_arm` and Orange Pi PC builds from
[Section 1.2](/understanding-uboot/intro/lab-setup/), and the chapter ends with exercises on all of them.

## What you can do after this chapter

- Turn a feature on or off for a board, and find out why a setting does not change.
- Add a source file to the build, for U-Boot proper, for SPL or for both.
- Tell what the files in a build directory are, and which one goes onto the board.
- Find where a function or a variable ends up in memory.
