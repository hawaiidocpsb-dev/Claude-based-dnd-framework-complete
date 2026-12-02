#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""
manifest_check.py - mid-body corruption tripwire.

The FILE-START/END markers catch TAIL truncation only; a cut inside the body
(both markers intact) is invisible to the marker sweep. This closes the gap:

  write  - snapshot every campaign .md/.py into _tools/manifest.json
           (path -> {bytes, sha256, mtime}). Run at session-close, AFTER the
           close-sweep is clean, BEFORE the backup zip.
  verify - diff the live tree against the manifest. Run at session-open.
           Reports: SHRUNK (changed AND smaller - the corruption signature),
           CHANGED (different bytes), NEW, MISSING.

Usage:
    python3 _tools/manifest_check.py write
    python3 _tools/manifest_check.py verify
Exit code (verify): 0 = clean, 1 = differences found.
"""

import hashlib, json, os, sys

EXEMPT_DIRS = {"_backups", "_archive", "__pycache__", ".claude", ".git"}
MANIFEST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "manifest.json")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def walk():
    for dirpath, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in EXEMPT_DIRS and not d.startswith(".")]
        for name in files:
            if name.endswith((".md", ".py")):
                p = os.path.join(dirpath, name)
                yield os.path.relpath(p, ROOT).replace(os.sep, "/"), p


def snapshot():
    out = {}
    for rel, p in walk():
        raw = open(p, "rb").read()
        out[rel] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                    "mtime": os.path.getmtime(p)}
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "verify"
    if mode == "write":
        snap = snapshot()
        json.dump(snap, open(MANIFEST, "w", encoding="utf-8"), indent=1)
        print(f"manifest written: {len(snap)} files -> _tools/manifest.json")
        return 0
    if not os.path.isfile(MANIFEST):
        print("no manifest yet - run: python3 _tools/manifest_check.py write")
        return 0
    old = json.load(open(MANIFEST, encoding="utf-8"))
    new = snapshot()
    shrunk = [(r, old[r]["bytes"], new[r]["bytes"]) for r in old
              if r in new and new[r]["sha256"] != old[r]["sha256"] and new[r]["bytes"] < old[r]["bytes"]]
    changed = [r for r in old if r in new and new[r]["sha256"] != old[r]["sha256"]
               and new[r]["bytes"] >= old[r]["bytes"]]
    missing = [r for r in old if r not in new]
    added = [r for r in new if r not in old]
    if shrunk:
        print(f"SHRUNK ({len(shrunk)}) - changed AND smaller; inspect for truncation:")
        for r, ob, nb in shrunk: print(f"  {r}: {ob} -> {nb} bytes")
    if missing:
        print(f"MISSING ({len(missing)}):")
        for r in missing: print(f"  {r}")
    if changed:
        print(f"CHANGED ({len(changed)}):")
        for r in changed: print(f"  {r}")
    if added:
        print(f"NEW ({len(added)}):")
        for r in added: print(f"  {r}")
    if not (shrunk or changed or missing or added):
        print(f"manifest verify clean - {len(new)} files match the last close-snapshot.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())

# FILE-END · S0 · 2026-11-29
