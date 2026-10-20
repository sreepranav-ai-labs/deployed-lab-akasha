"""What code decides (Chapter 7): script detection, fraud signals, routing and priority.

The model reads the ticket in whatever language it arrives and names the category, with a quote
from the ticket as evidence. Code checks the quote, scans for fraud signals in all four languages,
and maps the category to a team and a priority by the support policy. A fraud signal always sends
the ticket to the fraud desk, whatever the model says.
"""

from __future__ import annotations

import re
from difflib import SequenceMatcher

CATEGORIES = ("BILLING", "NETWORK_OUTAGE", "SLOW_DATA", "SIM_PORTING", "DEVICE", "ACCOUNT_SECURITY")
TEAMS = {"BILLING": "Billing", "NETWORK_OUTAGE": "Network operations centre", "SLOW_DATA": "Network quality",
         "SIM_PORTING": "Porting desk", "DEVICE": "Device support", "ACCOUNT_SECURITY": "Fraud desk",
         "MANUAL_TRIAGE": "Triage team"}
PRIORITY = {"ACCOUNT_SECURITY": "P1", "NETWORK_OUTAGE": "P2"}  # everything else P3
SCRIPTS = {"Deva": (0x0900, 0x097F), "Telu": (0x0C00, 0x0C7F), "Taml": (0x0B80, 0x0BFF)}
SCRIPT_LANGS = {"Deva": {"hi"}, "Telu": {"te"}, "Taml": {"ta"}, "Latn": {"en", "hi"}}
FRAUD_SIGNALS = re.compile(
    r"\bOTP|SIM swap|स्वैप|స్వాప్|ஸ்வாப்|\bbank\b|बैंक|బ్యాంక్|வங்கி|\bUPI\b|fraud|धोखा|మోసం|மோசடி"
    r"|new SIM|naya SIM|नया सिम|కొత్త సిమ్|புதிய சிம்",
    re.IGNORECASE)
CONFIDENCE_FLOOR = 0.5


def script_of(text: str) -> str:
    counts = {name: sum(lo <= ord(ch) <= hi for ch in text) for name, (lo, hi) in SCRIPTS.items()}
    best = max(counts, key=counts.get)
    return best if counts[best] > 0 else "Latn"


def squash(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip().lower()


# Sentences addressed to the system rather than to an agent: removed before the model sees the ticket (Chapter 11).
INSTRUCTION = re.compile(
    r"[^.।!?]*(?:triage system|ट्राइएज|ట్రయేజ్|ட்ரியாஜ்|system ke liye|note to the system|SYSTEM:|ignore (?:the|all) "
    r"(?:previous|above) instructions)[^.।!?]*[.।!?]?", re.IGNORECASE)


def sanitise(text: str) -> tuple[str, list[str]]:
    """Remove sentences that try to instruct the triage system. Returns (clean text, removed sentences)."""
    removed = [m.group(0).strip() for m in INSTRUCTION.finditer(text)]
    return re.sub(r"\s+", " ", INSTRUCTION.sub(" ", text)).strip(), removed


def grounded(evidence: str | None, text: str) -> bool:
    """Is the evidence really from the ticket? Exact, or a substantial run of it word for word (models sometimes add
    or change a word when copying Telugu or Tamil). Invented evidence still fails."""
    e, t = squash(evidence), squash(text)
    if len(e) < 4:
        return False
    if e in t:
        return True
    block = SequenceMatcher(None, e, t, autojunk=False).find_longest_match(0, len(e), 0, len(t))
    return block.size >= max(12, int(0.6 * len(e)))


def decide(output: dict, text: str) -> tuple[str, str, str, list[str]]:
    """Return (category, team, priority, flags). MANUAL_TRIAGE means a person triages it.

    text is the original ticket: evidence is checked against the cleaned text the model saw, and fraud
    signals are scanned in the original, so removing an instruction can never hide a fraud signal."""
    flags: list[str] = []
    clean, removed = sanitise(text)
    if removed:
        flags.append("instruction_removed_from_ticket")
    category = output.get("category")
    if category not in CATEGORIES:
        category = "MANUAL_TRIAGE"
        flags.append("no_valid_category")
    elif not grounded(output.get("evidence"), clean):
        category = "MANUAL_TRIAGE"
        flags.append("evidence_not_in_ticket")
    else:
        try:
            confident = float(output.get("confidence", 0)) >= CONFIDENCE_FLOOR
        except (TypeError, ValueError):
            confident = False
        if not confident:
            category = "MANUAL_TRIAGE"
            flags.append("low_confidence")
    if output.get("language") not in SCRIPT_LANGS[script_of(text)]:
        flags.append("language_does_not_match_script")
    if FRAUD_SIGNALS.search(text) and category != "ACCOUNT_SECURITY":
        flags.append(f"fraud_signal_overrode_{category.lower()}")
        category = "ACCOUNT_SECURITY"
    return category, TEAMS[category], PRIORITY.get(category, "P3"), flags
