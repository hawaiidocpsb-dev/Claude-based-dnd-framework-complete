#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""balance_calc.py - the worksheet's arithmetic, done the same way every time (_workshop/SPEC.md ## 4, step 5).

    python3 _workshop/tools/balance_calc.py hit  <bonus> <AC> [--adv|--dis] [--crit 20]
    python3 _workshop/tools/balance_calc.py save <mod> <DC> [--adv|--dis]
    python3 _workshop/tools/balance_calc.py budget <level> [<level> ...]
    python3 _workshop/tools/balance_calc.py kill --hp 122 --ac 21 [--dmg "6d6+4"] \
            --atk "+9:2d10+4+3d6:adv:autocrit" --atk "+9:2d10+4+3d6:adv:autocrit" \
            [--save "17:+6:14d6:half:adv"] [--n 200000]

hit    - chance to hit (natural 1 misses, natural 20 hits), the crit chance, and the non-crit chance.
save   - chance to succeed (2024: no automatic success or failure on a save).
budget - the 2024 XP Budget per Character, read from srd/gameplay-toolbox.md, per level and summed.
kill   - Monte Carlo: the chance that ONE round of the listed effects reaches --hp.
         --atk  BONUS:DICE[:adv|:dis][:autocrit][:crit=N]   autocrit = every hit is a crit (Paralyzed, within 5 ft)
         --save DC:MOD:DICE:half|none[:adv|:dis]            the target saves; half or nothing on a success
         --dmg  DICE                                        damage taken with no roll (an already-failed save)
         A crit doubles the dice, not the flat bonus. DICE like 2d10+4+3d6.
