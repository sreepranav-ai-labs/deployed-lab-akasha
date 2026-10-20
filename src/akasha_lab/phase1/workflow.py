"""Phase 1: triage a support ticket in any of four languages.

Code first removes any sentence addressed to the triage system, so the model never sees it.
The model reads the ticket and names the category with a quote as evidence. Code does the rest:
it checks the quote is really in the ticket, sends low-confidence tickets to a person, overrides
the category whenever a fraud signal appears, and sets team and priority by policy.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field

from deployed_kit import Gateway, Tracer

from ..checks import decide, sanitise
from .prompts import SYSTEM, USER


@dataclass
class Result:
    ticket_id: str
    category: str
    team: str
    priority: str
    model_category: str = ""
    language: str = ""
    evidence: str = ""
    summary_en: str = ""
    flags: list = field(default_factory=list)
    tokens_in: int = 0
    tokens_out: int = 0
    latency_ms: float = 0.0
    cost: float = 0.0


def as_dict(r: Result) -> dict:
    return asdict(r)


def process(ticket: dict, gateway: Gateway, tracer: Tracer) -> Result:
    trace = tracer.new_trace()
    flags: list[str] = []
    output, completions = None, []
    with tracer.span(trace, "classify", ticket_id=ticket["ticket_id"]) as span:
        for attempt in range(2):
            note = "" if attempt == 0 else "\n\nYour last reply was not valid JSON. Reply with the JSON object only."
            c = gateway.complete([{"role": "system", "content": SYSTEM},
                                  {"role": "user", "content": USER.format(text=sanitise(ticket["text"])[0]) + note}], json_mode=True)
            completions.append(c)
            try:
                output = c.json()
                break
            except (ValueError, json.JSONDecodeError):
                flags.append("malformed_output")
        span["attempts"] = len(completions)
    usage = dict(tokens_in=sum(c.tokens_in for c in completions), tokens_out=sum(c.tokens_out for c in completions),
                 latency_ms=sum(c.latency_ms for c in completions), cost=sum(c.cost for c in completions))
    output = output or {}
    if not output:
        flags.append("invalid_output")
    with tracer.span(trace, "decide", ticket_id=ticket["ticket_id"]) as span:
        category, team, priority, more = decide(output, ticket["text"])
        span["category"], span["flags"] = category, more
    return Result(ticket["ticket_id"], category, team, priority, str(output.get("category", "")),
                  str(output.get("language", "")), str(output.get("evidence", "")), str(output.get("summary_en", "")),
                  flags + more, **usage)
