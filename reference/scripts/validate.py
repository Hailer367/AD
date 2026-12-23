#!/usr/bin/env python3
"""Validate the DeFi audit knowledge base for completeness and consistency.

Checks:
  * all 453 DeFiLlama DeFi-protocol cases exist exactly once (C001-C453), in both
    code_cases.json and code_cases_tagged.json, with raw DeFiLlama field parity
  * every case has date/name/description, a valid primary pattern, non-empty
    mechanism note, and valid cross-tags
  * all 22 pattern cards exist in ../blind/patterns and contain substantive content,
    along with the flash-loan execution lens and live protocol-discovery guide
  * cases/index.md, cases/case-notes.md and cases/flash-loan-cases.md cover all 453
    IDs and mechanism notes
  * every local markdown link resolves
  * blind audit package (../blind/AGENTS.md + ../blind/patterns/) is free of case IDs,
    historical names/aliases, addresses/tx hashes, dollar loss figures, non-blind path
    references, and links that escape the bundle
  * benchmark manifest is curated, unique, matches CURATED, each local PoC exists,
    every case has chain + fork_block/fork_tx, and recorded execution results match
    the manifest and summary counts

Usage: python3 scripts/validate.py
Exit code 0 = pass (warnings allowed), 1 = errors.
"""
import datetime
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLIND_ROOT = os.path.join(os.path.dirname(ROOT), "blind")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from build_cases import PATTERNS, PRIMARY, TAGS, flash_loan_evidence  # noqa: E402
from match_benchmark import CURATED  # noqa: E402
from blind_package import list_blind_files, validate_blind_package  # noqa: E402

CLASSES = {
    "Access Control",
    "Token & Share Accounting",
    "Reentrancy",
    "Input Validation",
}
EXPECTED_COUNT = 453

errors = []
warnings = []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def load(rel):
    p = os.path.join(ROOT, rel)
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        err(f"missing file: {rel}")
        return ""


def load_blind(rel):
    p = os.path.join(BLIND_ROOT, rel)
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        err(f"missing blind file: {rel}")
        return ""


