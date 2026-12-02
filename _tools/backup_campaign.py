#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""
backup_campaign.py - make a timestamped .zip snapshot of the campaign into _backups/.

WHY A ZIP (not a mirrored folder): graph_extract.py recursively globs *.md, so loose
backup copies of the object files would create DUPLICATE ids and corrupt the graph. A
single .zip is invisible to the tooling, is compact (the campaign is almost all text),
and is versioned. NOTE: an in-repo backup does NOT protect against a drive failure -
copy a zip off-machine periodically for that.

READ-ONLY on campaign files; the only thing it writes is the zip in _backups/.

Usage:
  python3 _tools/backup_campaign.py            # make a snapshot, keep all
  python3 _tools/backup_campaign.py --keep 30  # keep only the 30 most recent, prune older
"""
import os, sys, zipfile, datetime, re, argparse, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKUPS = os.path.join(ROOT, "_backups")
# DOCTRINE: the delete-staging dir is excluded by EVERY walker (backup, graph, lints).
# Its contents once ballooned a campaign's zips from about 5 MB to over 120 MB.
EXCLUDE_DIRS = {"_backups", ".git", "__pycache__", ".obsidian", "filestodelete"}
EXCLUDE_FILES = {"voice_config.json"}   # never archive any local secret-bearing config

def session_label():
    """Best-effort 'S{N}' from the live scene state; falls back to date-only."""
    for rel in ("state/scene.md", "_RESUME.md"):
        try:
            t = open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace").read()
            m = re.search(r"session:\s*(\d+)", t) or re.search(r"\bS(\d{1,3})\b", t)
            if m:
                return f"S{m.group(1)}"
        except Exception:
            pass
    return "Sxx"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep", type=int, default=0, help="keep only the N most recent zips (0 = keep all)")
    args = ap.parse_args()

    os.makedirs(BACKUPS, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
    name = f"campaign_{session_label()}_{stamp}.zip"
    dest = os.path.join(BACKUPS, name)

    n = raw = 0
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for dp, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]   # never recurse into backups
            for f in files:
                if f in EXCLUDE_FILES:
                    continue
                fp = os.path.join(dp, f)
                rel = os.path.relpath(fp, ROOT)
                try:
                    raw += os.path.getsize(fp)
                    z.write(fp, rel)
                    n += 1
                except Exception as e:
                    print(f"  skip {rel}: {e}")

    zs = os.path.getsize(dest)
    print(f"backup written: _backups/{name}")
    print(f"  files: {n}   uncompressed: {raw/1024:.0f} KB   zip: {zs/1024:.0f} KB   ratio: {raw/max(zs,1):.1f}x")

    if args.keep > 0:
        zips = sorted(glob.glob(os.path.join(BACKUPS, "campaign_*.zip")), key=os.path.getmtime)
        for old in zips[:-args.keep]:
            try:
                os.remove(old)
                print(f"  pruned: {os.path.basename(old)}")
            except OSError as e:
                print(f"  could not prune {os.path.basename(old)} ({e}); delete old zips manually")

    print("  restore: unzip the archive somewhere OUTSIDE the repo, then diff / copy back the files you need.")
    print("  off-machine: copy this one zip to cloud storage or a USB stick for disaster recovery.")

if __name__ == "__main__":
    main()
# FILE-END · S0 · 2026-11-29
