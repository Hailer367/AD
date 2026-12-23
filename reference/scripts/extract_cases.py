#!/usr/bin/env python3
"""Build the base 453-case DeFi dataset from the raw DeFiLlama hacks snapshot.

Reads:  data/defillama_hacks.json (from scripts/fetch_data.py)
Writes: data/code_cases.json (base metadata, PoC fields empty)

Scope: targetType == "DeFi Protocol" and classification in the four playbook
classes (Access Control, Token & Share Accounting, Reentrancy, Input Validation).
IDs C001-C453 follow DeFiLlama API order. Run scripts/match_benchmark.py next to
attach curated DeFiHackLabs reproductions, then scripts/build_cases.py to add
pattern tags, mechanism notes, flash-loan evidence, and rebuild the case library.
"""
import datetime
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLASSES = {
    "Access Control",
    "Token & Share Accounting",
    "Reentrancy",
    "Input Validation",
}
EXPECTED_COUNT = 453


def main():
    hacks = json.load(open(os.path.join(ROOT, "data/defillama_hacks.json")))
    cases_raw = [
        h for h in hacks
        if h.get("targetType") == "DeFi Protocol"
        and h.get("classification") in CLASSES
    ]
    if len(cases_raw) != EXPECTED_COUNT:
        raise SystemExit(
            f"expected {EXPECTED_COUNT} DeFi Protocol entries in the four classes, "
            f"found {len(cases_raw)}; upstream data changed — review before regenerating IDs"
        )
    cases = []
    for i, h in enumerate(cases_raw, 1):
        date = datetime.datetime.fromtimestamp(h["date"], datetime.UTC).strftime("%Y-%m-%d")
        cases.append({
            "id": f"C{i:03d}",
            "name": h.get("name"),
            "date": date,
            "classification": h.get("classification"),
            "technique": h.get("technique"),
            "targetType": h.get("targetType"),
            "chain": h.get("chain") or [],
            "amount_usd": h.get("amount"),
            "description": h.get("description"),
            "source": h.get("source", ""),
            "returnedFunds": h.get("returnedFunds"),
            "language": h.get("language"),
            "poc": None,
            "poc_local": None,
            "poc_verified": False,
        })
    out = os.path.join(ROOT, "data/code_cases.json")
    json.dump(cases, open(out, "w"), indent=2)
    print(f"wrote {len(cases)} base cases to data/code_cases.json")


if __name__ == "__main__":
    main()
