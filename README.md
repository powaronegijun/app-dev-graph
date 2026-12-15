# app-dev-graph

A Claude Code skill that turns your app development procedure into a graph (nodes, conditional edges, loop-backs, human gates) and walks it step by step.

## What it does
- Stores the procedure in `graph.json`, so you can change your workflow by editing data.
- Tells Claude where you are and what the next step is, including where to loop back on failure.
- Stops at human gates (cost approval, publishing) instead of acting alone.
- Validates the graph and draws it as a Mermaid diagram.

## Install
Marketplace:
```bash
/plugin marketplace add powaronegijun/app-dev-graph
/plugin install app-dev-graph@app-dev-graph
```
Manual:
```bash
git clone https://github.com/powaronegijun/app-dev-graph.git /tmp/app-dev-graph
mkdir -p ~/.claude/skills && cp -r /tmp/app-dev-graph/skills/app-dev-graph ~/.claude/skills/
```
Requires Python 3. Restart Claude Code afterwards.

## Diagram
![flow](docs/flow.png)

## Use
- "Start a new app and walk the dev procedure"
- "Where am I in the build?"
- "Draw my development flow"
- "Add a client approval step to the graph"

## Layout
```
skills/app-dev-graph/
  SKILL.md
  graph.json
  scripts/graph.py
  references/editing-the-graph.md
```

## License and terms
See [LICENSE](LICENSE) and [TERMS.md](TERMS.md). Copyright (c) 2026 TOMIFULL
