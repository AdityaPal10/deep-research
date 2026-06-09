# deep-research

A small multi-agent research loop built on LangGraph. You give it a question, it produces a
sourced answer with inline citations and a transcript of what it did.

It's deliberately not a generic agent framework. It does *one* shape of thing:

```
[supervisor]  plan(query) → sub-questions
       │
       ▼
[researcher]  for each sub-question: tool-use (web, arxiv, fetch) → notes
       │
       ▼
[critic]      grade notes; emit "needs more on X" or "ready"
       │           ↑
       └───────────┘   (loop until critic says ready or max-rounds)
       │
       ▼
[writer]      synthesize with citations
```

That shape is what I needed for most "I want a sourced answer to a real question" tasks. If
you want something else, fork it — the graph is ~80 lines.

## Install

```bash
pip install -e ".[dev,ui]"
export ANTHROPIC_API_KEY=...
export TAVILY_API_KEY=...
# optional, for tracing:
export LANGFUSE_PUBLIC_KEY=...
export LANGFUSE_SECRET_KEY=...
```

## Use

```bash
deep-research ask "what changed in the EU AI Act compliance requirements between 2024 and 2026?"
```

Streams a transcript of agent thinking + tool calls as it runs. The final answer goes to
stdout with `[1]`, `[2]` citations and a numbered reference list at the bottom.

To get an HTTP server with server-sent events instead:

```bash
deep-research serve --port 8000
# then POST {"query": "..."} to /research and read the stream
```

## Why these four agents

I tried fewer. They didn't work as well:

- **Supervisor alone** → could plan but kept "answering" without grounding. Hallucinated
  reasonable-sounding details on niche queries.
- **Supervisor + researcher** → reliable grounding, but for any question that needed > 2 facts
  the answer rambled and missed gaps. No one was checking it.
- **Add a critic** → critic loop catches "you didn't answer the part about X" and bounces back.
  This was the win. Most queries finish in 1–2 critic loops, hard cap at 4.
- **Add a writer** → splitting "synthesize" from "research" let me give the writer a much
  shorter system prompt and a hard "only cite from the notes" rule. Citation accuracy went
  from ~78% → ~93% in my private eval.

## Observability

If `LANGFUSE_*` env vars are set, every node call (agent + tool) is logged as a span. Useful
for finding the run where the critic loop ran out of patience and the writer silently shipped a
half-answer.

Local fallback: every run also writes a JSON transcript to `runs/<timestamp>.trace.json`. I use
that for offline debugging more than the dashboard.

## Structured citations

Notes flow through the graph as a typed list of `Source` objects (`url`, `quote`, `confidence`).
The writer can *only* cite from that list — there's a constrained-output check after generation
that strips bare claims without a `[n]` marker pointing at a real source. This eliminated the
"agent invents a study" failure mode that bit me twice in dev.

See `deepresearch/citation.py`.

## Caveats

- **English-language sources only** for now. Tavily handles other languages fine but the critic
  prompt is anglocentric and grades non-English notes harshly. Open issue for tracking.
- **No memory across runs.** Every question starts a fresh state. Good for evals, occasionally
  annoying in interactive use.
- **The critic occasionally agrees too easily** on fact-light questions. I have a partial fix
  on `experiments/critic-confidence` but haven't merged it.

## License

MIT.
