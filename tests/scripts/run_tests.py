import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "third_party/riscv-tests/isa/rv64ui"
MACROS = ROOT / "third_party/riscv-tests/isa/macros/scalar"
ENV = ROOT / "tests/env"
BUILD = ROOT / "tests/build"
SCRIPTS = ROOT / "tests/scripts"
LOGS = BUILD / "logs"

SKIP = {
    "fence_i": "Zifencei not implemented",
    "ma_data": "Misaligned access not implemented",
}

def run(args):
    return subprocess.run(
        args,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=120,
    )

def run_test(source):
    name = source.stem
    elf = BUILD / f"{name}.elf"
    binary = BUILD / f"{name}.bin"
    log = []

    commands = [
        [
            "riscv64-unknown-elf-gcc",
            "-march=rv64i",
            "-mabi=lp64",
            "-mno-relax",
            "-nostdlib",
            "-nostartfiles",
            "-static",
            f"-I{ENV}",
            f"-I{MACROS}",
            f"-T{ENV / 'link.ld'}",
            str(source),
            "-o", str(elf),
        ],
        [
            "riscv64-unknown-elf-objcopy",
            "-O", "binary",
            str(elf), str(binary),
        ],
        [
            sys.executable,
            str(SCRIPTS / "bin2hex.py"),
            str(binary),
        ],
    ]

    try:
        for command in commands:
            result = run(command)
            log.append(result.stdout)

            if result.returncode != 0:
                return "BUILD_ERROR"

        if binary.stat().st_size > 65536:
            log.append("Memory image exceeds 64 KiB")
            return "BUILD_ERROR"

        for suffix in ["imem", "dmem"]:
            shutil.copyfile(
                BUILD / f"{name}.{suffix}.hex",
                BUILD / f"current.{suffix}.hex",
            )

        # Keep the RV64UI regression isolated from other project testbenches.
        result = run(["veryl", "test", "-t", "tb_riscv_tests"])
        log.append(result.stdout)

        if (
            result.returncode == 0
            and "Succeeded test (tb_riscv_tests)" in result.stdout
            and "PASS" in result.stdout.splitlines()
        ):
            return "PASS"

        return "FAIL"

    except subprocess.TimeoutExpired:
        log.append("Execution timed out")
        return "TIMEOUT"

    finally:
        (LOGS / f"{name}.log").write_text(
            "\n".join(log)
        )

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("tests", nargs="*")
    args = parser.parse_args()

    BUILD.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)

    sources = sorted(SOURCE.glob("*.S"))

    if args.tests:
        sources = [
            s for s in sources
            if s.stem in args.tests
        ]

    if not sources:
        print("No tests found")
        return 1

    results = {}

    for source in sources:
        name = source.stem

        if name in SKIP:
            status = "SKIP"
            print(f"{name:20} {status:12} {SKIP[name]}")
        else:
            status = run_test(source)
            print(f"{name:20} {status}", flush=True)

        results[name] = status

    print("\n========== SUMMARY ==========")

    for status in [
        "PASS", "FAIL", "SKIP", "BUILD_ERROR", "TIMEOUT"
    ]:
        count = sum(v == status for v in results.values())
        print(f"{status:12}: {count}")

    print(f"{'TOTAL':12}: {len(results)}")

    failed = [
        name for name, status in results.items()
        if status not in ("PASS", "SKIP")
    ]

    if failed:
        print("\nFailed tests:")
        for name in failed:
            print(f"  {name}: {results[name]}")

    return int(bool(failed))

if __name__ == "__main__":
    sys.exit(main())
