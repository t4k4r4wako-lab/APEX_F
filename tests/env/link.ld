OUTPUT_ARCH(riscv)
ENTRY(_start)

SECTIONS
{
    . = 0x0000000080000000;

    .text : {
        *(.text.init)
        *(.text*)
    }

    . = ALIGN(8);

    .rodata : {
        *(.rodata*)
    }

    .data : {
        *(.data*)
        *(.sdata*)
    }

    .bss : {
        *(.bss*)
        *(.sbss*)
        *(COMMON)
    }
}
