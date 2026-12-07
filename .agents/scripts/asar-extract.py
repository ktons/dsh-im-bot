#!/usr/bin/env python3
"""Read-only reader for an Electron asar archive (the desktop app's app.asar).

The desktop app ships dsh and every @deepseek-ai package inside
`DeepSeek Harness.app/Contents/Resources/app.asar`; this lists and extracts
them without touching the app bundle.

usage: asar-extract.py <archive> list [prefix]
       asar-extract.py <archive> cat <path>
       asar-extract.py <archive> extract <path-prefix> <out-dir>

  list     print `size flag path` for every stored file under prefix
  cat      print one stored file to stdout
  extract  write every stored file under prefix into out-dir (keeping paths)

Files marked `unpacked` live beside the archive in `<archive>.unpacked/` and
are reported, not extracted.
"""
import json
import os
import struct
import sys


def read_header(path):
    """Return (header tree, byte offset where file data starts)."""
    with open(path, "rb") as f:
        # Pickle framing: [u32 size-of-next][u32 header pickle size], then the
        # header pickle: [u32 payload size][u32 json length][json].
        _, header_size = struct.unpack("<II", f.read(8))
        _, json_len = struct.unpack("<II", f.read(8))
        header = json.loads(f.read(json_len).decode("utf-8"))
    return header, 8 + header_size


def walk(node, prefix, out):
    """Flatten the header tree into (path, metadata) pairs."""
    for name, child in node.get("files", {}).items():
        full = f"{prefix}/{name}" if prefix else name
        if "files" in child:
            walk(child, full, out)
        else:
            out.append((full, child))


def safe(path):
    """Reject archive entry names that would escape the output directory."""
    return not path.startswith("/") and all(part not in ("..", "") for part in path.split("/"))


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    archive, cmd = sys.argv[1], sys.argv[2]
    header, data_offset = read_header(archive)
    files = []
    walk(header, "", files)

    if cmd == "list":
        prefix = sys.argv[3] if len(sys.argv) > 3 else ""
        for full, meta in files:
            if full.startswith(prefix):
                flag = "U" if meta.get("unpacked") else " "
                print(f"{meta.get('size', 0):>10} {flag} {full}")
    elif cmd == "cat":
        target = sys.argv[3]
        for full, meta in files:
            if full == target:
                if meta.get("unpacked"):
                    sys.exit(f"unpacked file; read it from {archive}.unpacked/{full}")
                with open(archive, "rb") as f:
                    f.seek(data_offset + int(meta["offset"]))
                    sys.stdout.buffer.write(f.read(int(meta["size"])))
                return
        sys.exit(f"not found: {target}")
    elif cmd == "extract":
        if len(sys.argv) < 5:
            sys.exit(__doc__)
        prefix, out_dir = sys.argv[3], sys.argv[4]
        count = 0
        with open(archive, "rb") as f:
            for full, meta in files:
                if not full.startswith(prefix) or meta.get("unpacked"):
                    continue
                if not safe(full):
                    print(f"skipped unsafe entry name: {full}", file=sys.stderr)
                    continue
                dest = os.path.join(out_dir, full)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                f.seek(data_offset + int(meta["offset"]))
                with open(dest, "wb") as o:
                    o.write(f.read(int(meta["size"])))
                count += 1
        print(f"extracted {count} files under {out_dir}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        # `... | head` closed the pipe early; nothing to report.
        os._exit(0)
