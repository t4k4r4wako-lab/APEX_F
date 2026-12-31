import sys
from pathlib import Path


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: bin2hex.py <binary>")

    source = Path(sys.argv[1])
    data = source.read_bytes()
    data += bytes((-len(data)) % 8)

    words = [
        f"{int.from_bytes(data[offset:offset + 8], 'little'):016x}"
        for offset in range(0, len(data), 8)
    ]

    source.with_suffix(".ram.hex").write_text("\n".join(words) + "\n")


if __name__ == "__main__":
    main()
