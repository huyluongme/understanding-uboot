---
draft: true
title: "Part 1: Getting started"
description: "From a board's power-on to reading U-Boot's code: the boot chain, a lab, the source tree, ARM assembly and debugging."
sidebar:
  order: 0
  label: Overview
---

This part takes you from nothing to reading U-Boot's start-up code. You need to be at home on a
Linux command line and able to read C. Everything else, from how an embedded board boots to the
ARM assembly that runs before any C code, is explained where it first comes up.

The approach is to run things before reading about them. The first post draws the big picture and
needs no lab. The second builds a lab that runs U-Boot on your own computer, with no board, and
every post after it uses that lab: to watch U-Boot boot, to find the code behind what you saw, to
read its assembly, and to debug it when it breaks. [Figure 1-1](#fig-part1) shows the path.

<figure class="figure" id="fig-part1" data-fig="part1"><svg viewBox="0 0 770 280" role="img" aria-label="The path through Part 1"><defs><marker id="ah-part1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs><a href="/understanding-uboot/intro/what-is-uboot/"><rect x="0" y="20" width="170" height="60" rx="4" class="mem"/><text x="85" y="48" text-anchor="middle" class="t">1.1 What U-Boot is</text><text x="85" y="64" text-anchor="middle" class="ts">the whole boot chain</text></a><a href="/understanding-uboot/intro/lab-setup/"><rect x="200" y="20" width="170" height="60" rx="4" class="ub"/><text x="285" y="48" text-anchor="middle" class="t">1.2 The lab</text><text x="285" y="64" text-anchor="middle" class="ts">U-Boot running in QEMU</text></a><a href="/understanding-uboot/intro/first-boot/"><rect x="400" y="20" width="170" height="60" rx="4" class="ub"/><text x="485" y="48" text-anchor="middle" class="t">1.3 First boot</text><text x="485" y="64" text-anchor="middle" class="ts">read the log, use the prompt</text></a><a href="/understanding-uboot/intro/reading-the-source/"><rect x="600" y="20" width="170" height="60" rx="4" class="ub"/><text x="685" y="48" text-anchor="middle" class="t">1.4 The source</text><text x="685" y="64" text-anchor="middle" class="ts">find code behind the log</text></a><a href="/understanding-uboot/intro/armv8-primer/"><rect x="0" y="150" width="170" height="60" rx="4" class="ub"/><text x="85" y="178" text-anchor="middle" class="t">1.5 ARMv8</text><text x="85" y="194" text-anchor="middle" class="ts">read start-up assembly</text></a><a href="/understanding-uboot/intro/debug-toolkit/"><rect x="200" y="150" width="170" height="60" rx="4" class="ub"/><text x="285" y="178" text-anchor="middle" class="t">1.6 Debugging</text><text x="285" y="194" text-anchor="middle" class="ts">find why it crashed</text></a><a href="/understanding-uboot/intro/exercises/"><rect x="400" y="150" width="170" height="60" rx="4" class="note"/><text x="485" y="178" text-anchor="middle" class="t">1.7 Exercises</text><text x="485" y="194" text-anchor="middle" class="ts">try it on the lab</text></a><path d="M170,50.0 L198,50.0" class="ln" marker-end="url(#ah-part1)"/><path d="M370,50.0 L398,50.0" class="ln" marker-end="url(#ah-part1)"/><path d="M570,50.0 L598,50.0" class="ln" marker-end="url(#ah-part1)"/><path d="M170,180.0 L198,180.0" class="ln" marker-end="url(#ah-part1)"/><path d="M370,180.0 L398,180.0" class="ln" marker-end="url(#ah-part1)"/><path d="M685.0,80 L685.0,105 L85.0,105 L85.0,148" class="ln" marker-end="url(#ah-part1)"/><text x="0" y="228" class="ts">skim if you know ARM assembly</text><rect x="0" y="254" width="14" height="14" rx="3" class="mem"/><text x="20" y="265" class="ts">reading only</text><rect x="125.2" y="254" width="14" height="14" rx="3" class="ub"/><text x="145.2" y="265" class="ts">uses the lab</text><rect x="250.4" y="254" width="14" height="14" rx="3" class="note"/><text x="270.4" y="265" class="ts">exercises</text></svg><figcaption><span class="fig-num">Figure 1-1.</span> The path through Part 1. Each post uses the ones before it. Click a box to open the post.</figcaption></figure>

Read the posts in order, since each one builds on the ones before it. If you already read ARM assembly,
you can skim post 1.5. The exercises in post 1.7 tie the part together. Do them after 1.6.

## What you can do after this part

- Build U-Boot for three targets, run it on your computer, and stop it in a debugger.
- Read U-Boot's boot log, and find the code that printed any line of it.
- Tell which source files a given build uses.
- Read the first assembly code U-Boot runs.
- When U-Boot crashes, find the line of code that caused it.
