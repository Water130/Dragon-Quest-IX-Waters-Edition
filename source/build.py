"""Rebuild Water’s Edition (EU) from the public 126 base and a local clean dump.

Usage: python build.py clean.nds DQIX-Waters-Edition-v0.11.0.xdelta local.xdelta
"""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

if not __debug__:
    raise SystemExit("Run Python without -O. The source checks require assertions.")

import mod
import customize

CLEAN = "f305494b1059b2bea0b253777f660018b4cc5e74c43ac422732de6bbe7a63b1f"
PATCH = "6b6adb9f2b1914de9d6cec3cf65d5b624ac51c7351d9ce0bdec5292a21999419"
BUILD126 = "d7ccac857cbeb855d753bcc43b477be92171c04eed76af8616ee99952d674cee"
BUILD127 = "64ff362eb3e2f9b0430d0a72d7f083572e433203005850b5629ca66f7544ae29"
BUILD128 = "06b237e017dba47bbc1c891cf1a0df05cf8ebb19ce39f169c88b006386d8d731"
BUILD129 = "cb46efdd8df4cc66e914101937a70bed1a8068fec10de6bfd9642895b7d46d66"
BUILD130 = "53d0919dc049f104e8e01e7a0587dc93abbfeecce9885e41f3b6adb7b4c1a159"
BUILD131 = "aa7ee1cb2d1c32e3835b7b2384f9c490899451444b9ca1df1aaf3c752ec2f47b"
BUILD132 = "32c90e58647a636a63c94bbb877349196d7c85ffa1442291ad5d500f3eeb23b6"


def check(path, expected=None):
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if expected and digest != expected:
        raise ValueError(f"{path.name}: expected SHA-256 {expected}, got {digest}")
    return digest


def program(executable):
    location = shutil.which(executable)
    if not location:
        raise ValueError(f"Missing executable: {executable}")
    return str(Path(location).resolve())


def apply(path, changes):
    """Fixed-size, disjoint edits to the temporary copy only."""
    ordered = sorted(changes)
    size = path.stat().st_size
    end = 0
    for pos, length, value in ordered:
        if not (end <= pos < pos + length <= size and length == len(value)):
            raise ValueError(f"Overlap, resize or invalid range at {pos:#x}")
        end = pos + length
    with path.open("r+b") as f:
        for pos, _, value in ordered:
            f.seek(pos)
            f.write(value)
    return len(ordered)


def run(args):
    clean, patch = args.clean.resolve(), args.base.resolve()
    out = args.output.absolute()
    if out.suffix.lower() != ".xdelta" or out.exists() or out.is_symlink():
        raise ValueError("Choose a new .xdelta file. Existing files are never replaced.")
    check(clean, CLEAN)
    check(patch, PATCH)
    xd, zig = program(args.xdelta), program(args.zig)
    if subprocess.check_output([zig, "version"]).strip() != b"0.15.2":
        raise ValueError("Use Zig 0.15.2 for the pinned ARM build.")
    # Keep xdelta options independent of the calling shell's defaults.
    env = os.environ.copy()
    env.pop("XDELTA", None)
    root = args.work or out.parent
    with tempfile.TemporaryDirectory(prefix="dqix-", dir=root.resolve()) as folder:
        tmp = Path(folder)
        image, delta = tmp / "local.nds", tmp / "out.xdelta"

        def xdelta(*opts, stream=None):
            subprocess.run([xd, *opts], cwd=tmp, env=env, check=True, stdout=stream)

        xdelta("-d", "-D", "-R", "-s", clean, patch, image)
        print("126", check(image, BUILD126))
        apply(image, mod.edits127(image, zig, tmp))
        print("127", check(image, None if args.custom else BUILD127))
        apply(image, mod.edits128(image, clean))
        print("128", check(image, None if args.custom else BUILD128))
        apply(image, mod.edits129(image))
        print("129", check(image, None if args.custom else BUILD129))
        apply(image, mod.edits130(image))
        print("130", check(image, None if args.custom else BUILD130))
        apply(image, mod.edits131(image))
        print("131", check(image, None if args.custom else BUILD131))
        apply(image, mod.edits132(image))
        print("132", check(image, None if args.custom else BUILD132))
        if args.custom:
            count = apply(image, customize.edits(image))
            print(f"Custom table edits: {count}")
        digest = check(image)
        # Omit application headers, paths and secondary compression.
        xdelta("-e", "-9", "-D", "-S", "none", "-A", "-s", clean, image, delta)
        with delta.open("rb") as f:
            if f.read(5) != bytes.fromhex("d6 c3 c4 00 00"):
                raise ValueError("Unexpected VCDIFF header")
        # Round-trip the patch against the clean dump before publishing any output.
        image.unlink()
        xdelta("-d", "-D", "-R", "-s", clean, delta, image)
        check(image, digest)
        check(clean, CLEAN)
        with delta.open("rb") as src, out.open("xb") as dst:
            shutil.copyfileobj(src, dst, 1 << 20)
        check(out, check(delta))
        print("Patched ROM SHA-256", digest)
        print("Patch SHA-256", check(out))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clean", type=Path, help="Local clean EU .nds file")
    parser.add_argument("base", type=Path, help="Public v0.11.0 (build 126) xdelta")
    parser.add_argument("output", type=Path, help="New .xdelta against the clean game")
    parser.add_argument("--zig", default="zig")
    parser.add_argument("--xdelta", default="xdelta3")
    parser.add_argument("--work", type=Path, help="Existing folder for temporary files")
    parser.add_argument("--custom", action="store_true",
                        help="Use customize.py and allow changed 127/128/129/130/131/132 output hashes")
    try:
        run(parser.parse_args())
    except (OSError, ValueError, subprocess.CalledProcessError) as err:
        sys.exit(str(err))
