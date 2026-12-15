#!/usr/bin/env python3
"""Validate, draw, and walk the app development graph.

  graph.py validate [--graph FILE]
  graph.py mermaid  [--graph FILE]
  graph.py next NODE_ID [--graph FILE]     show node and outgoing edges
  graph.py where [--state FILE] [--graph FILE]
  graph.py go NODE_ID [--state FILE] [--dry-run] [--force]
      move the marker along an outgoing edge of the current node
      (default state: .app-dev-state.json; --force allows a jump with no edge)

Only reads the graph; `go` writes the small state file unless --dry-run.
"""
import argparse, json, os, sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_GRAPH = os.path.join(HERE, "..", "graph.json")
KINDS = {"step", "gate", "human", "end"}


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def validate(g):
    errs = []
    ids = [n["id"] for n in g["nodes"]]
    if len(ids) != len(set(ids)):
        errs.append("duplicate node ids")
    S = set(ids)
    for n in g["nodes"]:
        if n.get("kind") not in KINDS:
            errs.append(f"{n['id']}: bad kind {n.get('kind')}")
        for k in ("title", "do", "done_when"):
            if not n.get(k):
                errs.append(f"{n['id']}: missing {k}")
    for k in ("start", "end"):
        if g.get(k) not in S:
            errs.append(f"{k} node not found: {g.get(k)}")
    adj = {i: [] for i in S}
    for e in g["edges"]:
        for k in ("from", "to"):
            if e.get(k) not in S:
                errs.append(f"dangling edge {e}")
        if not e.get("when"):
            errs.append(f"edge without condition: {e.get('from')} -> {e.get('to')}")
        if e.get("from") in adj and e.get("to") in S:
            adj[e["from"]].append(e["to"])

    def reach(s, a):
        seen, st = {s}, [s]
        while st:
            for m in a.get(st.pop(), []):
                if m not in seen:
                    seen.add(m); st.append(m)
        return seen

    if g.get("start") in S:
        r = reach(g["start"], adj)
        for i in S - r:
            errs.append(f"unreachable from start: {i}")
        if g.get("end") in S and g["end"] not in r:
            errs.append("end node unreachable")
    radj = {i: [] for i in S}
    for a, bs in adj.items():
        for b in bs:
            radj[b].append(a)
    if g.get("end") in S:
        for i in S - reach(g["end"], radj):
            errs.append(f"cannot reach end: {i}")
    for n in g["nodes"]:
        if n.get("kind") == "end" and adj.get(n["id"]):
            errs.append(f"end node has outgoing edges: {n['id']}")
        if n.get("kind") != "end" and not adj.get(n["id"]):
            errs.append(f"dead end: {n['id']}")
    # nodes listed in "require_human_before" must be reachable only through a human node
    humans = {n["id"] for n in g["nodes"] if n.get("kind") == "human"}
    a2 = {k: [x for x in v if x not in humans] for k, v in adj.items() if k not in humans}
    for t in g.get("require_human_before", []):
        if t not in S:
            errs.append(f"require_human_before: unknown node {t}")
        elif g["start"] not in humans and t in reach(g["start"], a2):
            errs.append(f"{t} can be reached without passing a human node")
    return errs


def mermaid(g):
    out = ["flowchart TD"]
    for n in g["nodes"]:
        t = n["title"].replace('"', "'")
        shape = {"human": '{{"%s"}}', "gate": '{"%s"}', "end": '(["%s"])'}.get(n["kind"], '["%s"]')
        out.append(f"  {n['id']}{shape % t}")
    for e in g["edges"]:
        w = e["when"].replace('"', "'")
        out.append(f'  {e["from"]} -->|"{w}"| {e["to"]}')
    return "\n".join(out)


def show(g, nid):
    n = next((x for x in g["nodes"] if x["id"] == nid), None)
    if not n:
        sys.exit(f"no such node: {nid}")
    print(f"[{n['kind']}] {n['id']}: {n['title']}\nDO: {n['do']}\nDONE WHEN: {n['done_when']}")
    if n.get("uses"):
        print(f"USES: skill '{n['uses']}' if installed; otherwise do the steps above inline.")
    if n["kind"] == "human":
        print("HUMAN GATE: stop and wait for the person.")
    print("NEXT:")
    for e in g["edges"]:
        if e["from"] == nid:
            print(f"  - if {e['when']} -> {e['to']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["validate", "mermaid", "next", "where", "go"])
    ap.add_argument("node", nargs="?")
    ap.add_argument("--graph", default=DEFAULT_GRAPH)
    ap.add_argument("--state", default=".app-dev-state.json")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true", help="allow a jump with no edge (only when the person asks)")
    a = ap.parse_args()
    g = load(a.graph)
    if a.cmd == "validate":
        e = validate(g)
        print("OK: graph is valid (%d nodes, %d edges)" % (len(g["nodes"]), len(g["edges"])) if not e else "\n".join("ERROR: " + x for x in e))
        sys.exit(1 if e else 0)
    if a.cmd == "mermaid":
        print(mermaid(g))
    elif a.cmd == "next":
        show(g, a.node or g["start"])
    elif a.cmd == "where":
        cur = load(a.state)["current"] if os.path.exists(a.state) else g["start"]
        show(g, cur)
    elif a.cmd == "go":
        if not a.node or a.node not in {n["id"] for n in g["nodes"]}:
            sys.exit("give a valid node id")
        st = load(a.state) if os.path.exists(a.state) else {"visits": {}}
        st.setdefault("visits", {})
        cur = st.get("current", g["start"])
        allowed = {e["to"] for e in g["edges"] if e["from"] == cur}
        if not os.path.exists(a.state):
            allowed.add(g["start"])
        if a.node not in allowed:
            if not a.force:
                exits = ", ".join(sorted(allowed)) or "(none)"
                sys.exit(f"no edge {cur} -> {a.node}. Allowed: {exits}. Use --force only if the person asked.")
            print(f"WARNING: forced jump {cur} -> {a.node} (no edge). Human gates may have been skipped.")
        st["visits"][a.node] = st["visits"].get(a.node, 0) + 1
        lim = g.get("loop_limits", {}).get(a.node)
        if lim and st["visits"][a.node] > lim:
            print(f"WARNING: {a.node} visited {st['visits'][a.node]} times (limit {lim}). Ask the person before looping again.")
        st["current"] = a.node
        st["updated"] = datetime.now().isoformat(timespec="seconds")
        if a.dry_run:
            print("dry-run:", json.dumps(st))
        else:
            with open(a.state, "w", encoding="utf-8") as f:
                json.dump(st, f, indent=2)
            print("now at", a.node)
        show(g, a.node)


main()
