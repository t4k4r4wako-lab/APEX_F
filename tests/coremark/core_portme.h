/* APEX_F bare-metal port for the unmodified EEMBC CoreMark sources. */
#ifndef CORE_PORTME_H
#define CORE_PORTME_H

#include <stddef.h>
#include <stdint.h>

#define HAS_FLOAT 0
#define HAS_TIME_H 0
#define USE_CLOCK 0
#define HAS_STDIO 0
#define HAS_PRINTF 0
#define HAS_C99 0

#ifndef ITERATIONS
#define ITERATIONS 1
#endif

#ifndef COMPILER_VERSION
#define COMPILER_VERSION "GCC " __VERSION__
#endif
#define COMPILER_FLAGS "-O2 -march=rv64i -mabi=lp64 -mno-relax -ffreestanding"
#define MEM_LOCATION "64 KiB test RAM address space"

typedef int16_t ee_s16;
typedef uint16_t ee_u16;
typedef int32_t ee_s32;
typedef uint32_t ee_u32;
typedef uint64_t ee_ptr_int;
typedef uint8_t ee_u8;
typedef float ee_f32;
typedef size_t ee_size_t;

#define NULL ((void *)0)
#define align_mem(x) ((void *)(((ee_ptr_int)(x) + 3u) & ~(ee_ptr_int)3u))

typedef uint64_t CORETIMETYPE;
typedef uint64_t CORE_TICKS;

#ifndef SEED_METHOD
#define SEED_METHOD SEED_VOLATILE
#endif
#define MEM_METHOD MEM_STATIC
#define MULTITHREAD 1
#define MAIN_HAS_NOARGC 0
#define MAIN_HAS_NORETURN 0

extern ee_u32 default_num_contexts;

typedef struct CORE_PORTABLE_S {
    ee_u8 portable_id;
} core_portable;

void portable_init(core_portable *p, int *argc, char *argv[]);
void portable_fini(core_portable *p);
int ee_printf(const char *fmt, ...);

#endif
