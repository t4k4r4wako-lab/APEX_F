/* UART output and the read-only cycle counter used by CoreMark. */
#include <stdarg.h>
#include "coremark.h"
#include "core_portme.h"

#define UART_THR ((volatile uint8_t *)0x10000000u)
#define UART_LSR ((volatile uint8_t *)0x10000005u)
#define CPU_HZ 50000000u

#if VALIDATION_RUN
volatile ee_s32 seed1_volatile = 0x3415;
volatile ee_s32 seed2_volatile = 0x3415;
volatile ee_s32 seed3_volatile = 0x66;
#elif PROFILE_RUN
volatile ee_s32 seed1_volatile = 0x8;
volatile ee_s32 seed2_volatile = 0x8;
volatile ee_s32 seed3_volatile = 0x8;
#else
/* CoreMark 2K performance parameters (seed CRC 0xe9f5). */
volatile ee_s32 seed1_volatile = 0;
volatile ee_s32 seed2_volatile = 0;
volatile ee_s32 seed3_volatile = 0x66;
#endif

volatile ee_s32 seed4_volatile = ITERATIONS;
volatile ee_s32 seed5_volatile = 0;
ee_u32 default_num_contexts = 1;

static CORETIMETYPE start_cycles;
static CORETIMETYPE stop_cycles;

static void putchar_mmio(char c)
{
    while ((*UART_LSR & 0x20u) == 0) {
    }
    *UART_THR = (uint8_t)c;
}

static CORETIMETYPE read_cycle_counter(void)
{
    CORETIMETYPE value;
    __asm__ volatile ("rdcycle %0" : "=r" (value));
    return value;
}

static void print_unsigned(uint64_t value, unsigned base, unsigned width,
                           char pad)
{
    char digits[24];
    unsigned used = 0;

    do {
        unsigned digit = (unsigned)(value % base);
        digits[used++] = (char)(digit < 10 ? '0' + digit : 'a' + digit - 10);
        value /= base;
    } while (value != 0);

    while (used < width) {
        putchar_mmio(pad);
        width--;
    }
    while (used != 0)
        putchar_mmio(digits[--used]);
}

int ee_printf(const char *fmt, ...)
{
    va_list args;
    int count = 0;
    va_start(args, fmt);

    while (*fmt != '\0') {
        if (*fmt != '%') {
            putchar_mmio(*fmt++);
            count++;
            continue;
        }
        fmt++;
        if (*fmt == '%') {
            putchar_mmio(*fmt++);
            count++;
            continue;
        }

        char pad = ' ';
        unsigned width = 0;
        if (*fmt == '0') {
            pad = '0';
            fmt++;
        }
        while (*fmt >= '0' && *fmt <= '9') {
            width = width * 10u + (unsigned)(*fmt++ - '0');
        }

        unsigned long_count = 0;
        while (*fmt == 'l') {
            long_count++;
            fmt++;
        }

        switch (*fmt++) {
        case 's': {
            const char *s = va_arg(args, const char *);
            while (*s != '\0') {
                putchar_mmio(*s++);
                count++;
            }
            break;
        }
        case 'c':
            putchar_mmio((char)va_arg(args, int));
            count++;
            break;
        case 'd': {
            int64_t value = long_count ? va_arg(args, long) : va_arg(args, int);
            if (value < 0) {
                putchar_mmio('-');
                count++;
                value = -value;
            }
            print_unsigned((uint64_t)value, 10, width, pad);
            break;
        }
        case 'u':
        case 'x': {
            uint64_t value = long_count ? va_arg(args, unsigned long)
                                        : va_arg(args, unsigned int);
            print_unsigned(value, fmt[-1] == 'x' ? 16 : 10, width, pad);
            break;
        }
        default:
            putchar_mmio('?');
            count++;
            break;
        }
    }

    va_end(args);
    return count;
}

void start_time(void)
{
    start_cycles = read_cycle_counter();
}

void stop_time(void)
{
    stop_cycles = read_cycle_counter();
}

CORE_TICKS get_time(void)
{
    return stop_cycles - start_cycles;
}

secs_ret time_in_secs(CORE_TICKS ticks)
{
    return (secs_ret)(ticks / CPU_HZ);
}

void portable_init(core_portable *p, int *argc, char *argv[])
{
    (void)argc;
    (void)argv;
    p->portable_id = 1;
    if (sizeof(ee_ptr_int) < sizeof(ee_u8 *))
        ee_printf("ERROR! ee_ptr_int cannot hold a pointer.\n");
    if (sizeof(ee_u32) != 4)
        ee_printf("ERROR! ee_u32 is not 32 bits.\n");
}

void portable_fini(core_portable *p)
{
    p->portable_id = 0;
}
