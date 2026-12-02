#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""
graph_extract.py — walk the campaign database, pull every ## Data block,
and assemble the whole thing into one object graph.

READ-ONLY on your .md files. It only reads them; it writes two NEW files:
  _tools/graph.json         — the assembled graph (nodes + edges), for tooling/queries
  _tools/graph_viewer.html  — a self-contained interactive map (just double-click it)

Run from anywhere:  python3 _tools/graph_extract.py
"""

import os, re, json, sys, html, datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Config / paths
# ---------------------------------------------------------------------------
TOOLS_DIR = Path(__file__).resolve().parent
ROOT      = TOOLS_DIR.parent                      # the campaign database root
OUT_JSON  = TOOLS_DIR / "graph.json"
OUT_HTML  = TOOLS_DIR / "graph_viewer.html"

# ---------------------------------------------------------------------------
# Relationship vocabulary (mirrors _schema.md). Forward<->inverse + symmetric.
# ---------------------------------------------------------------------------
INVERSE = {
    "located-at": "location-of", "location-of": "located-at",
    "part-of": "contains",       "contains": "part-of",
    "held-by": "holds",          "holds": "held-by",
    "kept-by": "keeps",          "keeps": "kept-by",
    "given-by": "gave",          "gave": "given-by",
    "made-by": "made",           "made": "made-by",
    "member-of": "has-member",   "has-member": "member-of",
    "leads": "led-by",           "led-by": "leads",
    "parent-of": "child-of",     "child-of": "parent-of",
    "mentor-of": "student-of",   "student-of": "mentor-of",
    "of-race": "race-of",        "race-of": "of-race",
    "of-creature": "creature-of", "creature-of": "of-creature",
    "appears-in": "features",    "features": "appears-in",
    "wields": "wielded-by",      "wielded-by": "wields",
    "opposes": "opposed-by",     "opposed-by": "opposes",
    # temporal / session predicates
    "introduced": "introduced-in", "introduced-in": "introduced",
    "advanced": "advanced-in",     "advanced-in": "advanced",
    "featured": "featured-in",     "featured-in": "featured",
    "follows": "followed-by",      "followed-by": "follows",
    "resolved": "resolved-by",     "resolved-by": "resolved",
}
SYMMETRIC = {"connects-to", "ally-of", "rival-of", "bonded-to", "tied-to", "related-to"}
VOCAB = set(INVERSE) | SYMMETRIC

KIND_OF = lambda nid: nid.split(":", 1)[0] if ":" in nid else "?"

# A ## Data section followed (non-greedy) by the first fenced ```json block.
DATA_RE = re.compile(r"##\s*Data\b.*?```json\s*(\{.*?\})\s*```", re.S)

# ---------------------------------------------------------------------------
# Extract
# ---------------------------------------------------------------------------
def extract():
    nodes, edges = {}, []
    problems = {"invalid_json": [], "missing_id": [], "dup_id": [],
                "unknown_predicate": [], "missing_target": []}
    scanned = data_files = 0

    for p in sorted(ROOT.rglob("*.md")):
        # Skip meta files (_index, _template, _schema, _antagonist_roster…) and our own tools dir.
        if p.name.startswith("_"):           continue
        if "_tools" in p.parts:              continue
        if "_archive" in p.parts or "_backups" in p.parts: continue   # backups/archive: never graph-ingest
        if "filestodelete" in p.parts or "deleteme" in p.parts or "_deletecontents" in p.parts: continue   # delete-staging: never graph-ingest
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        scanned += 1
        text = p.read_text(encoding="utf-8", errors="replace")
        m = DATA_RE.search(text)
        if not m:
            continue                          # canon/state/calendar etc.: not graph objects
        data_files += 1
        try:
            d = json.loads(m.group(1))
        except Exception as e:
            problems["invalid_json"].append([rel, str(e)])
            continue
        nid = d.get("id")
        if not nid:
            problems["missing_id"].append(rel); continue
        if nid in nodes:
            problems["dup_id"].append([nid, rel])
        rels = d.pop("relationships", []) or []
        d["_path"] = rel
        nodes[nid] = d
        for r in rels:
            pred, tgt = r.get("type"), r.get("target")
            if pred not in VOCAB:
                problems["unknown_predicate"].append([nid, pred, tgt])
            if not tgt:
                problems["missing_target"].append([nid, pred]); continue
            edges.append({"source": nid, "predicate": pred, "target": tgt,
                          "note": r.get("note"), "derived": False})

    # PCs are real nodes (pc/pc-<name>.md); nothing is seeded.

    # Derive inverse edges (each stored-once edge gets its reverse).
    seen = {(e["source"], e["predicate"], e["target"]) for e in edges}
    derived = []
    for e in edges:
        pred = e["predicate"]
        inv = pred if pred in SYMMETRIC else INVERSE.get(pred)
        if not inv:
            continue
        key = (e["target"], inv, e["source"])
        if key in seen:
            continue
        seen.add(key)
        derived.append({"source": e["target"], "predicate": inv,
                        "target": e["source"], "note": e.get("note"), "derived": True})
    all_edges = edges + derived

    # Validate targets: anything pointing at a non-existent node = unresolved (review list).
    ids = set(nodes)
    unresolved = sorted({e["target"] for e in all_edges if e["target"] not in ids})

    meta = {
        "generated": datetime.datetime.now().isoformat(timespec="seconds"),
        "root": str(ROOT),
        "md_scanned": scanned,
        "data_blocks": data_files,
        "nodes": len(nodes),
        "edges_declared": len(edges),
        "edges_derived": len(derived),
        "edges_total": len(all_edges),
    }
    return nodes, all_edges, unresolved, problems, meta

# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------
def report(nodes, edges, unresolved, problems, meta):
    by_kind, by_pred = {}, {}
    for n in nodes.values():
        by_kind[n.get("kind", "?")] = by_kind.get(n.get("kind", "?"), 0) + 1
    for e in edges:
        by_pred[e["predicate"]] = by_pred.get(e["predicate"], 0) + 1
    L = []
    L.append("=" * 64)
    L.append("CAMPAIGN OBJECT GRAPH — extraction report")
    L.append("=" * 64)
    L.append(f"  scanned {meta['md_scanned']} .md files · {meta['data_blocks']} carried a ## Data block")
    L.append(f"  nodes: {meta['nodes']}   edges: {meta['edges_total']} "
             f"({meta['edges_declared']} declared + {meta['edges_derived']} derived inverses)")
    L.append("")
    L.append("  nodes by kind:   " + ", ".join(f"{k}={v}" for k, v in sorted(by_kind.items())))
    L.append("  edges by type:   " + ", ".join(f"{k}={v}" for k, v in sorted(by_pred.items())))
    L.append("")
    L.append("-- HEALTH --------------------------------------------------------")
    def block(title, items, fmt=str):
        L.append(f"  {title}: {len(items)}")
        for it in items[:40]:
            L.append("      - " + fmt(it))
        if len(items) > 40:
            L.append(f"      … and {len(items)-40} more")
    block("invalid JSON", problems["invalid_json"], lambda x: f"{x[0]}  ({x[1]})")
    block("missing id", problems["missing_id"])
    block("duplicate id", problems["dup_id"], lambda x: f"{x[0]}  ({x[1]})")
    block("unknown predicate (not in schema vocab)", problems["unknown_predicate"],
          lambda x: f"{x[0]} —{x[1]}→ {x[2]}")
    block("edge missing target", problems["missing_target"], lambda x: f"{x[0]} —{x[1]}→ ?")
    block("unresolved targets (no file — review, not necessarily a bug)", unresolved)
    L.append("=" * 64)
    return "\n".join(L)

# ---------------------------------------------------------------------------
# Viewer (self-contained HTML with data embedded; vis-network from CDN)
# ---------------------------------------------------------------------------
VIEWER_TMPL = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Campaign Graph</title>
<script src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
<style>
  html,body{margin:0;height:100%;font-family:system-ui,sans-serif;background:#15171c;color:#e6e6e6}
  #net{width:100%;height:100vh}
  #panel{position:fixed;top:10px;left:10px;background:#1e2128cc;border:1px solid #333;
         border-radius:10px;padding:10px 12px;max-width:320px;backdrop-filter:blur(4px);font-size:13px}
  #panel h1{font-size:15px;margin:0 0 6px} .leg{display:flex;gap:6px;flex-wrap:wrap;margin-top:6px}
  .chip{display:inline-flex;align-items:center;gap:5px;padding:2px 7px;border-radius:20px;font-size:11px;background:#23262e}
  .dot{width:9px;height:9px;border-radius:50%} input{width:100%;box-sizing:border-box;margin-top:8px;
         padding:5px 7px;background:#0e1014;border:1px solid #333;color:#e6e6e6;border-radius:6px}
  #info{margin-top:8px;font-size:12px;color:#b9c0cc;max-height:40vh;overflow:auto}
  #info b{color:#fff} small{color:#7f8896}
</style></head><body>
<div id="panel">
  <h1>Campaign object graph</h1>
  <small>__META__</small>
  <div class="leg" id="legend"></div>
  <input id="q" placeholder="search a node by name…" autocomplete="off">
  <div id="info"><small>click a node to see its edges · 🔒 = has DM-reserve</small></div>
</div>
<div id="net"></div>
<script>
const DATA = __DATA__;
const COLORS = {pc:'#ffffff', npc:'#5aa9e6', item:'#f2c14e', location:'#6fcf97', faction:'#b388eb',
                ability:'#ef767a', quest:'#f4a259', race:'#48c9b0', creature:'#c0392b', session:'#9aa3b8', '?':'#888'};
const nodes = new vis.DataSet(DATA.nodes.map(n=>({
  id:n.id, label:(n.dm_reserve?'🔒 ':'')+(n.name||n.id),
  color:{background:COLORS[n.kind]||'#888', border:'#0a0c10'},
  font:{color:'#e6e6e6'}, shape:'dot',
  value:1+(DATA.degree[n.id]||0), _n:n
})));
const edges = new vis.DataSet(DATA.edges.map(e=>({
  from:e.source, to:e.target, label:e.predicate, arrows:e.derived?'':'to',
  dashes:e.derived, color:{color:e.derived?'#39414d':'#5b6473', opacity:0.7},
  font:{color:'#8893a3',size:9,strokeWidth:0}, smooth:{type:'continuous'}
})));
const net = new vis.Network(document.getElementById('net'), {nodes,edges}, {
  physics:{barnesHut:{gravitationalConstant:-9000,springLength:130,springConstant:0.02},stabilization:{iterations:220}},
  interaction:{hover:true,tooltipDelay:120},
  nodes:{scaling:{min:8,max:40}}, edges:{selectionWidth:2}
});
const legend=document.getElementById('legend');
Object.entries(COLORS).forEach(([k,c])=>{if(k!=='?'){const s=document.createElement('span');
  s.className='chip';s.innerHTML=`<span class="dot" style="background:${c}"></span>${k}`;legend.appendChild(s);}});
const info=document.getElementById('info');
function show(id){const n=DATA.byId[id]; if(!n){info.innerHTML='<small>unresolved node: '+id+'</small>';return;}
  const out=DATA.edges.filter(e=>e.source===id&&!e.derived).map(e=>`&nbsp;&nbsp;—${e.predicate}→ <b>${e.target}</b>`+(e.note?` <small>(${e.note})</small>`:''));
  const inc=DATA.edges.filter(e=>e.target===id).map(e=>`&nbsp;&nbsp;<b>${e.source}</b> —${e.predicate}→`);
  info.innerHTML=`<b>${(n.dm_reserve?'🔒 ':'')+(n.name||n.id)}</b> <small>${n.kind}${n.type?' · '+n.type.join(', '):''}</small><br>`
    +`<small>${n.id}${n.status?' · '+n.status:''}${n.last_confirmed?' · '+n.last_confirmed:''}</small><br><br>`
    +(out.length?`<u>outgoing</u><br>${out.join('<br>')}<br><br>`:'')
    +(inc.length?`<u>incoming</u><br>${inc.join('<br>')}`:'');
}
net.on('click', p=>{ if(p.nodes.length) show(p.nodes[0]); });
document.getElementById('q').addEventListener('input', e=>{
  const v=e.target.value.toLowerCase(); if(!v)return;
  const hit=DATA.nodes.find(n=>(n.name||n.id).toLowerCase().includes(v));
  if(hit){net.selectNodes([hit.id]);net.focus(hit.id,{scale:1.1,animation:true});show(hit.id);}
});
</script></body></html>"""

