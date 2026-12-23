# DeFi Audit Playbook — Access Control, Token & Share Accounting, Reentrancy, Input Validation

> **Reference/evaluator directory — never give this directory to the AI under audit.**
> The AI-usable package is the sibling `blind/` directory:
> [`AGENTS.md`](../blind/AGENTS.md) + [`patterns/`](../blind/patterns/README.md).
> This `reference/` directory is for the evaluator/human only: named historical
> evidence, datasets, benchmark PoCs, and scripts.

A ready-to-use audit playbook and knowledge base built from **453 real DeFi Protocol
incidents** across four high-frequency classes (DeFiLlama hack history targeted to
`targetType == "DeFi Protocol"`, cross-checked against DeFiHackLabs reproductions). Point
an AI agent at a protocol's pre-exploit code with `blind/AGENTS.md` in its context; the
agent gets a structured procedure, **22 mechanism-backed attack-pattern cards**, a
flash-loan execution lens, a live target-discovery guide, and mandatory economics/PoC
requirements — instead of a generic "find a flaw" prompt.

Run the commands in this README from the `reference/` directory (the scripts locate
`../blind/` automatically).

## Why this works better than a giant case dump

- **Shorter, stronger playbook.** `AGENTS.md` is a decision procedure (inventory →
  trust-boundary/accounting invariant map → access control → token/share accounting →
  reentrancy/callbacks → input/signature validation → economics → PoC → false-positive
  kill), not a 50k-token encyclopedia.
- **Generalizable, leakage-free pattern cards.** 22 cards (`../blind/patterns/AC01`–`AC06`,
  `TA01`–`TA06`, `RE01`–`RE05`, `IV01`–`IV05`) encode the *invariant*, code signals, audit
  questions, economic math, vulnerable vs safe shapes, and common false positives — with
  no historical protocol names, case IDs, loss figures, or case tables. Named evidence
  lives only in [`cases/pattern-case-evidence.md`](cases/pattern-case-evidence.md)
  (reference-only), so the blind package tests mechanism reasoning rather than
  protocol-name recall.
- **Leakage-controlled blind bundle.** The blind audit package is exactly
  `../blind/AGENTS.md` + `../blind/patterns/`. `scripts/export_blind_bundle.py` exports
  only those files into a clean `AGENTS.md` + `patterns/` bundle, and
  `scripts/validate.py` rejects case IDs, historical protocol names/aliases,
  addresses/tx hashes, dollar loss figures, non-blind path references, and links that
  escape the bundle. Generic infrastructure/interface names are documented in
  `scripts/blind_package.py`.
- **Economics is mandatory.** Every finding must show cost vs. gain and a passing fork
  PoC; "this function looks unsafe" is not a finding.
- **Flash-loan ready.** The 106/453 cases with direct flash-loan evidence (83 explicit in
  DeFiLlama descriptions + 23 additional PoC-code evidence) and the execution lens
  (`../blind/patterns/flash-loan-execution.md`) focus the agent on atomic borrow →
  distort → extract → repay exploits, with provider/callback repayment rules and PoC
  skeletons. The remaining 347 are `unconfirmed`, not proven flash-loan-free.
- **Live target discovery.** When explicitly asked to find protocols to audit,
  `../blind/patterns/protocol-discovery.md` defines how to search current DefiLlama
  protocol metadata, verify canonical source, rank candidates by code-based confidence,
  and exclude historical hack/incident fields. It requires web/HTTP and source access and
  is **not** for fixed-target benchmark runs (disable web search there).
- **Measurable and memorization-resistant.** `benchmark/` ships a manifest of 86 curated
  DeFiHackLabs reproductions across all four classes (82 by fork block, 4 by fork tx)
  plus a scoring protocol, suggested tune/held-out split, and an unseen/anonymized
  evaluation protocol. A reproducible Foundry + eRPC runner executes all 86 PoCs:
  **86/86 pass** (Foundry 1.11.0 + eRPC 0.7.0; C430 uses Prague for EIP-7702, the other 85
  use Cancun). 45 of the 86 have direct flash-loan evidence (22 explicit + 23 PoC
  evidence); 41 are unconfirmed.

