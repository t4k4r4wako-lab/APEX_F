#ifndef APEX_F_RISCV_TEST_H
#define APEX_F_RISCV_TEST_H

#define TESTNUM x28

#define RVTEST_RV64U
#define RVTEST_RV32U

#define RVTEST_CODE_BEGIN \
    .text;   \
    .option norvc;        \
    .option norelax;      \
    .balign 4;            \
    .globl _start;        \
    _start:               \
    li TESTNUM, 0;

#define RVTEST_CODE_END

#define RVTEST_PASS     \
    li x29, 0x5555;       \
    li x30, 0x100000;     \
    sh x29, 0(x30);       \
    ebreak;

#define RVTEST_FAIL       \
    li x29, 0x3333;        \
    slli x30, TESTNUM, 16; \
    or x29, x29, x30;      \
    li x30, 0x100000;      \
    sw x29, 0(x30);        \
    ebreak;

#define RVTEST_DATA_BEGIN   \
    .balign 8;              \
    .globl begin_signature; \
    begin_signature:

#define RVTEST_DATA_END   \
    .balign 8;            \
    .globl end_signature; \
    end_signature:

#endif
