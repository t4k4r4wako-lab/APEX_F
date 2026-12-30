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
    li x29, 1;          \
    li x30, 0x10000000; \
    sd x29, 0(x30);     \
    ebreak;

#define RVTEST_FAIL       \
    slli x29, TESTNUM, 1; \
    ori x29, x29, 1;      \
    li x30, 0x10000000;   \
    sd x29, 0(x30);       \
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