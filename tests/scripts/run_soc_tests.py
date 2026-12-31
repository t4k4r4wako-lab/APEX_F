#!/usr/bin/env python3

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "tests/build"
LOGS = BUILD / "logs"
SOURCE = ROOT / "tests/soc"
PREFIX = "riscv64-unknown-elf-"

CASES = {
    "mmio_failure": "tb_soc_mmio",
    "flush_side_effect": "tb_soc_flush",
    "fault_priority": "tb_soc_fault",
}


def run(*args):
    return subprocess.run(
        list(map(str, args)),
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=180,
    )


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)

    failed = []
    for name, testbench in CASES.items():
        assembly = SOURCE / f"{name}.S"
        elf = BUILD / f"{name}.elf"
        binary = BUILD / f"{name}.bin"
        log = []
        commands = [
            [
                PREFIX + "gcc",
                "-march=rv64i", "-mabi=lp64", "-mcmodel=medany", "-mno-relax",
                "-nostdlib", "-nostartfiles", "-static",
                f"-Wl,-T,{SOURCE / 'link.ld'}",
                assembly, "-o", elf,
            ],
            [PREFIX + "objcopy", "-O", "binary", elf, binary],
            [sys.executable, ROOT / "tests/scripts/bin2hex.py", binary],
            ["veryl", "test", "-t", testbench],
        ]

        status = "PASS"
        for command in commands:
            result = run(*command)
            log.append(result.stdout)
            if result.returncode:
                status = "FAIL"
                break
            if command[-1] == testbench and f"Succeeded test ({testbench})" not in result.stdout:
                status = "FAIL"
                break

        (LOGS / f"soc_{name}.log").write_text("\n".join(log))
        print(f"{name:20} {status}", flush=True)
        if status != "PASS":
            failed.append(name)
            print(log[-1], end="")

    print(f"\nSOC tests: {len(CASES) - len(failed)} passed, {len(failed)} failed")
    return int(bool(failed))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, subprocess.TimeoutExpired) as error:
        sys.exit(f"ERROR: {error}")
