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
drain:
    lbu t1, 5(t0)
    andi t1, t1, 0x40
    beqz t1, drain

    li t0, 0x100000
    beqz a0, pass
    slli t1, a0, 16
    li t2, 0x3333
    or t1, t1, t2
    sw t1, 0(t0)
    j halt

pass:
    li t1, 0x5555
    sh t1, 0(t0)

halt:
    j halt
