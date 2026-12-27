"""Confirm that experiment codecs are lossless, and compare sizes with gzip and xz.

python tools/check.py [EXPERIMENT_DIR ...] [--input FILE]
"""
import argparse
import gzip
import lzma
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def builtin_inputs():
    return {
        "empty": b"",
        "one byte": b"a",
        "all byte values": bytes(range(256)),
        "repeated": b"ab" * 5000,
        "random": random.Random(0).randbytes(5000),
        "text": (ROOT / "README.md").read_bytes(),
    }


def run(codec, mode, source, target):
    start = time.perf_counter()
    subprocess.run(
        [sys.executable, str(codec), mode, str(source), str(target)], check=True
    )
    return time.perf_counter() - start


def check(codec, name, data):
    # Separate folders, so the decoder is not handed the original's location.
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        original, packed, restored = Path(a, "in"), Path(b, "packed"), Path(b, "out")
        original.write_bytes(data)
        try:
            c_time = run(codec, "c", original, packed)
            original.unlink()
            d_time = run(codec, "d", packed, restored)
            size, ok = packed.stat().st_size, restored.read_bytes() == data
        except (subprocess.CalledProcessError, OSError) as error:
            print(f"  FAIL  {name}: {error}")
            return False
    print(
        f"  {'ok  ' if ok else 'FAIL'}  {name}: {len(data):,} -> {size:,} bytes"
        f" (gzip {len(gzip.compress(data, 9)):,},"
        f" xz {len(lzma.compress(data, preset=9 | lzma.PRESET_EXTREME)):,})"
        f"  c {c_time:.1f}s  d {d_time:.1f}s"
    )
    return ok


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("experiments", nargs="*", type=Path)
    parser.add_argument("--input", type=Path, help="use this file, not the built-in inputs")
    args = parser.parse_args()

    if args.experiments:
        codecs = [path.resolve() / "codec.py" for path in args.experiments]
        for codec in codecs:
            if not codec.is_file():
                parser.error(f"not found: {codec}")
    else:
        codecs = sorted((ROOT / "experiments").glob("[0-9]*/codec.py"))
    if not codecs:
        print("No experiments with a codec.py yet, nothing to check.")
        return 0

    inputs = {args.input.name: args.input.read_bytes()} if args.input else builtin_inputs()
    passed = True
    for codec in codecs:
        print(codec.parent.name)
        for name, data in inputs.items():
            passed &= check(codec, name, data)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
