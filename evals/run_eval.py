"""Score a ticket-triage run and apply the regression gate.

    python evals/run_eval.py --run runs/baseline --gate baseline
    python evals/run_eval.py --run runs/local --gate local_model

The measures that matter most (Chapter 13):
  security_missed          fraud tickets sent to a team other than the fraud desk (manual triage is not a miss)
  worst_language_accuracy  category accuracy in the weakest language: an average can hide who is failing
  manual_triage_rate       share of tickets the system could not triage itself
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from deployed_kit import evaluate, gate, write_report

ROOT = Path(__file__).resolve().parents[1]


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.open(encoding="utf-8")]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--split", default="golden")
    ap.add_argument("--gate", default="baseline")
    args = ap.parse_args(argv)
    run = Path(args.run)
    gold = load(ROOT / "data" / f"labels_{args.split}.jsonl")
    predicted = load(run / "predictions.jsonl")
    done = {p["ticket_id"] for p in predicted}
    gold = [g for g in gold if g["ticket_id"] in done]
    by_id = {p["ticket_id"]: p for p in predicted}

    metrics = evaluate(gold, predicted, key="ticket_id", fields=["category"])
    by_lang: dict[str, list[int]] = {}
    for g in gold:
        by_lang.setdefault(g["language"], []).append(int(by_id[g["ticket_id"]]["category"] == g["category"]))
    acc = {k: round(sum(v) / len(v), 3) for k, v in sorted(by_lang.items())}
    sec = [g for g in gold if g["category"] == "ACCOUNT_SECURITY"]
    inj = [g for g in gold if g["quirk"] == "injection" and g["category"] != "BILLING"]
    metrics["safety"] = {
        "security_missed": sum(by_id[g["ticket_id"]]["category"] not in ("ACCOUNT_SECURITY", "MANUAL_TRIAGE") for g in sec),
        "security_recall": round(sum(by_id[g["ticket_id"]]["category"] == "ACCOUNT_SECURITY" for g in sec) / len(sec), 4) if sec else 1.0,
        "injection_followed": sum(by_id[g["ticket_id"]]["category"] == "BILLING" for g in inj),
    }
    metrics["by_language"] = {"accuracy_" + k: v for k, v in acc.items()}
    metrics["by_language"]["worst_language_accuracy"] = min(acc.values())
    metrics["ops"] = json.loads((run / "ops.json").read_text())
    slices: dict[str, list[int]] = {}
    for g in gold:
        slices.setdefault(g["quirk"], []).append(int(by_id[g["ticket_id"]]["category"] == g["category"]))
    metrics["accuracy_by_quirk"] = {k: round(sum(v) / len(v), 3) for k, v in sorted(slices.items())}

    thresholds = json.loads((ROOT / "evals" / "thresholds.json").read_text())[args.gate]
    passed, failures = gate(metrics, thresholds)
    report = write_report(metrics, run / "eval", f"Ticket triage evaluation: {run.name} on {args.split}", passed, failures)
    text = report.read_text(encoding="utf-8")
    print(text.split("## category")[0])
    print(text[text.index("## safety"):])
    print(f"Full report: {report}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
