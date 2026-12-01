#!/usr/bin/env python3
"""stamp_bom.py - guarantee a file has EXACTLY ONE UTF-8 BOM.

PictureDesigner files are UTF-8 with a BOM. The naive re-stamp
(`open(p, encoding="utf-8").read()` then `open(p, "w", encoding="utf-8-sig").write(...)`)
is a trap: the plain utf-8 codec does NOT strip an existing BOM, so it survives as a
U+FEFF character and utf-8-sig then prepends a SECOND BOM. The result
(`ef bb bf ef bb bf <?xml`) makes PicD's import throw
"Ungueltige Daten auf Stammebene. Zeile 1, Position 1."

This script strips every leading BOM (bytes and stray U+FEFF chars) and writes one.
Idempotent: safe to run repeatedly. Checking only the first 3 bytes is NOT enough -
a double BOM also starts with the BOM bytes - so verify bytes [3:6] too.

Usage:
    python stamp_bom.py file.xaml [more ...]
"""
import sys

BOM = b"\xef\xbb\xbf"


def stamp(path):
    raw = open(path, "rb").read()
    had = 0
    while raw.startswith(BOM):
        raw = raw[3:]
        had += 1
    text = raw.decode("utf-8").lstrip("﻿")
    with open(path, "w", encoding="utf-8-sig") as f:
        f.write(text)
    chk = open(path, "rb").read()
    ok = chk[:3] == BOM and chk[3:6] != BOM
    print(f"{path}: stripped {had} leading BOM(s) -> single BOM {'OK' if ok else 'FAILED'}")
    return ok


def main():
    if len(sys.argv) < 2:
        print("Usage: python stamp_bom.py <file> [...]")
        sys.exit(2)
    ok = all(stamp(p) for p in sys.argv[1:])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
