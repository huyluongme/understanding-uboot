---
title: "Chapter 3: Boot flow"
description: "U-Boot's code from the first instruction after reset, through board_init_f, relocation and board_init_r, to the command prompt."
draft: true
sidebar:
  order: 0
  label: Overview
---

U-Boot's code from the first instruction after reset, through board_init_f, relocation and board_init_r, to the command prompt.

## In this chapter

- 3.1 The big picture: board_init_f, relocation and board_init_r
- 3.2 Just enough Armv7 to read U-Boot
- 3.3 From reset to _main
- 3.4 _main, global data and the early malloc
- 3.5 board_init_f and the memory map
- 3.6 Relocation
- 3.7 board_init_r
- 3.8 main_loop, autoboot and the command line
- 3.9 MMU and caches
- 3.10 Exercises

Sections appear here as they are written.
