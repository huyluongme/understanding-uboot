---
title: "Chapter 1: Getting started"
description: "How a board boots and where U-Boot sits, a lab to run it on, its boot log and source tree, the assembly it starts with, and debugging."
sidebar:
  order: 0
  label: Overview
---

This chapter takes you from knowing nothing about U-Boot to reading the first code it runs. It
starts with how an embedded board boots and where U-Boot sits in that sequence, then sets up a lab
that runs U-Boot on your own PC, with no board.

Every section after that uses the lab. You boot U-Boot and read its log, find the code behind what
you saw, learn enough Arm assembly to read U-Boot's start-up code, and stop U-Boot in a debugger
when something goes wrong.

Read the sections in order. The exercises in Section 1.7 use all of them.

## What you can do after this chapter

- Build U-Boot for three targets, run it on your PC and stop it in a debugger.
- Read U-Boot's boot log, and find the code that printed any line of it.
- Tell which source files a build uses.
- Read the first assembly code U-Boot runs.
- When U-Boot crashes, find the line of code that caused it.
