.section .text.init,"ax"
.globl _start
.option norvc
.option norelax
_start:
    li t0, 0x10000000
    li t1, 65
    li t2, 0x00100000
    li t3, 0x002a3333
    la a0, target
    sw zero, 4(a0)
    jal zero, target
    .word 0
.balign 8
target:
    j send
    .word 0
send:
    sb t1, 0(t0)
    lbu a1, 5(t0)
    andi a1, a1, 0x40
    bnez a1, bad
wait_tx:
    lbu a1, 5(t0)
    andi a1, a1, 0x40
    beqz a1, wait_tx
    sw t3, 0(t2)
bad:
    .word 0