def main():
    raw = json.loads(load("data/code_cases.json") or "[]")
    tagged = json.loads(load("data/code_cases_tagged.json") or "[]")
    manifest = json.loads(load("benchmark/manifest.json") or "[]")
    tree = json.loads(load("data/dfhl_tree.json") or "{}")
    hacks = json.loads(load("data/defillama_hacks.json") or "[]")

    expected_ids = [f"C{i:03d}" for i in range(1, EXPECTED_COUNT + 1)]

    # ---------------------------------------------------------- DeFiLlama source parity
    source_raw = [
        h for h in hacks
        if h.get("targetType") == "DeFi Protocol"
        and h.get("classification") in CLASSES
    ]
    if len(source_raw) != EXPECTED_COUNT:
        err(f"defillama_hacks.json: {len(source_raw)} DeFi Protocol entries in the "
            f"four classes, expected {EXPECTED_COUNT}")
    if len(raw) == len(source_raw):
        for c, h in zip(raw, source_raw):
            ts = h.get("date")
            if ts is not None:
                ds = datetime.datetime.fromtimestamp(ts, datetime.UTC).strftime("%Y-%m-%d")
                if c.get("date") != ds:
                    err(f"{c.get('id')}: date {c.get('date')} != DeFiLlama {ds}")
            if c.get("name") != h.get("name"):
                err(f"{c.get('id')}: name {c.get('name')!r} != DeFiLlama {h.get('name')!r}")
            if c.get("amount_usd") != h.get("amount"):
                err(f"{c.get('id')}: amount_usd != DeFiLlama amount")
            if c.get("description") != h.get("description"):
                err(f"{c.get('id')}: description != DeFiLlama source")
            if c.get("classification") != h.get("classification"):
                err(f"{c.get('id')}: classification != DeFiLlama source")
            if c.get("targetType") != "DeFi Protocol":
                err(f"{c.get('id')}: targetType {c.get('targetType')!r} != DeFi Protocol")
    elif raw:
        err(f"code_cases.json: {len(raw)} cases vs {len(source_raw)} DeFiLlama source rows")

    # ---------------------------------------------------------- case datasets
    for label, cases in (("raw", raw), ("tagged", tagged)):
        ids = [c.get("id") for c in cases]
        if len(ids) != EXPECTED_COUNT:
            err(f"{label}: expected {EXPECTED_COUNT} cases, found {len(ids)}")
        if sorted(ids) != expected_ids:
            err(f"{label}: IDs are not exactly C001-C453 "
                f"(diff={sorted(set(expected_ids) - set(ids))[:5]})")
        if len(set(ids)) != len(ids):
            err(f"{label}: duplicate IDs: "
                f"{sorted({i for i in ids if ids.count(i) > 1})[:5]}")

    raw_by = {c["id"]: c for c in raw if "id" in c}
    tagged_by = {c["id"]: c for c in tagged if "id" in c}
    for cid in expected_ids:
        c = tagged_by.get(cid)
        if not c:
            continue
        for k in ("date", "name", "description", "pattern", "mechanism"):
            if not c.get(k):
                err(f"{cid}: missing/empty {k}")
        if c.get("classification") not in CLASSES:
            err(f"{cid}: invalid classification {c.get('classification')!r}")
        if c.get("pattern") not in PATTERNS:
            err(f"{cid}: invalid primary pattern {c.get('pattern')!r}")
        if c.get("pattern") != PRIMARY.get(cid):
            err(f"{cid}: PRIMARY mapping mismatch (tagged={c.get('pattern')} vs "
                f"primary_tags={PRIMARY.get(cid)})")
        for t in c.get("also", []):
            if t not in PATTERNS:
                err(f"{cid}: invalid cross-tag {t!r}")
            if t == c.get("pattern"):
                err(f"{cid}: cross-tag duplicates primary {t}")
        if len(set(c.get("also", []))) != len(c.get("also", [])):
            err(f"{cid}: duplicate cross-tags")
        if cid in raw_by:
            for k in ("date", "name", "description", "amount_usd", "classification"):
                if raw_by[cid].get(k) != c.get(k):
                    err(f"{cid}: raw/tagged mismatch on {k}")
            if raw_by[cid].get("poc") != c.get("poc"):
                err(f"{cid}: raw/tagged PoC mismatch")
            if raw_by[cid].get("poc_local") != c.get("poc_local"):
                err(f"{cid}: raw/tagged local PoC mismatch")
        if c.get("flash_loan") not in ("explicit", "poc_evidence", "unconfirmed"):
            err(f"{cid}: invalid flash_loan tier {c.get('flash_loan')!r}")
        exp_fl = flash_loan_evidence(c)
        if c.get("flash_loan") != exp_fl:
            err(f"{cid}: flash_loan {c.get('flash_loan')!r} != recomputed {exp_fl!r}")

    if len(PRIMARY) != EXPECTED_COUNT:
        err(f"primary_tags.json has {len(PRIMARY)} entries, expected {EXPECTED_COUNT}")
    for cid in PRIMARY:
        if cid not in expected_ids:
            err(f"primary_tags.json has invalid ID {cid}")
        if PRIMARY[cid] not in PATTERNS:
            err(f"primary_tags.json: {cid} invalid pattern {PRIMARY[cid]!r}")
    for cid, tags in TAGS.items():
        if cid not in expected_ids:
            err(f"also_tags.json has invalid ID {cid}")
        for t in tags:
            if t not in PATTERNS:
                err(f"also_tags.json: {cid} invalid pattern {t!r}")
            if t == PRIMARY.get(cid):
                err(f"also_tags.json: {cid} duplicates primary {t}")

    # ---------------------------------------------------------- pattern files
    for pid, (name, fn) in PATTERNS.items():
        rel = f"patterns/{fn}"
        txt = load_blind(rel)
        if not txt.strip():
            err(f"empty pattern card: {rel}")
        elif len(txt) < 1000:
            warn(f"pattern card unusually short: {rel} ({len(txt)} chars)")
        if pid not in txt:
            err(f"{rel} does not mention its own ID {pid}")
        if "**Flash-loan lens:**" not in txt:
            err(f"{rel} missing Flash-loan lens section")
    lens = load_blind("patterns/flash-loan-execution.md")
    if len(lens.strip()) < 1000:
        err("patterns/flash-loan-execution.md missing or too short")
    discovery = load_blind("patterns/protocol-discovery.md")
    if len(discovery.strip()) < 1000:
        err("patterns/protocol-discovery.md missing or too short")
    elif ("api.llama.fi/protocols" not in discovery
          or "DefiLlama" not in discovery or "hacks" not in discovery):
        err("patterns/protocol-discovery.md missing live DefiLlama discovery / "
            "historical-data exclusion instructions")
    if not os.path.exists(os.path.join(BLIND_ROOT, "patterns/README.md")):
        err("missing patterns/README.md")

    counts = {p: 0 for p in PATTERNS}
    for c in tagged:
        if c.get("pattern") in counts:
            counts[c["pattern"]] += 1
    if sum(counts.values()) != EXPECTED_COUNT:
        err(f"primary pattern counts sum to {sum(counts.values())}, "
            f"expected {EXPECTED_COUNT}")

    # ---------------------------------------------------------- markdown coverage
    idx = load("cases/index.md")
    notes = load("cases/case-notes.md")
    flmd = load("cases/flash-loan-cases.md")
    for label, md in (("cases/index.md", idx), ("cases/case-notes.md", notes),
                      ("cases/flash-loan-cases.md", flmd)):
        found = set(re.findall(r"\bC\d{3}\b", md))
        missing = sorted(set(expected_ids) - found)
        if missing:
            err(f"{label}: missing case IDs: {' '.join(missing[:10])}")
        extra = sorted(found - set(expected_ids))
        if extra:
            err(f"{label}: unknown case IDs: {' '.join(extra[:10])}")

    agents = load_blind("AGENTS.md")
    if "Flash-loan lens" not in agents or "flash-loan-execution.md" not in agents:
        err("AGENTS.md missing flash-loan lens or execution-lens reference")
    if "protocol-discovery.md" not in agents:
        err("AGENTS.md missing live protocol-discovery guide reference")

    # each mechanism note should appear in both generated views (pipe-escaped for tables)
    for cid in expected_ids:
        c = tagged_by.get(cid)
        if not c or not c.get("mechanism"):
            continue
        needle = c["mechanism"].replace("|", "/")
        if needle not in idx:
            err(f"cases/index.md: missing mechanism note for {cid}")
        if needle not in notes:
            err(f"cases/case-notes.md: missing mechanism note for {cid}")

    deep = load("cases/deep-dives.md")
    for cid in set(re.findall(r"\bC\d{3}\b", deep)):
        if cid not in expected_ids:
            err(f"cases/deep-dives.md references unknown ID {cid}")
    for pid in re.findall(r"\b(?:AC|TA|RE|IV)\d{2}\b", deep):
        if pid not in PATTERNS:
            err(f"cases/deep-dives.md references unknown pattern {pid}")
    evidence = load("cases/pattern-case-evidence.md")
    for cid in set(re.findall(r"\bC\d{3}\b", evidence)):
        if cid not in expected_ids:
            err(f"cases/pattern-case-evidence.md references unknown ID {cid}")
    for pid in re.findall(r"\b(?:AC|TA|RE|IV)\d{2}\b", evidence):
        if pid not in PATTERNS:
            err(f"cases/pattern-case-evidence.md references unknown pattern {pid}")

    # ---------------------------------------------------------- blind package leakage
    blind_files = list_blind_files(BLIND_ROOT)
    blind_issues = validate_blind_package(BLIND_ROOT, tagged)
    errors.extend(blind_issues)
    blind_status = "pass" if not blind_issues else f"FAIL ({len(blind_issues)})"

    # ---------------------------------------------------------- markdown links
    link_count = 0
    link_re = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in (".git", "dfhl_pocs")]
        for fn in filenames:
            if not fn.endswith(".md"):
                continue
            p = os.path.join(dirpath, fn)
            relp = os.path.relpath(p, ROOT)
            text = open(p, encoding="utf-8", errors="replace").read()
            # strip fenced code blocks so shell examples do not count as links
            text = re.sub(r"```.*?```", "", text, flags=re.S)
            for m in link_re.finditer(text):
                target = m.group(1).strip("<>")
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target = target.split("#", 1)[0]
                if not target:
                    continue
                link_count += 1
                if target.startswith("/"):
                    err(f"{relp}: absolute local link {target}")
                    continue
                resolved = os.path.normpath(os.path.join(dirpath, target))
                if not os.path.exists(resolved):
                    err(f"{relp}: broken link {target}")

    # ---------------------------------------------------------- manifest / PoCs
    upstream = {n["path"] for n in tree.get("tree", [])}
    if len(manifest) != len(CURATED):
        err(f"manifest has {len(manifest)} entries, CURATED has {len(CURATED)}")
    seen = set()
    n_block = n_tx = 0
    manifest_locals = set()
    for m in manifest:
        cid = m.get("case_id")
        if cid in seen:
            err(f"manifest: duplicate case_id {cid}")
        seen.add(cid)
        if cid not in expected_ids:
            err(f"manifest: invalid case_id {cid}")
        if cid not in CURATED:
            err(f"manifest: {cid} not in CURATED")
        elif m.get("poc_path") != CURATED[cid]:
            err(f"manifest: {cid} poc_path {m.get('poc_path')} != CURATED {CURATED[cid]}")
        if m.get("poc_path") not in upstream:
            err(f"manifest: {cid} poc_path missing from dfhl_tree.json: {m.get('poc_path')}")
        exp_patterns = [PRIMARY.get(cid)] + TAGS.get(cid, []) if cid in PRIMARY else []
        if m.get("patterns") != exp_patterns:
            err(f"manifest: {cid} patterns {m.get('patterns')} != {exp_patterns}")
        for p in m.get("patterns", []):
            if p not in PATTERNS:
                err(f"manifest: {cid} invalid pattern {p!r}")
        if m.get("flash_loan") != tagged_by.get(cid, {}).get("flash_loan"):
            err(f"manifest: {cid} flash_loan {m.get('flash_loan')!r} != tagged "
                f"{tagged_by.get(cid, {}).get('flash_loan')!r}")
        if not m.get("chain"):
            err(f"manifest: {cid} has no chain")
        if not m.get("fork_block") and not m.get("fork_tx"):
            err(f"manifest: {cid} has neither fork_block nor fork_tx")
        if m.get("fork_block"):
            n_block += 1
        if m.get("fork_tx"):
            n_tx += 1
        local = m.get("local", "")
        lp = os.path.join(ROOT, local)
        if not local.startswith("benchmark/dfhl_pocs/"):
            err(f"manifest: {cid} bad local path {local}")
        if not os.path.isfile(lp):
            err(f"manifest: {cid} missing PoC file {local}")
        elif os.path.getsize(lp) == 0:
            err(f"manifest: {cid} empty PoC file {local}")
        else:
            manifest_locals.add(local)
            src = open(lp, encoding="utf-8", errors="replace").read()
            if "contract " not in src:
                err(f"manifest: {cid} PoC has no Solidity contract: {local}")
            if not m.get("test_functions"):
                err(f"manifest: {cid} has no parsed test function(s)")
            # date proximity: folder month vs incident month (allow <= 2)
            mm = re.match(r"benchmark/dfhl_pocs/(\d{4})-(\d{2})/", local)
            if mm and m.get("date"):
                ym_case = int(m["date"][:4]) * 12 + int(m["date"][5:7])
                ym_poc = int(mm.group(1)) * 12 + int(mm.group(2))
                diff = abs(ym_case - ym_poc)
                if diff > 2:
                    warn(f"manifest: {cid} date {m['date']} vs PoC folder "
                         f"{mm.group(1)}-{mm.group(2)} diff={diff} months")
            # cross-check tagged data
            t = tagged_by.get(cid, {})
            if t.get("poc") != m.get("poc_path") or t.get("poc_local") != local:
                err(f"manifest: {cid} PoC fields differ from tagged JSON")
        if m.get("fork_block") and not isinstance(m["fork_block"], int):
            err(f"manifest: {cid} fork_block is not an integer")
        if m.get("fork_tx") and not re.fullmatch(r"0x[0-9a-f]{64}", m["fork_tx"]):
            err(f"manifest: {cid} fork_tx is not a 32-byte lowercase hex hash")

    for cid in CURATED:
        if cid not in seen:
            err(f"CURATED case missing from manifest: {cid}")
    # every PoC file present on disk should be referenced by the manifest
    poc_root = os.path.join(ROOT, "benchmark/dfhl_pocs")
    disk = set()
    for dirpath, _, filenames in os.walk(poc_root):
        for fn in filenames:
            if fn.endswith(".sol"):
                disk.add(os.path.relpath(os.path.join(dirpath, fn), ROOT))
    orphans = sorted(disk - manifest_locals)
    if orphans:
        err(f"orphan PoC files not in manifest: {orphans[:5]} "
            f"(+{max(0, len(orphans) - 5)})")
    # tagged cases should only claim verified PoC when present in manifest
    for c in tagged:
        if c.get("poc_verified") and c["id"] not in seen:
            err(f"{c['id']}: marked poc_verified but absent from manifest")
        if c["id"] not in CURATED and c.get("poc_verified"):
            err(f"{c['id']}: marked poc_verified but not in CURATED")

    # ---------------------------------------------------------- benchmark execution results
    exec_rel = "benchmark/execution-results.json"
    exec_line = None
    if not os.path.exists(os.path.join(ROOT, exec_rel)):
        err(f"missing {exec_rel}")
    else:
        try:
            ex = json.loads(load(exec_rel) or "{}")
        except Exception as e:
            err(f"{exec_rel}: invalid JSON: {e}")
            ex = {}
        exec_results = ex.get("results", [])
        exec_summary = ex.get("summary", {})
        manifest_ids = [m.get("case_id") for m in manifest]
        exec_ids = [r.get("case_id") for r in exec_results]
        if len(exec_results) != len(manifest):
            err(f"{exec_rel}: has {len(exec_results)} results, expected {len(manifest)}")
        if sorted(exec_ids) != sorted(manifest_ids):
            missing = sorted(set(manifest_ids) - set(exec_ids))
            extra = sorted(set(exec_ids) - set(manifest_ids))
            err(f"{exec_rel}: case IDs differ from manifest "
                f"(missing={missing[:5]}, extra={extra[:5]})")
        if len(set(exec_ids)) != len(exec_ids):
            err(f"{exec_rel}: duplicate case_id entries")
        count_passed = sum(1 for r in exec_results if r.get("status") == "passed")
        count_failed = sum(1 for r in exec_results if r.get("status") == "failed")
        count_timeout = sum(1 for r in exec_results if r.get("status") == "timeout")
        count_other = len(exec_results) - count_passed - count_failed - count_timeout
        for key, expected in (("total", len(exec_results)), ("passed", count_passed),
                              ("failed", count_failed), ("timeout", count_timeout),
                              ("other", count_other)):
            if exec_summary.get(key) != expected:
                err(f"{exec_rel}: summary.{key}={exec_summary.get(key)!r}, "
                    f"expected {expected}")
        env_info = exec_summary.get("environment", {})
        if not env_info.get("forge"):
            err(f"{exec_rel}: missing Foundry version in summary.environment")
        if not env_info.get("erpc"):
            err(f"{exec_rel}: missing eRPC version in summary.environment")
        known_ids = {k.get("case_id") for k in exec_summary.get("known_issues", [])}
        for r in exec_results:
            cid = r.get("case_id")
            status = r.get("status")
            if status not in ("passed", "failed", "timeout", "no_tests"):
                err(f"{exec_rel}: {cid} has invalid status {status!r}")
            if not r.get("path") or not r.get("chain") or not r.get("name"):
                err(f"{exec_rel}: {cid} missing path/chain/name")
            flags = r.get("harness_flags") or []
            for needed in ("--fork-state-by-number", "--disable-block-gas-limit"):
                if needed not in flags:
                    err(f"{exec_rel}: {cid} harness_flags missing {needed}")
            if "--hardfork" in flags:
                hf = flags[flags.index("--hardfork") + 1] if flags.index(
                    "--hardfork") + 1 < len(flags) else ""
                if hf not in ("cancun", "prague"):
                    err(f"{exec_rel}: {cid} unsupported harness hardfork {hf!r}")
            elif "--fork-state-by-number" in flags:
                err(f"{exec_rel}: {cid} harness_flags missing --hardfork")
            if status == "passed":
                if r.get("tests_failed") != 0 or (r.get("tests_passed") or 0) < 1:
                    err(f"{exec_rel}: {cid} passed status but test counts "
                        f"{r.get('tests_passed')}p/{r.get('tests_failed')}f")
                if cid in known_ids:
                    warn(f"{exec_rel}: known issue {cid} now passes; update known_issues")
            elif cid not in known_ids:
                warn(f"{exec_rel}: {cid} status={status} not listed in known_issues: "
                     f"{str(r.get('reason', ''))[:120]}")
        if len(exec_results) == len(manifest):
            exec_line = (f"execution: {count_passed}/{len(exec_results)} passed, "
                         f"{count_failed} failed, {count_timeout} timeout, "
                         f"{count_other} other")
        else:
            exec_line = None

    # ---------------------------------------------------------- summary
    n_exp = sum(1 for c in tagged if c.get("flash_loan") == "explicit")
    n_poc = sum(1 for c in tagged if c.get("flash_loan") == "poc_evidence")
    n_unc = sum(1 for c in tagged if c.get("flash_loan") == "unconfirmed")
    n_mfl = sum(1 for c in manifest if c.get("flash_loan") != "unconfirmed")
    class_counts = {}
    for c in tagged:
        class_counts[c.get("classification")] = class_counts.get(c.get("classification"), 0) + 1
    print(f"cases: {len(raw)} raw / {len(tagged)} tagged (expected {EXPECTED_COUNT}); "
          f"classes=" + ", ".join(f"{k}={v}" for k, v in sorted(class_counts.items())))
    print("primary counts: " + ", ".join(f"{p}={counts[p]}" for p in sorted(counts)) +
          f" (sum={sum(counts.values())})")
    print(f"flash-loan evidence: {n_exp} explicit + {n_poc} poc_evidence = "
          f"{n_exp + n_poc} direct, {n_unc} unconfirmed; "
          f"benchmark direct={n_mfl}/{len(manifest)}")
    print(f"pattern cards: {len(PATTERNS)} + flash-loan execution lens + discovery guide; "
          f"markdown links checked: {link_count}")
    print(f"blind package: {len(blind_files)} files; leakage checks: {blind_status}")
    print(f"manifest: {len(manifest)} curated PoCs; fork_block={n_block}; "
          f"fork_tx={n_tx}; local .sol files={len(disk)}")
    if exec_line:
        print(exec_line)
    if warnings:
        print(f"warnings: {len(warnings)}")
        for w in warnings:
            print("  WARN:", w)
    if errors:
        print(f"ERRORS: {len(errors)}")
        for e in errors[:100]:
            print("  ERR:", e)
        if len(errors) > 100:
            print(f"  ... {len(errors) - 100} more")
        return 1
    print("validation passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
