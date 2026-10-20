"""A keyword baseline that stands in for a model (used in tests and CI).

It reads English and romanised Hindi by keywords. It cannot read Devanagari, Telugu or Tamil at
all, so those tickets go to manual triage: safe, and a clear picture of who the baseline leaves out.
"""

from __future__ import annotations

import json
import re

from .checks import script_of

KEYWORDS = [("ACCOUNT_SECURITY", ("otp", "sim swap", "new sim")), ("SIM_PORTING", ("port", "upc")),
            ("BILLING", ("bill", "charge", "refund")), ("SLOW_DATA", ("slow", "buffer", "mbps")),
            ("DEVICE", ("router", "volte", "phone")), ("NETWORK_OUTAGE", ("signal", "network", "outage", "call"))]


def classify(text: str) -> dict:
    if script_of(text) != "Latn":
        return {"language": None, "category": None, "evidence": None, "confidence": 0, "summary_en": ""}
    lowered = text.lower()
    for cat, words in KEYWORDS:
        for w in words:
            m = re.search(re.escape(w), lowered)
            if m:
                return {"language": "en", "category": cat, "evidence": text[m.start():m.start() + len(w) + 8],
                        "confidence": 0.9, "summary_en": f"Keyword '{w}' found."}
    return {"language": "en", "category": None, "evidence": None, "confidence": 0, "summary_en": ""}


def mock_model(messages: list[dict]) -> str:
    return json.dumps(classify(messages[-1]["content"].split("Ticket:\n", 1)[1]))

