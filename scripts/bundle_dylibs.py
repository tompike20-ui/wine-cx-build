#!/usr/bin/env python3
"""Copy the Homebrew dylibs a Wine install needs into <prefix>/lib.

Wine links some Homebrew libraries and dlopen()s others (freetype, gnutls) by
their Homebrew install name. On a Mac without these paths, dyld falls back to
DYLD_FALLBACK_LIBRARY_PATH by leaf name, so the launcher points that at
<prefix>/lib. Install names are left untouched.

Usage: bundle_dylibs.py <prefix> <brew_prefix>
Exits 1 if any Mach-O in <prefix> still needs a Homebrew library that is not
in <prefix>/lib.
"""
import os
import shutil
import subprocess
import sys

DLOPENED = ("libfreetype.6.dylib", "libgnutls.30.dylib")


def macho_files(root):
    for d, _, names in os.walk(root):
        for n in names:
            p = os.path.join(d, n)
            if os.path.islink(p) or not os.path.isfile(p):
                continue
            with open(p, "rb") as f:
                magic = f.read(4)
            if magic in (b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe"):
                yield p


def deps(path, brew):
    out = subprocess.run(["otool", "-L", path], capture_output=True, text=True).stdout
    lines = out.splitlines()[1:]
    return [l.split()[0] for l in lines if l.split() and l.split()[0].startswith(brew)]


def bundle(prefix, brew):
    lib = os.path.join(prefix, "lib")
    os.makedirs(lib, exist_ok=True)
    todo = [os.path.join(brew, "lib", n) for n in DLOPENED]
    todo += [d for f in macho_files(prefix) for d in deps(f, brew)]
    seen = set()
    while todo:
        src = todo.pop()
        leaf = os.path.basename(src)
        if leaf in seen:
            continue
        seen.add(leaf)
        dst = os.path.join(lib, leaf)
        shutil.copy2(os.path.realpath(src), dst)
        os.chmod(dst, 0o755)
        todo += deps(dst, brew)
        print("bundled", leaf)


def missing(prefix, brew):
    lib = os.path.join(prefix, "lib")
    return sorted({(f, d) for f in macho_files(prefix) for d in deps(f, brew)
                   if not os.path.exists(os.path.join(lib, os.path.basename(d)))})


if __name__ == "__main__":
    prefix, brew = sys.argv[1], sys.argv[2].rstrip("/") + "/"
    bundle(prefix, brew)
    gaps = missing(prefix, brew)
    for f, d in gaps:
        print(f"MISSING {d} (needed by {f})")
    sys.exit(1 if gaps else 0)
