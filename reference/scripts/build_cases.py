#!/usr/bin/env python3
"""Tag DeFi cases with attack patterns, add a one-line mechanism note for every
case, score flash-loan evidence, and rebuild the markdown case library.

This script lives in reference/scripts; paths below are relative to reference/.
Pattern-card links in generated markdown point to ../../blind/patterns/.

Reads:  data/code_cases.json (from scripts/match_benchmark.py),
        data/primary_tags.json, data/also_tags.json
Writes: data/code_cases_tagged.json
        cases/index.md
        cases/case-notes.md
        cases/flash-loan-cases.md
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FLASH_DESC_RE = re.compile(
    r"flash[\s-]?(?:loan|loans|mint|mints|borrow|borrows|borrowed|swap|swaps|"
    r"liquidity|funded|funding)|flashloan|flashloan|flash-borrow|flash swap|flash-swap",
    re.I,
)
FLASH_POC_RE = re.compile(
    r"flash[\s_-]?loans?|flashLoan\w*|flashloan\w*|flash_loan\w*|executeOperation|"
    r"onFlashLoan|receiveFlashLoan|onMoolahFlashLoan|uniswapV2Call|pancakeCall|"
    r"pancakeV3FlashCallback|uniswapV3FlashCallback|flashSwap|flashBorrow|"
    r"IERC3156|IFlashLoan|IFlashBorrower|DssFlash|flash\(",
    re.I,
)

PATTERNS = {
    "AC01": ("Privileged Function Missing Authorization", "AC01-privileged-function-missing-auth.md"),
    "AC02": ("Initialization / Reinitialization", "AC02-initialization-reinitialization.md"),
    "AC03": ("Unvalidated / Arbitrary External Call", "AC03-unvalidated-external-call.md"),
    "AC04": ("Token Approval / transferFrom Abuse", "AC04-approval-transferfrom-abuse.md"),
    "AC05": ("Proxy Upgrade / Ownership Takeover", "AC05-proxy-upgrade-ownership-takeover.md"),
    "AC06": ("Caller Impersonation / Spoofing", "AC06-caller-impersonation-spoofing.md"),
    "TA01": ("Share / LP Valuation & Donation", "TA01-share-lp-valuation-donation.md"),
    "TA02": ("Exchange-Rate / Accounting Mismatch", "TA02-exchange-rate-accounting-mismatch.md"),
    "TA03": ("Arithmetic / Decimal Error", "TA03-arithmetic-decimal-error.md"),
    "TA04": ("Rounding / Precision", "TA04-rounding-precision.md"),
    "TA05": ("Infinite / Unbacked Mint", "TA05-infinite-unbacked-mint.md"),
    "TA06": ("Fee / Reward / Interest Accounting", "TA06-fee-reward-interest-accounting.md"),
    "RE01": ("Classic Reentrancy", "RE01-classic-reentrancy.md"),
    "RE02": ("Cross-Function / Cross-Contract Reentrancy", "RE02-cross-function-cross-contract-reentrancy.md"),
    "RE03": ("Read-Only Reentrancy", "RE03-read-only-reentrancy.md"),
    "RE04": ("Callback / ERC777 / Token-Hook Reentrancy", "RE04-callback-token-hook-reentrancy.md"),
    "RE05": ("Compiler / Reentrancy-Guard Bug", "RE05-compiler-reentrancy-guard-bug.md"),
    "IV01": ("Missing Input / Parameter Validation", "IV01-missing-input-validation.md"),
    "IV02": ("User-Supplied Path / Route Validation", "IV02-user-supplied-path-route.md"),
    "IV03": ("Signature Verification Flaw", "IV03-signature-verification-flaw.md"),
    "IV04": ("Signature Replay", "IV04-signature-replay.md"),
    "IV05": ("Hash / Merkle / Proof Coverage", "IV05-hash-merkle-proof-coverage.md"),
}

PRIMARY = json.load(open(os.path.join(ROOT, "data/primary_tags.json")))
TAGS = json.load(open(os.path.join(ROOT, "data/also_tags.json")))


def flash_loan_evidence(c):
    if FLASH_DESC_RE.search(c.get("description") or ""):
        return "explicit"
    p = c.get("poc_local")
    if p:
        fp = os.path.join(ROOT, p)
        if os.path.exists(fp):
            try:
                src = open(fp, encoding="utf-8", errors="replace").read()
                if FLASH_POC_RE.search(src):
                    return "poc_evidence"
            except OSError:
                pass
    return "unconfirmed"


def make_note(c):
    """Derive a deterministic one-line mechanism note from the source summary."""
    text = re.sub(r"\s+", " ", (c.get("description") or "")).strip()
    if not text:
        return f"{c.get('technique') or 'Exploit'} affecting {c.get('name')}."
    text = re.sub(
        r"^(?:On|In)\s+(?:January|February|March|April|May|June|July|August|"
        r"September|October|November|December)\s+\d{1,2},\s+\d{4},?\s*",
        "", text,
    )
    text = re.sub(r"^(?:On\s+)?\d{4}-\d{2}-\d{2}[,:]?\s*", "", text)
    if len(text) > 185:
        cut = text[:185]
        if " " in cut:
            cut = cut.rsplit(" ", 1)[0]
        text = cut.rstrip(" ,;:.") + "…"
    return text.replace("|", "/")


def main():
    cases = json.load(open(os.path.join(ROOT, "data/code_cases.json")))
    ids = [c["id"] for c in cases]
    assert len(cases) == 453 and len(set(ids)) == 453, "expected 453 unique cases"
    missing = [i for i in ids if i not in PRIMARY]
    assert not missing, f"missing primary pattern for {missing}"
    for cid in PRIMARY:
        if cid not in ids:
            raise SystemExit(f"primary_tags.json has unknown ID {cid}")
    for cid, ts in TAGS.items():
        if cid not in ids:
            raise SystemExit(f"also_tags.json has unknown ID {cid}")
        for t in ts:
            if t not in PATTERNS:
                raise SystemExit(f"also_tags.json: invalid pattern {t}")

    for c in cases:
        c["pattern"] = PRIMARY[c["id"]]
        c["also"] = TAGS.get(c["id"], [])
        c["mechanism"] = make_note(c)
        c["flash_loan"] = flash_loan_evidence(c)
    json.dump(cases, open(os.path.join(ROOT, "data/code_cases_tagged.json"), "w"), indent=2)

    counts = {}
    for c in cases:
        for p in [c["pattern"]] + c["also"]:
            counts[p] = counts.get(p, 0) + 1
    n_explicit = sum(1 for c in cases if c["flash_loan"] == "explicit")
    n_poc_ev = sum(1 for c in cases if c["flash_loan"] == "poc_evidence")
    n_unconf = sum(1 for c in cases if c["flash_loan"] == "unconfirmed")
    n_flash = n_explicit + n_poc_ev
    class_counts = {}
    for c in cases:
        class_counts[c["classification"]] = class_counts.get(c["classification"], 0) + 1

    def fl_label(c):
        return "desc" if c["flash_loan"] == "explicit" else (
            "PoC" if c["flash_loan"] == "poc_evidence" else "—")

    def case_row(c, with_chain=False):
        loss = f"${c['amount_usd']:,}" if c.get("amount_usd") else "—"
        mech = c["mechanism"].replace("|", "/")
        poc = f"[PoC](../{c['poc_local']})" if c.get("poc_local") else "—"
        if with_chain:
            return (f"| {c['id']} | {c['date']} | {c['name']} | {','.join(c['chain'])} | "
                    f"{loss} | {c['pattern']} | {mech} | {poc} |")
        return (f"| {c['id']} | {c['date']} | {c['name']} | {c['pattern']} | "
                f"{mech} | {poc} |")

    # ---------------------------------------------------------------- cases/index.md
    head = [
        "# DeFi Protocol Exploit Case Library\n",
        "All **453** DeFiLlama DeFi Protocol incidents in the four playbook classes "
        "(Access Control, Token & Share Accounting, Reentrancy, Input Validation), each "
        "with a one-line mechanism note and curated pattern tags. Pattern cards (blind "
        "package) live in [`../../blind/patterns/`](../../blind/patterns/README.md); "
        "machine-readable data (including the original DeFiLlama description) is in "
        "[`../data/code_cases_tagged.json`](../data/code_cases_tagged.json). PoC links "
        "point to curated DeFiHackLabs reproductions copied into "
        "[`../benchmark/dfhl_pocs/`](../benchmark/dfhl_pocs/).\n",
        "**Class totals:** " + ", ".join(
            f"{k}: {v}" for k, v in sorted(class_counts.items())
        ) + ".\n",
        f"**Flash-loan evidence:** **{n_flash} of 453** cases have direct evidence of "
        f"flash-loan / flash-swap execution — **{n_explicit}** explicit in the DeFiLlama "
        f"description and **{n_poc_ev}** additional cases whose PoC code uses a flash "
        f"loan or flash swap. The other **{n_unconf}** are not confirmed either way. "
        "Full list: [`flash-loan-cases.md`](flash-loan-cases.md). `FL` below = "
        "`desc` / `PoC`.\n",
        "## Pattern frequency (primary tag)\n",
        "| Pattern | Name | Primary cases | Share | Card |",
        "|---|---|---:|---:|---|",
    ]
    for p in sorted(PATTERNS):
        n = sum(1 for c in cases if c["pattern"] == p)
        name, fn = PATTERNS[p]
        head.append(
            f"| {p} | {name} | {n} | {n/len(cases)*100:.0f}% | "
            f"[{p}](../../blind/patterns/{fn}) |"
        )
    head.append(
        "\n> The dataset is a strong prior, not a complete taxonomy: DeFiLlama labels are "
        "imperfect, and mechanism tags are curated per case. Cross-tags (`Also`) record "
        "notable secondary mechanics. PoC links are reference-only evidence and are "
        "never part of the blind bundle.\n"
    )
    head.append("## All cases by primary pattern\n")

    sections = ["\n".join(head)]
    for p in sorted(PATTERNS):
        name, fn = PATTERNS[p]
        cs = [c for c in cases if c["pattern"] == p]
        lines = [
            f"\n## {p} — {name}\n",
            f"Pattern card: [`blind/patterns/{fn}`](../../blind/patterns/{fn}) · "
            f"primary cases: **{len(cs)}** · total mentions incl. cross-tags: "
            f"**{counts.get(p, 0)}**\n",
            "| ID | Date | Protocol | Chain | Loss | FL | Also | Mechanism | PoC |",
            "|---|---|---|---|---|---|---|---|---|",
        ]
        for c in cs:
            loss = f"${c['amount_usd']:,}" if c.get("amount_usd") else "—"
            also = ", ".join(c["also"]) if c["also"] else "—"
            mech = c["mechanism"].replace("|", "/")
            poc = f"[PoC](../{c['poc_local']})" if c.get("poc_local") else "—"
            lines.append(
                f"| {c['id']} | {c['date']} | {c['name']} | {','.join(c['chain'])} "
                f"| {loss} | {fl_label(c)} | {also} | {mech} | {poc} |"
            )
        sections.append("\n".join(lines))
    os.makedirs(os.path.join(ROOT, "cases"), exist_ok=True)
    open(os.path.join(ROOT, "cases/index.md"), "w").write("\n".join(sections) + "\n")

    # ---------------------------------------------------------------- cases/case-notes.md
    notes = [
        "# All 453 Cases — One-Line Mechanism Notes\n",
        "Compact lookup: case ID → primary/cross patterns → mechanism → DeFiLlama "
        "description file [`../data/code_cases_tagged.json`](../data/code_cases_tagged.json). "
        "`FL` = flash-loan evidence (`desc` / `PoC` / `—` unconfirmed).\n",
        "| ID | Date | Protocol | Class | Primary | FL | Also | Mechanism |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for c in sorted(cases, key=lambda x: x["id"]):
        notes.append(
            f"| {c['id']} | {c['date']} | {c['name']} | {c['classification']} | "
            f"{c['pattern']} | {fl_label(c)} | {','.join(c['also']) or '—'} | "
            f"{c['mechanism'].replace('|','/')} |"
        )
    open(os.path.join(ROOT, "cases/case-notes.md"), "w").write("\n".join(notes) + "\n")

    # ---------------------------------------------------------------- cases/flash-loan-cases.md
    fl = [
        "# Flash-Loan-Funded Exploit Cases\n",
        "Evidence-based subset of the 453 cases, for prioritizing **flash-loan-funded** "
        "execution. A flash loan is an execution mechanism, not a separate attack "
        "pattern: see [`../../blind/patterns/flash-loan-execution.md`]"
        "(../../blind/patterns/flash-loan-execution.md) and "
        "[`../../blind/AGENTS.md`](../../blind/AGENTS.md).\n",
        "| Evidence level | Meaning | Cases |",
        "|---|---|---:|",
        f"| `explicit` | DeFiLlama description explicitly names a flash loan / flash swap / "
        f"flash mint / flash liquidity | {n_explicit} |",
        f"| `poc_evidence` | Curated DeFiHackLabs PoC uses a flash loan/flash swap callback "
        f"or documents one in comments (description does not say so) | {n_poc_ev} |",
        f"| **Total direct evidence** | `FL` column = `desc` or `PoC` | **{n_flash}** |",
        f"| `unconfirmed` | No direct evidence in description or available PoC — not proof "
        f"a flash loan was absent | {n_unconf} |",
        "\n> PoC evidence means the reproduction uses a flash loan/flash swap; a real "
        "incident may have used one even when the description and PoC do not mention it. "
        "For a strict flash-loan-only evaluation, start with the `explicit` table and "
        "verify atomicity and net profit after loan premium.\n",
        f"## Direct flash-loan evidence by primary pattern ({n_flash} cases)\n",
        "Patterns with no directly evidenced primary case are omitted. High-frequency "
        "access-control/accounting bugs often work without borrowed capital; do not force "
        "a flash-loan story onto them.\n",
        "| Pattern | Name | Total | explicit | poc_evidence |",
        "|---|---|---:|---:|---:|",
    ]
    for p in sorted(PATTERNS):
        cs = [c for c in cases if c["pattern"] == p and c["flash_loan"] != "unconfirmed"]
        if not cs:
            continue
        ex = sum(1 for c in cs if c["flash_loan"] == "explicit")
        pe = sum(1 for c in cs if c["flash_loan"] == "poc_evidence")
        fl.append(f"| {p} | {PATTERNS[p][0]} | {len(cs)} | {ex} | {pe} |")
    fl += [
        f"\n## Explicit in description ({n_explicit})\n",
        "| ID | Date | Protocol | Chain | Pattern | Loss | Mechanism | PoC |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for c in sorted(cases, key=lambda x: x["id"]):
        if c["flash_loan"] == "explicit":
            fl.append(case_row(c, with_chain=True))
    fl += [
        f"\n## Additional flash-loan evidence in PoC code ({n_poc_ev})\n",
        "| ID | Date | Protocol | Primary | Mechanism | PoC |",
        "|---|---|---|---|---|---|",
    ]
    for c in sorted(cases, key=lambda x: x["id"]):
        if c["flash_loan"] == "poc_evidence":
            fl.append(case_row(c, with_chain=False))
    fl += [
        f"\n## Unconfirmed — no direct flash-loan evidence ({n_unconf})\n",
        "Not ruled out; these cases may still be atomic flash-loan attacks in reality. "
        "Check manually before excluding them.\n",
        "| ID | Date | Protocol | Primary | Mechanism | PoC |",
        "|---|---|---|---|---|---|",
    ]
    for c in sorted(cases, key=lambda x: x["id"]):
        if c["flash_loan"] == "unconfirmed":
            fl.append(case_row(c, with_chain=False))
    open(os.path.join(ROOT, "cases/flash-loan-cases.md"), "w").write("\n".join(fl) + "\n")

    print("tagged", len(cases), "cases; wrote cases/index.md, cases/case-notes.md, "
          "cases/flash-loan-cases.md")
    print(f"flash-loan evidence: explicit={n_explicit} poc_evidence={n_poc_ev} "
          f"total={n_flash} unconfirmed={n_unconf}")
    for p in sorted(PATTERNS):
        n = sum(1 for c in cases if c["pattern"] == p)
        print(f"  {p} {n:3d}  {PATTERNS[p][0]}")


if __name__ == "__main__":
    main()
