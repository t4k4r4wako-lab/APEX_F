.section .text.init,"ax"
.globl _start
.option norvc
.option norelax

_start:
    li t0, 0x60000000
    ld t1, 0(t0)
    j pass

pass:
    li t0, 0x00100000
    li t1, 0x5555
    sh t1, 0(t0)
1:
    j 1b