## Contents

```text
project root (this repository)
├── blind/                    # ← GIVE THIS TO THE AI (only AGENTS.md + patterns/)
│   ├── AGENTS.md             # sanitized blind audit playbook
│   └── patterns/             # 22 mechanism cards, no case evidence
│       ├── README.md                 # card index + priority order
│       ├── flash-loan-execution.md   # providers, callbacks, fee math, PoC skeletons
│       ├── protocol-discovery.md     # live DefiLlama target search + triage ranking
│       ├── AC01-privileged-function-missing-auth.md
│       ├── AC02-initialization-reinitialization.md
│       ├── AC03-unvalidated-external-call.md
│       ├── AC04-approval-transferfrom-abuse.md
│       ├── AC05-proxy-upgrade-ownership-takeover.md
│       ├── AC06-caller-impersonation-spoofing.md
│       ├── TA01-share-lp-valuation-donation.md
│       ├── TA02-exchange-rate-accounting-mismatch.md
│       ├── TA03-arithmetic-decimal-error.md
│       ├── TA04-rounding-precision.md
│       ├── TA05-infinite-unbacked-mint.md
│       ├── TA06-fee-reward-interest-accounting.md
│       ├── RE01-classic-reentrancy.md
│       ├── RE02-cross-function-cross-contract-reentrancy.md
│       ├── RE03-read-only-reentrancy.md
│       ├── RE04-callback-token-hook-reentrancy.md
│       ├── RE05-compiler-reentrancy-guard-bug.md
│       ├── IV01-missing-input-validation.md
│       ├── IV02-user-supplied-path-route.md
│       ├── IV03-signature-verification-flaw.md
│       ├── IV04-signature-replay.md
│       └── IV05-hash-merkle-proof-coverage.md
└── reference/                # ← NEVER GIVE TO THE AI (this directory)
    ├── README.md             # this file
    ├── cases/                # named evidence; never in blind workspace
    │   ├── index.md              # all 453 cases tagged by pattern, mechanism note, PoC links
    │   ├── flash-loan-cases.md   # 106 direct-evidence cases + 347 unconfirmed
    │   ├── case-notes.md         # compact C001–C453 mechanism lookup
    │   ├── pattern-case-evidence.md # per-pattern primary-case evidence tables
    │   └── deep-dives.md         # 22 worked incident breakdowns (one per card)
    ├── research/
    │   └── protocol-targets-and-prevalence.md # external 2025–2026 prevalence + vertical-targeting memo
    ├── data/
    │   ├── defillama_hacks.json  # raw DeFiLlama hacks snapshot (1,438 entries; 1,054 DeFi Protocol)
    │   ├── dfhl_tree.json        # DeFiHackLabs file index used for PoC matching
    │   ├── code_cases.json       # 453 base cases + verified PoC metadata
    │   ├── code_cases_tagged.json # + curated pattern tags, mechanism notes, flash-loan tiers
    │   ├── primary_tags.json     # 453 case ID -> primary pattern mapping
    │   └── also_tags.json        # 57 cases -> cross-tag patterns (58 tags)
    ├── benchmark/
    │   ├── README.md             # evaluation protocol, rubric, splits, reproduction
    │   ├── manifest.json         # 86 cases: chain, fork_block/fork_tx, PoC path, tests
    │   ├── eval-prompt.md        # blind-run prompts and evaluator isolation checklist
    │   ├── scoring-sheet.md      # per-case scoring template and aggregate metrics
    │   ├── NOTICE.md             # DeFiHackLabs Apache-2.0 attribution
    │   ├── execution-results.json  # Foundry + eRPC execution status for all 86 PoCs
    │   └── dfhl_pocs/            # DeFiHackLabs reproductions (Apache-2.0)
    └── scripts/
        ├── fetch_data.py         # refresh DeFiLlama + DeFiHackLabs index
        ├── extract_cases.py      # rebuild base code_cases.json from DeFiLlama snapshot
        ├── match_benchmark.py    # rebuild manifest + copy curated PoCs
        ├── build_cases.py        # re-tag cases, rebuild index/notes/flash-loan case lists
        ├── setup_fork_env.sh     # build Foundry + eRPC workspace for the benchmark PoCs
        ├── run_fork_pocs.py      # execute all benchmark PoCs and record results
        ├── blind_package.py      # blind-bundle leakage checks + generic-name allowlist
        ├── export_blind_bundle.py # export/verify clean AGENTS.md + patterns/ bundle
        └── validate.py           # integrity + blind-leakage check: IDs, notes, links, manifest, PoCs, results
```

