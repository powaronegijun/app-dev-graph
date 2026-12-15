---
name: app-dev-graph
description: Run an app, skill or site build by walking a procedure stored as a graph (nodes, conditional edges, loop-backs, human gates) instead of a loose checklist. Use when the user says "start a new app", "what is the next step", "where am I in the build", "walk the dev procedure", "draw my development flow", "validate or edit the workflow graph", or "graph engineering". Also use to customize the procedure itself (add/remove steps). Not for writing the app code itself.
---

# app-dev-graph

The development procedure lives in `graph.json`. This skill walks it. To change how you work, edit the graph, not this file.

## How to walk

Paths: `scripts/graph.py` and `graph.json` are relative to this skill's folder, not the project. Run the script by its full path from the project folder, so the state file `.app-dev-state.json` lands in the project. If `python3` is not found (common on Windows), use `python` or `py` instead.

1. First time in a project: `python3 scripts/graph.py validate`, then `python3 scripts/graph.py where` (starts at the start node).
2. Read the node: DO, DONE WHEN, and NEXT. Do the work. Check DONE WHEN honestly; do not mark done on a guess.
3. Pick the outgoing edge whose condition is true. Move with `python3 scripts/graph.py go <node_id>`. `go` only follows an outgoing edge of the current node. Failures take the loop-back edge, not a skip. Use `--force` only when the person asks for the jump.
4. Report to the person at each gate: current node, what was verified, what was not, next node.

## Rules

- `kind: human` nodes are hard stops. Never deploy, send, pay or delete yourself. Prepare everything so one action remains, hand it over, wait.
- `loop_limits` cap repeated rounds. When `go` warns about a limit, stop and ask the person.
- A node with `uses` names an optional skill. If installed, use it; otherwise do the DO text inline.
- "Done" means a public URL works or the recipient received it (node `confirm_live`).
- Mark guesses as guesses and unverified items as unverified.

## Commands

| Command | Meaning |
|---|---|
| `graph.py validate` | Find dangling edges, unreachable nodes, dead ends, human-gate bypass |
| `graph.py mermaid` | Print a Mermaid diagram to show the person |
| `graph.py where` / `next <id>` | Show current / given node and its exits |
| `graph.py go <id> [--dry-run] [--force]` | Move the marker along an edge (state in `.app-dev-state.json`) |

## Customizing

Edit `graph.json`: add a node (id, title, kind, do, done_when), connect it with edges that each carry a `when`, add its id to `require_human_before` if reaching it must follow a human step, then run `validate`. Details: `references/editing-the-graph.md`.
