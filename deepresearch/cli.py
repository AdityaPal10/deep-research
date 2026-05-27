from __future__ import annotations

import uuid

import typer
from rich.console import Console
from rich.markdown import Markdown

from .graph import build_graph
from .tracing import langfuse_handler, write_local_trace

app = typer.Typer(no_args_is_help=True, add_completion=False)
console = Console()


@app.command()
def ask(
    query: str = typer.Argument(...),
    max_rounds: int = typer.Option(3, help="cap on critic loop iterations"),
):
    """One-shot research run."""
    graph = build_graph()
    run_id = uuid.uuid4().hex[:10]
    initial = {"query": query, "max_rounds": max_rounds, "run_id": run_id}

    cfg = {"callbacks": [h] for h in [langfuse_handler()] if h is not None}
    # streaming over node events: shows agents as they go
    for chunk in graph.stream(initial, config=cfg):
        for node, val in chunk.items():
            console.print(f"[dim]→ {node}[/]")
            if node == "supervisor" and "plan" in val:
                for q in val["plan"].sub_questions:
                    console.print(f"  · {q}")
            elif node == "researcher" and "sources" in val:
                console.print(f"  · {len(val['sources'])} new sources")
            elif node == "critic" and "critic_verdict" in val:
                v = val["critic_verdict"]
                if v.ready:
                    console.print("  · ready")
                else:
                    console.print(f"  · gaps: {v.gaps}")

    final = graph.invoke(initial, config=cfg)
    write_local_trace(final, run_id=run_id)

    console.print()
    console.print(Markdown(final.get("answer", "(no answer)")))


@app.command()
def serve(port: int = 8000):
    """Run the SSE HTTP server. Requires the [ui] extra."""
    try:
        import uvicorn
        from .server import build_app
    except ImportError as e:
        raise typer.BadParameter(
            "serve requires the [ui] extra: pip install '.[ui]'"
        ) from e
    uvicorn.run(build_app(), host="0.0.0.0", port=port)


if __name__ == "__main__":
    app()