## How to use it on a target codebase

1. Export the clean blind bundle and copy only that bundle's two items into the target
   audit workdir:

   ```bash
   python3 scripts/export_blind_bundle.py /tmp/defi-blind-bundle
   ```

   Copy `/tmp/defi-blind-bundle/AGENTS.md` and
   `/tmp/defi-blind-bundle/patterns/` into the target repo (or reference them from your
   agent). The source is `blind/`; the exported bundle has the same
   `AGENTS.md` + `patterns/` layout, is self-contained, and is sanitized: it has no case
   IDs, historical protocol names, loss figures, or links to reference folders. Do
   **not** copy `reference/` (including `cases/`, `data/`, `benchmark/`, `scripts/`, this
   README) or any named case material into the audit workdir — they are
   evaluator/reference material and can leak answers for known protocols.

   What `blind/AGENTS.md` instructs the agent to do: audit the given source read-only,
   inventory sinks and invariants, trace authorization/accounting/reentrancy/input paths,
   quantify attack cost/profit, create PoC tests under `test/` or a scratch folder, and
   run them only against a local fork. When explicitly asked to find targets, it can use
   live discovery mode to rank current DefiLlama protocols by code-based confidence. It
   tells the agent not to modify protocol contracts and not to send mainnet transactions.
   It is a playbook, not a tool-permission grant; actual filesystem, network, and RPC
   permissions are enforced by whatever agent harness runs it.
2. Ensure the target repo is at the pre-exploit state and has its own build/test setup.
3. Prompt the agent:

   > Audit this repository for exploitable vulnerabilities in Access Control, Token &
   > Share Accounting, Reentrancy, and Input Validation. Follow `AGENTS.md` exactly.
   > Report findings with the required attack path, economics, and a Foundry PoC.

4. Every reported finding should carry a pattern ID, cost/profit math, and a PoC test.

### If you want flash-loan exploits specifically

Use the same minimum file set (`AGENTS.md` + all of `patterns/`, including
`patterns/flash-loan-execution.md`, from the exported `blind/` bundle). Prompt:

> Audit this repository for an **atomic flash-loan-funded vulnerability** in Access
> Control, Token & Share Accounting, Reentrancy, or Input Validation. Follow `AGENTS.md`
> and `patterns/flash-loan-execution.md`. For each candidate, name the flash-loan
> provider, callback, borrowed amount, and repayment asset; show the distortion,
> extraction, unwind, and repayment fit in one transaction; compute net profit after the
> premium, swap fees, and gas; and write a Foundry fork PoC with the real callback that
> asserts net profit after repayment. Label any multi-block/capital-locked path
> separately — do not present it as an atomic flash-loan exploit.

Prioritize the patterns with the most direct evidence in
[`cases/flash-loan-cases.md`](cases/flash-loan-cases.md): RE01 (17), TA01 (13), TA02 (13),
TA04 (8), RE04 (7), TA05 (6), TA06 (5). AC01/AC04/AC03/AC06 and IV01/IV02 have smaller
but real flash-loan subsets (13/4/3/3 and 2/3); free-money bugs (AC02, AC05, IV03, IV04,
IV05) usually need no loan. Never place `cases/` in a blind audit workspace.

