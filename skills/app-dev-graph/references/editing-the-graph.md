# Editing the graph

Node kinds: `step` (do the work), `gate` (verify; failing edges loop back), `human` (stop for the person), `end` (single finish node).

Every edge needs a `when` written as a plain condition. Every non-end node needs at least one exit. Loop-backs should point at the node where the fix happens, usually `build`.

Examples
- Add a design-approval step: new node `client_ok` kind `human`; edge `design -> client_ok` "design drafted"; edge `client_ok -> build` "approved"; edge `client_ok -> design` "changes requested".
- Remove a step: delete the node and every edge touching it, reconnect its predecessor to its successor, run `validate`.
- Tighten publishing: add node ids to `require_human_before`.

Always run `python3 scripts/graph.py validate` after editing (use `python` or `py` if `python3` is missing). Use `mermaid` to review the shape visually.

When you add an edge, `go` can follow it right away: `go` only moves along edges of the current node.
