#!/usr/bin/env python3

import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "tests/build"
CORE = ROOT / "third_party/coremark"
PORT = ROOT / "tests/coremark"

PREFIX = "riscv64-unknown-elf-"
FREQ = 50_000_000

FLAGS = """
-O2 -march=rv64i -mabi=lp64 -mcmodel=medany -mno-relax
-msmall-data-limit=0 -ffreestanding -fno-builtin
-fno-pic -fno-pie -fno-stack-protector -fno-common
-fno-unwind-tables -fno-asynchronous-unwind-tables
-ffunction-sections -fdata-sections
""".split()

ALLOWED = set("""
add addi addiw addw and andi auipc
beq bge bgeu blt bltu bne ebreak ecall fence
jal jalr lb lbu ld lh lhu lui lw lwu
or ori sb sd sh sw sll slli slliw sllw
slt slti sltiu sltu sra srai sraiw sraw
srl srli srliw srlw sub subw xor xori
""".split())


def run(*args):
    result = subprocess.run(
        list(map(str, args)),
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=1800,
    )

    if result.returncode:
        raise RuntimeError(result.stdout)

    return result.stdout


def verify_isa(elf):
    output = run(
        PREFIX + "objdump",
        "-d", "-M", "no-aliases",
        "-j", ".text", elf,
    )

    for code, op in re.findall(
        r"^\s*[0-9a-f]+:\s+([0-9a-f]+)\s+(\S+)",
        output, re.M,
    ):
        # GNU objdump prints the RV64 cycle CSR read as .insn when -M
        # no-aliases is selected, so allow only its exact CSRRS encoding.
        if op in (".insn", "csrrs") and int(code, 16) & 0xfffff07f == 0xc0002073:
            continue
        if len(code) != 8 or op not in ALLOWED:
            raise RuntimeError(f"Unsupported instruction: {op}")

    print("RV64I: PASS")


def main():
    iterations = int(sys.argv[1]) if len(sys.argv) > 1 else 1

    if iterations <= 0:
        raise ValueError("ITERATIONS must be positive")

    BUILD.mkdir(parents=True, exist_ok=True)

    elf = BUILD / "coremark.elf"
    binary = BUILD / "coremark.bin"

    sources = [
        CORE / name for name in (
            "core_main.c",
            "core_list_join.c",
            "core_matrix.c",
            "core_state.c",
            "core_util.c",
        )
    ] + [
        PORT / "core_portme.c",
        PORT / "start.S",
    ]

    run(
        PREFIX + "gcc",
        *FLAGS,
        f"-DITERATIONS={iterations}",
        "-DTOTAL_DATA_SIZE=2000",
        "-DCORE_DEBUG=0",
        f"-I{PORT}",
        f"-I{CORE}",
        "-nostdlib", "-nostartfiles", "-static",
        f"-Wl,-T,{PORT / 'link.ld'}",
        "-Wl,--gc-sections",
        "-Wl,--build-id=none",
        f"-Wl,-Map,{BUILD / 'coremark.map'}",
        *sources,
        "-lgcc", "-o", elf,
    )

    verify_isa(elf)

    run(PREFIX + "objcopy", "-O", "binary", elf, binary)

    if binary.stat().st_size > 65536:
        raise RuntimeError("RAM capacity exceeded")

    run(
        sys.executable,
        ROOT / "tests/scripts/bin2hex.py",
        binary,
    )

    start = time.perf_counter()
    output = run("veryl", "test", "-t", "tb_coremark")
    elapsed = time.perf_counter() - start

    (BUILD / "coremark.log").write_text(output)
    print(output)

    def read(pattern, base=10):
        match = re.search(pattern, output, re.I)
        if not match:
            raise RuntimeError(f"Missing result: {pattern}")
        return int(match.group(1), base)

    cycles = read(r"Total ticks\s*:\s*(\d+)")
    total = read(r"COREMARK_TOTAL_CYCLES:\s*(\d+)")
    final = read(r"\[0\]crcfinal\s*:\s*0x([0-9a-f]+)", 16)

    expected = {
        "seedcrc": 0xe9f5,
        "[0]crclist": 0xe714,
        "[0]crcmatrix": 0x1fd7,
        "[0]crcstate": 0x8e3a,
    }

    for name, value in expected.items():
        actual = read(
            rf"{re.escape(name)}\s*:\s*0x([0-9a-f]+)", 16
        )
        if actual != value:
            raise RuntimeError(f"CRC mismatch: {name}")

    if "Succeeded test (tb_coremark)" not in output:
        raise RuntimeError("CoreMark test failed")

    if re.search(r"\bERROR!.*crc", output, re.I):
        raise RuntimeError("CoreMark CRC error")

    if iterations == 1 and final != 0xe714:
        raise RuntimeError("Unexpected one-iteration crcfinal")
    if read(r"Iterations\s*:\s*(\d+)") != iterations:
        raise RuntimeError("Iteration count mismatch")
    if cycles >= 10 * FREQ and "Correct operation validated" not in output:
        raise RuntimeError("CoreMark validation missing")
    retired = read(r"RETIRED:\s*(\d+)")
    score = iterations * 1_000_000 / cycles
    duration = cycles / FREQ

    print("\n========== COREMARK ==========")
    print(f"Iterations      : {iterations}")
    print(f"CRC             : PASS (0x{final:04x})")
    print(f"Benchmark cycles: {cycles:,}")
    print(f"Total cycles    : {total:,}")
    print(f"Whole-run IPC   : {retired / total:.6f}")
    print(f"CoreMark/MHz    : {score:.6f}")
    print(f"Virtual duration: {duration:.6f} s")
    print(f"Wall time       : {elapsed:.3f} s")
    print("Development reference score")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, ValueError, OSError,
            subprocess.TimeoutExpired) as error:
        sys.exit(f"ERROR: {error}")