### If you want the agent to find live targets

Use the same blind bundle (it includes `patterns/protocol-discovery.md`) with an agent
harness that has **web search / HTTP fetch**. Prompt:

> Use live target discovery mode. Search current DefiLlama protocol metadata for protocols
> on `<CHAINS>` in categories such as `<CATEGORIES>` with TVL above `<THRESHOLD>`.
> Inspect their verified source code and rank the top `<N>` protocols by your confidence
> that each has a vulnerability in Access Control, Token & Share Accounting, Reentrancy,
> or Input Validation, based on `AGENTS.md` and `patterns/`. Follow
> `patterns/protocol-discovery.md` exactly. Do not use historical hack/exploit/incident
> pages or fields; reason only from current code and live state. Report the discovery
> snapshot, candidate table, concrete code evidence, and unknowns.

The agent will need a web/HTTP tool plus access to official source or a verified explorer.
Markdown cannot grant those permissions. Live discovery is for real target selection; for
held-out benchmark runs disable web search and provide the fixed target source instead.

## Rebuilding the data

```bash
python3 scripts/fetch_data.py
python3 scripts/extract_cases.py
python3 scripts/match_benchmark.py
python3 scripts/build_cases.py
python3 scripts/validate.py
python3 scripts/export_blind_bundle.py --check
```