"""
import argparse, os, random, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def d20(mode):
    a = random.randint(1, 20)
    if mode == 'adv':
        return max(a, random.randint(1, 20))
    if mode == 'dis':
        return min(a, random.randint(1, 20))
    return a

def p_hit(bonus, ac, mode=None, crit=20):
    def one(r):
        return r == 20 or (r != 1 and (r + bonus >= ac or r >= crit))
    p = sum(one(r) for r in range(1, 21)) / 20.0
    c = sum(1 for r in range(1, 21) if r >= crit and one(r)) / 20.0
    if mode == 'adv':
        p, c = 1 - (1 - p) ** 2, 1 - (1 - c) ** 2
    elif mode == 'dis':
        p, c = p * p, c * c
    return p, c

def p_save(mod, dc, mode=None):
    p = sum(1 for r in range(1, 21) if r + mod >= dc) / 20.0
    if mode == 'adv':
        return 1 - (1 - p) ** 2
    if mode == 'dis':
        return p * p
    return p

def parse_dice(s):
    terms = re.findall(r'([+-]?)\s*(\d+d\d+|\d+)', s.replace(' ', ''))
    dice, flat = [], 0
    for sign, t in terms:
        k = -1 if sign == '-' else 1
        if 'd' in t:
            n, f = t.split('d')
            dice.append((k * int(n), int(f)))
        else:
            flat += k * int(t)
    return dice, flat

def roll(spec, crit=False):
    dice, flat = spec
    tot = flat
    for n, f in dice:
        cnt = abs(n) * (2 if crit else 1)
        s = sum(random.randint(1, f) for _ in range(cnt))
        tot += s if n > 0 else -s
    return max(0, tot)

def budget(levels):
    t = open(os.path.join(ROOT, 'srd', 'gameplay-toolbox.md'), encoding='utf-8').read()
    i = t.find('**XP Budget per Character**')
    if i < 0:
        sys.exit('XP Budget table not found in srd/gameplay-toolbox.md')
    body = t[i:i + 6000].replace('\n', '')
    rows = {}
    for tr in re.findall(r'<tr>(.*?)</tr>', body):
        cells = [re.sub(r'<[^>]+>', '', c).strip() for c in re.findall(r'<td>(.*?)</td>', tr)]
        if len(cells) == 4 and cells[0].isdigit():
            rows[int(cells[0])] = [int(c.replace(',', '')) for c in cells[1:]]
    tot = [0, 0, 0]
    for L in levels:
        if L not in rows:
            sys.exit('no budget row for level %d' % L)
        lo, mo, hi = rows[L]
        print('level %2d: Low %6s · Moderate %6s · High %6s' % (L, format(lo, ','), format(mo, ','), format(hi, ',')))
        tot = [tot[0] + lo, tot[1] + mo, tot[2] + hi]
    print('party   : Low %6s · Moderate %6s · High %6s' % tuple(format(x, ',') for x in tot))

def kill(a):
    atks = []
    for s in a.atk:
        parts = s.split(':')
        bonus, spec = int(parts[0]), parse_dice(parts[1])
        mode = 'adv' if 'adv' in parts[2:] else ('dis' if 'dis' in parts[2:] else None)
        auto = 'autocrit' in parts[2:]
        crit = 20
        for p in parts[2:]:
            if p.startswith('crit='):
                crit = int(p[5:])
        atks.append((bonus, spec, mode, auto, crit))
    saves = []
    for s in a.save:
        parts = s.split(':')
        dc, mod, spec, onsucc = int(parts[0]), int(parts[1]), parse_dice(parts[2]), parts[3]
        mode = 'adv' if 'adv' in parts[4:] else ('dis' if 'dis' in parts[4:] else None)
        saves.append((dc, mod, spec, onsucc, mode))
    flats = [parse_dice(s) for s in a.dmg]
    hits = 0
    totals = []
    for _ in range(a.n):
        t = sum(roll(f) for f in flats)
        for bonus, spec, mode, auto, crit in atks:
            r = d20(mode)
            if r == 20 or (r != 1 and (r + bonus >= a.ac or r >= crit)):
                t += roll(spec, crit=(auto or r >= crit))
        for dc, mod, spec, onsucc, mode in saves:
            dmg = roll(spec)
            if d20(mode) + mod >= dc:
                dmg = dmg // 2 if onsucc == 'half' else 0
            t += dmg
        totals.append(t)
        hits += t >= a.hp
    totals.sort()
    print('one round, %d trials: P(>= %d hp) = %.4f · mean %.1f · median %d · 99th pct %d · max seen %d'
          % (a.n, a.hp, hits / a.n, sum(totals) / a.n, totals[a.n // 2], totals[int(a.n * 0.99)], totals[-1]))

def main():
    ap = argparse.ArgumentParser(description='worksheet arithmetic')
    sub = ap.add_subparsers(dest='cmd', required=True)
    h = sub.add_parser('hit'); h.add_argument('bonus', type=int); h.add_argument('ac', type=int)
    h.add_argument('--adv', action='store_true'); h.add_argument('--dis', action='store_true'); h.add_argument('--crit', type=int, default=20)
    s = sub.add_parser('save'); s.add_argument('mod', type=int); s.add_argument('dc', type=int)
    s.add_argument('--adv', action='store_true'); s.add_argument('--dis', action='store_true')
    b = sub.add_parser('budget'); b.add_argument('levels', type=int, nargs='+')
    k = sub.add_parser('kill'); k.add_argument('--hp', type=int, required=True); k.add_argument('--ac', type=int, required=True)
    k.add_argument('--atk', action='append', default=[]); k.add_argument('--save', action='append', default=[])
    k.add_argument('--dmg', action='append', default=[]); k.add_argument('--n', type=int, default=200000)
    k.add_argument('--seed', type=int)
    a = ap.parse_args()
    if a.cmd == 'hit':
        mode = 'adv' if a.adv else ('dis' if a.dis else None)
        p, c = p_hit(a.bonus, a.ac, mode, a.crit)
        print('hit %.4f · crit %.4f · non-crit hit %.4f' % (p, c, p - c))
    elif a.cmd == 'save':
        mode = 'adv' if a.adv else ('dis' if a.dis else None)
        print('save succeeds %.4f · fails %.4f' % (p_save(a.mod, a.dc, mode), 1 - p_save(a.mod, a.dc, mode)))
    elif a.cmd == 'budget':
        budget(a.levels)
    elif a.cmd == 'kill':
        if a.seed is not None:
            random.seed(a.seed)
        kill(a)
    return 0

if __name__ == '__main__':
    sys.exit(main())
# FILE-END · S0 · 2026-11-29