def write_viewer(nodes, edges, meta):
    degree = {}
    for e in edges:
        degree[e["source"]] = degree.get(e["source"], 0) + 1
        degree[e["target"]] = degree.get(e["target"], 0) + 1
    payload = {
        "nodes": list(nodes.values()),
        "edges": edges,
        "byId": nodes,
        "degree": degree,
    }
    meta_str = (f"{meta['nodes']} nodes · {meta['edges_total']} edges · "
                f"generated {meta['generated']}")
    h = VIEWER_TMPL.replace("__DATA__", json.dumps(payload)).replace("__META__", html.escape(meta_str))
    OUT_HTML.write_text(h, encoding="utf-8")

# ---------------------------------------------------------------------------
def main():
    nodes, edges, unresolved, problems, meta = extract()
    OUT_JSON.write_text(json.dumps(
        {"meta": meta, "nodes": list(nodes.values()), "edges": edges,
         "unresolved_targets": unresolved, "problems": problems},
        indent=2), encoding="utf-8")
    write_viewer(nodes, edges, meta)
    print(report(nodes, edges, unresolved, problems, meta))
    print(f"\nwrote: {OUT_JSON}\nwrote: {OUT_HTML}")

if __name__ == "__main__":
    main()
# FILE-END · S0 · 2026-11-29
