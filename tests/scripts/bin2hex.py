import sys
from pathlib import Path

src = Path(sys.argv[1])
data = src.read_bytes()

for width, suffix in [(4, "imem"), (8, "dmem")]:
    padded = data + bytes((-len(data)) % width)

    words = [
        f"{int.from_bytes(padded[i:i + width], 'little'):0{width * 2}x}"
        for i in range(0, len(padded), width)
    ]

    src.with_suffix(f".{suffix}.hex").write_text(
        "\n".join(words) + "\n"
    )