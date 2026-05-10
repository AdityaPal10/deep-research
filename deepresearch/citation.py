from __future__ import annotations

import re

from .state import Source


_CITE = re.compile(r"\[(\d+)\]")


def enforce_citations(answer: str, sources: list[Source]) -> str:
    """Post-process the writer's output:

    - any [n] that doesn't map to a real source id is stripped (warning logged)
    - any sentence with no [n] is suffixed with a soft warning marker the
      downstream renderer can highlight

    This is more lenient than the strict "drop unsupported sentences" version
    I tried first. Strict dropping made the answers feel hostile when the
    writer just forgot a cite.
    """
    valid_ids = {s.id for s in sources}

    def _replace(m: re.Match) -> str:
        n = int(m.group(1))
        return m.group(0) if n in valid_ids else ""

    cleaned = _CITE.sub(_replace, answer)

    # softmark sentences with no citation
    out_lines: list[str] = []
    for line in cleaned.split("\n"):
        if line.strip() and not _CITE.search(line) and not line.startswith("---") and not line.startswith("["):
            # only mark prose, not headings / reference lines
            if not line.endswith(":") and not line.startswith("#"):
                line = line + "  _(uncited)_"
        out_lines.append(line)
    return "\n".join(out_lines)
