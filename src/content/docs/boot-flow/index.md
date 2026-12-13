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
- 3.2 From reset to _main
- 3.3 _main, global data and the early malloc
- 3.4 board_init_f and the memory map
- 3.5 Relocation
- 3.6 board_init_r
- 3.7 main_loop, autoboot and the command line
- 3.8 MMU and caches
- 3.9 Exercises

Sections appear here as they are written.
