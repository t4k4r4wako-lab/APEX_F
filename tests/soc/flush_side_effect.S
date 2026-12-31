.section .text.init,"ax"
.globl _start
.option norvc
.option norelax

_start:
    la a0, scratch
    li a1, 40
    addi a1, a1, 1
    addi a1, a1, 1
    sd a1, 0(a0)
    ld a2, 0(a0)
    addi a3, a2, 1
    li a4, 43
    bne a3, a4, fail
    la a5, resume
    sd a5, 0(a0)
    ld a6, 0(a0)
    jalr zero, 0(a6)
    .word 0
resume:
    li t0, 1
    li t1, 0x00100000
    li t2, 0x00003333
    beq t0, t0, pass
    sw t2, 0(t1)
fail:
    .word 0

pass:
    li t2, 0x5555
    sh t2, 0(t1)
1:
    j 1b

.section .data
.balign 8
scratch:
    .dword 0