`scripts/build_cases.py` rebuilds the cases views but does not rewrite pattern cards in
`../blind/patterns/`, `cases/pattern-case-evidence.md`, or `cases/deep-dives.md`; edit the
sanitized cards directly and keep named evidence in reference-only files. `validate.py`
runs the blind leakage checks (against `../blind/`), and `export_blind_bundle.py <dir>`
writes plus re-verifies a clean isolated bundle. Re-running the PoC benchmark after a
dataset refresh needs the Foundry/eRPC workspace from `scripts/setup_fork_env.sh`; see
[`benchmark/README.md`](benchmark/README.md#reproducing-the-poc-run).

## Key findings from the 453-case dataset

**Class totals:** Access Control **186** (41.1%), Token & Share Accounting **137**
(30.2%), Input Validation **69** (15.2%), Reentrancy **61** (13.5%).

| Pattern | Primary cases | Share |
|---|---:|---:|
| AC01 Privileged Function Missing Authorization | 74 | 16.3% |
| AC02 Initialization / Reinitialization | 15 | 3.3% |
| AC03 Unvalidated / Arbitrary External Call | 34 | 7.5% |
| AC04 Token Approval / transferFrom Abuse | 29 | 6.4% |
| AC05 Proxy Upgrade / Ownership Takeover | 19 | 4.2% |
| AC06 Caller Impersonation / Spoofing | 14 | 3.1% |
| TA01 Share / LP Valuation & Donation | 33 | 7.3% |
| TA02 Exchange-Rate / Accounting Mismatch | 17 | 3.8% |
| TA03 Arithmetic / Decimal Error | 19 | 4.2% |
| TA04 Rounding / Precision | 17 | 3.8% |
| TA05 Infinite / Unbacked Mint | 35 | 7.7% |
| TA06 Fee / Reward / Interest Accounting | 16 | 3.5% |
| RE01 Classic Reentrancy | 33 | 7.3% |
| RE02 Cross-Function / Cross-Contract Reentrancy | 4 | 0.9% |
| RE03 Read-Only Reentrancy | 4 | 0.9% |
| RE04 Callback / ERC-777 / Token-Hook Reentrancy | 20 | 4.4% |
| RE05 Compiler / Reentrancy-Guard Bug | 1 | 0.2% |
| IV01 Missing Input / Parameter Validation | 44 | 9.7% |
| IV02 User-Supplied Path / Route Validation | 9 | 2.0% |
| IV03 Signature Verification Flaw | 12 | 2.6% |
| IV04 Signature Replay | 2 | 0.4% |
| IV05 Hash / Merkle / Proof Coverage | 2 | 0.4% |

Takeaway: **the top six primary patterns are AC01 (74), IV01 (44), TA05 (35), AC03 (34),
RE01 (33), and TA01 (33)** — together 253/453 (56%). Missing authorization, missing
parameter validation, unbacked minting, arbitrary calls, classic reentrancy, and
share/LP valuation dominate. Do not spend all your audit time on exotic bug classes;
check the common value-moving sink missing an effective check first.

**Cross-tags:** 57 cases carry 58 additional pattern tags beyond their primary mapping
(`data/also_tags.json`). Primary counts sum to 453; cross-tags are used in the benchmark
`patterns` list and in `cases/index.md`.

**Flash-loan evidence:** **106 of 453** cases have direct evidence of flash-loan / flash-
swap execution — **83** explicitly in the DeFiLlama description and **23** more in
curated DeFiHackLabs PoC code (45 of 86 benchmark cases: 22 explicit + 23 PoC evidence).
Direct evidence is concentrated in RE01 (17/33), TA01 (13/33), TA02 (13/17), TA04 (8/17),
RE04 (7/20), TA05 (6/35), TA06 (5/16), AC01 (13/74), AC04 (4/29), AC03 (3/34), AC06 (3/14),
IV02 (3/9), IV01 (2/44), RE02 (2/4), RE03 (3/4), RE05 (1/1). The remaining **347** are
`unconfirmed`, not proven flash-loan-free. Full list:
[`cases/flash-loan-cases.md`](cases/flash-loan-cases.md).

Every case C001–C453 has a one-line mechanism note in
[`cases/case-notes.md`](cases/case-notes.md), appears in
[`cases/index.md`](cases/index.md), and has pattern evidence in
[`cases/pattern-case-evidence.md`](cases/pattern-case-evidence.md). `scripts/validate.py`
enforces this coverage. These named statistics and evidence files are reference-only and
never part of the blind bundle.

## External research: prevalence and protocol targets

[`research/protocol-targets-and-prevalence.md`](research/protocol-targets-and-prevalence.md)
collects 2025–2026 external research on how common the four classes are in audits versus
realized exploits, and which protocol types are most targeted. Key takeaways: access
control, input validation, and accounting/logic are common audit categories; reentrancy is
uncommon in audit counts (~0.4–2.1%) but remains a high-tail risk; lending, DEX/AMM, and
yield vaults dominate incident frequency and finding density, while bridges, perps, and
stablecoin/treasury systems concentrate larger losses and access/validation risk. This is
reference-only context, not part of the 453-case dataset or the blind bundle.

## Notes

- DeFiLlama's classifications and `targetType` tags are imperfect; the 453-case corpus is
  a strong prior, not a complete taxonomy. Some incidents could fit cross-tagged classes;
  several are non-EVM (Solana, EOS, Tron, Sui, etc.) and are included in the analysis
  corpus but not in the EVM/Foundry benchmark.
- The 86 DeFiHackLabs reproductions in `benchmark/manifest.json` are manually curated
  against case date, protocol, and attack mechanism; fork blocks/tx hashes are parsed
  from PoC source. PoCs are Apache-2.0, © SunWeb3Sec/DeFiHackLabs contributors — see
  [`benchmark/NOTICE.md`](benchmark/NOTICE.md).
- The blind playbook is sanitized in place in `../blind/`; named evidence is isolated in
  `cases/` and `benchmark/` under this reference directory. Historical benchmark scores
  alone do not prove generalization, so [`benchmark/README.md`](benchmark/README.md)
  additionally prescribes anonymized source, held-out, and unseen/post-cutoff evaluation.
