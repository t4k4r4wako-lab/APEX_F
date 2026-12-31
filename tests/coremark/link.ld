OUTPUT_ARCH(riscv)
ENTRY(_start)

MEMORY
{
    RAM (rwx) : ORIGIN = 0x0000000080000000, LENGTH = 64K
}

SECTIONS
{
    .text :
    {
        KEEP(*(.text.init))
        *(.text*)
    } > RAM

    .rodata :
    {
        *(.rodata*)
        *(.srodata*)
    } > RAM

    .data :
    {
        *(.data.rel.ro*)
        *(.data*)
        *(.sdata*)
        *(.got*)
    } > RAM

    .bss (NOLOAD) :
    {
        . = ALIGN(8);
        __bss_start = .;
        *(.bss*)
        *(.sbss*)
        *(COMMON)
        . = ALIGN(8);
        __bss_end = .;
    } > RAM

    __image_end = .;
    __stack_bottom = ORIGIN(RAM) + LENGTH(RAM) - 8192;
    __stack_top = ORIGIN(RAM) + LENGTH(RAM);

    ASSERT(__image_end <= __stack_bottom,
           "CoreMark image and BSS overlap reserved 8 KiB stack")
}
