#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""Fair dice roller for the table. Usage:
  python3 _tools/roll.py "1d20+5" "3d4+3" "1d20+3 adv" "2d6" "1d20-1 dis"
Uses os-entropy (SystemRandom). Shows each die and the total."""
import sys, re
from random import SystemRandom
_r = SystemRandom()

def roll(expr):
    e = expr.strip().lower()
    adv = "adv" in e
    dis = "dis" in e
    e = e.replace("adv", "").replace("dis", "").replace(" ", "")
    m = re.fullmatch(r"(\d*)d(\d+)([+-]\d+)?", e)
    if not m:
        return f"{expr!r}: unparsed"
    n = int(m.group(1) or 1)
    faces = int(m.group(2))
    mod = int(m.group(3) or 0)
    ms = ("+" + str(mod)) if mod > 0 else (str(mod) if mod < 0 else "")
    if faces == 20 and (adv or dis):
        a, b = _r.randint(1, 20), _r.randint(1, 20)
        keep = max(a, b) if adv else min(a, b)
        _log(20, [a, b])
        return f"{expr}: ({a},{b}) take {keep}{ms} = {keep + mod}  [{'advantage' if adv else 'disadvantage'}]"
    dice = [_r.randint(1, faces) for _ in range(n)]
    _log(faces, dice)
    return f"{expr}: {dice}{ms} = {sum(dice) + mod}"

def _log(faces, dice):
    """Append every die to _tools/roll_log.csv (the player asked for an audit trail of every die): timestamp,faces,value."""
    try:
        import os, datetime
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "roll_log.csv"), "a", encoding="utf-8") as f:
            ts = datetime.datetime.now().isoformat(timespec="seconds")
            for d in dice:
                f.write(f"{ts},{faces},{d}\n")
    except Exception:
        pass

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        print(__doc__); sys.exit(0)
    for a in args:
        print(roll(a))
# FILE-END · S0 · 2026-11-29
