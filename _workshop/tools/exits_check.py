#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""exits_check.py - every keyed area's **Exits:** line against the module graph's edges.

    python3 _workshop/tools/exits_check.py <slug>

The key is modules/<slug>/<slug>-keyed.md; the graph is the one *-graph.json in modules/<slug>/.
An area heading must read  `### <n> · <title> `n<id>``  (the template's form). Its Exits line names
other areas by number in parentheses - "(2)", "(17)". Text with no number ("off the map") is ignored.
Exit code 0 when every area's numbers equal its graph neighbours; 1 with a list of mismatches.

ID MODE (for a module whose ID plan names nodes <site>-<NN> - e.g. mill-01, mill-gp, hub-road):
when the graph's node ids are not all of the form n<digits>, an area heading reads  `### <node-id> · <title>`
and its Exits line names neighbours by node id in parentheses - "(mill-01)", "(mill-ny) or (mill-sy)",
"(mill-ny, mill-sy)". The area's body ends at the next ##/### heading. The numeric mode is unchanged.
"""
import glob, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    slug = sys.argv[1]
    d = os.path.join(ROOT, 'modules', slug)
    keys = glob.glob(os.path.join(d, '*-keyed.md'))
    graphs = glob.glob(os.path.join(d, '*-graph.json'))
    if len(keys) != 1 or len(graphs) != 1:
        sys.exit('need exactly one *-keyed.md and one *-graph.json in ' + d)
    text = open(keys[0], encoding='utf-8').read()
    g = json.load(open(graphs[0], encoding='utf-8'))
    key_to_id = {str(n.get('key')): n['id'] for n in g['nodes']}
    id_to_key = {v: k for k, v in key_to_id.items()}
    nbrs = {n['id']: set() for n in g['nodes']}
    for e in g['edges']:
        nbrs.setdefault(e['source'], set()).add(e['target'])
        nbrs.setdefault(e['target'], set()).add(e['source'])

    if not all(re.fullmatch(r'n\d+', n['id']) for n in g['nodes']):
        return id_mode(slug, text, g, nbrs)
    heads = list(re.finditer(r'^### (\d+) \S .*?`(n\d+)`.*$', text, re.M))
    problems, seen = [], set()
    for i, h in enumerate(heads):
        num, nid = h.group(1), h.group(2)
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        body = text[h.end():end]
        stop = re.search(r'^## ', body, re.M)
        if stop:
            body = body[:stop.start()]
        seen.add(nid)
        if key_to_id.get(num) != nid:
            problems.append('area %s: heading id %s, graph key %s -> %s' % (num, nid, num, key_to_id.get(num)))
        ex = re.findall(r'^\*\*Exits:\*\*(.*)$', body, re.M)
        if len(ex) != 1:
            problems.append('area %s: %d Exits lines (need 1)' % (num, len(ex)))
            continue
        named = {key_to_id.get(m) for m in re.findall(r'\((\d+)\)', ex[0])}
        if None in named:
            problems.append('area %s: Exits names an area number not in the graph' % num)
            named.discard(None)
        graph = nbrs.get(nid, set())
        if named != graph:
            miss = sorted(id_to_key.get(x, x) for x in graph - named)
            extra = sorted(id_to_key.get(x, x) for x in named - graph)
            problems.append('area %s: key-only %s · graph-only %s' % (num, extra or '-', miss or '-'))
    for nid in nbrs:
        if nid not in seen:
            problems.append('graph node %s has no keyed area heading' % nid)
    print('%s: %d keyed areas, %d graph nodes, %d edges' % (slug, len(heads), len(g['nodes']), len(g['edges'])))
    if problems:
        print('MISMATCHES (%d):' % len(problems))
        for p in problems:
            print('  ' + p)
        return 1
    print('OK - every Exits line matches the graph exactly')
    return 0

def id_mode(slug, text, g, nbrs):
    ids = {n['id'] for n in g['nodes']}
    heads = [h for h in re.finditer(r'^### (\S+) \u00b7 .*$', text, re.M) if h.group(1) in ids]
    stops = [m.start() for m in re.finditer(r'^#{2,3} ', text, re.M)]
    problems, seen = [], set()
    for h in heads:
        nid = h.group(1)
        if nid in seen:
            problems.append('area %s: two headings' % nid)
        seen.add(nid)
        end = min([x for x in stops if x > h.start()] + [len(text)])
        ex = re.findall(r'^\*\*Exits:\*\*(.*)$', text[h.end():end], re.M)
        if len(ex) != 1:
            problems.append('area %s: %d Exits lines (need 1)' % (nid, len(ex)))
            continue
        named = set()
        for grp in re.findall(r'\(([^()]*)\)', ex[0]):
            for tok in re.split(r'[,\s]+', grp):
                if tok in ids:
                    named.add(tok)
        graph = nbrs.get(nid, set())
        if named != graph:
            problems.append('area %s: key-only %s · graph-only %s' % (nid, sorted(named - graph) or '-', sorted(graph - named) or '-'))
    for nid in nbrs:
        if nid not in seen:
            problems.append('graph node %s has no keyed area heading' % nid)
    print('%s: %d keyed areas, %d graph nodes, %d edges (id mode)' % (slug, len(heads), len(g['nodes']), len(g['edges'])))
    if problems:
        print('MISMATCHES (%d):' % len(problems))
        for p in problems:
            print('  ' + p)
        return 1
    print('OK - every Exits line matches the graph exactly')
    return 0

if __name__ == '__main__':
    sys.exit(main())
# FILE-END · S0 · 2026-11-29
