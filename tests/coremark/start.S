.section .text.init
.globl _start

.option norvc
.option norelax

_start:
    la sp, __stack_top
    andi sp, sp, -16

    la t0, __bss_start
    la t1, __bss_end

clear_bss:
    bgeu t0, t1, boot
    sd zero, 0(t0)
    addi t0, t0, 8
    j clear_bss

boot:
    call main

    li t0, 0x10000000
    addi a0, a0, 1
    sd a0, 0(t0)

    ebreak

halt:
    j halt
