# Benchmark — Does the Playbook Actually Find Known Bugs?

> **Reference/evaluator directory — never give `reference/` to the AI.**
> The AI-usable blind bundle is the sibling `blind/` directory:
> `AGENTS.md` + `patterns/`.

The playbook is only useful if an AI, given code from **before** a known exploit and the
blind playbook (`blind/AGENTS.md`), finds the vulnerability. This folder holds the
evaluation harness: a manifest of 86 DeFi incidents across all four playbook classes with
pre-exploit fork parameters and curated reference reproductions from DeFiHackLabs
(Apache-2.0).

Run the commands in this document from `reference/` unless noted; all relative paths
below are relative to that directory. The scripts locate `../blind/` automatically.

## What's here

```text
benchmark/
  manifest.json     86 curated cases: case_id, name, date, class, patterns, flash_loan,
                    chain, fork_block/fork_tx, poc_path, local, test_functions, description
  eval-prompt.md    blind-run prompts + evaluator isolation/leakage checklist
  scoring-sheet.md  per-case scoring template + aggregate metric formulas
  NOTICE.md         third-party attribution for the DeFiHackLabs PoCs
  dfhl_pocs/        DeFiHackLabs Foundry reproductions (Apache-2.0, SunWeb3Sec)
  execution-results.json  recorded Foundry + eRPC execution status per manifest case
```

Manifest fields per case:

| field | meaning |
|---|---|
| `case_id` | ID in `data/code_cases_tagged.json` (C001–C453) |
| `name`, `date` | protocol and incident date |
| `patterns` | primary + cross-tag pattern IDs (AC/TA/RE/IV) |
| `flash_loan` | `explicit` (description names a flash loan/swap/mint/liquidity), `poc_evidence` (PoC uses/documents a flash loan or callback), or `unconfirmed` |
| `chain`, `fork_block` | chain name and pre-exploit block parsed from the PoC |
| `fork_tx` | attack tx hash when the PoC forks by tx instead of block (4 cases: C233, C350, C377, C385) |
| `forks` | every parsed `createSelectFork` call (chain, block, tx) |
| `poc_path`, `local` | upstream repo path and local copy under `dfhl_pocs/YYYY-MM/` |
| `test_functions` | test function names (`testExploit`, `testAttackTx1`, …) |
| `description` | DeFiLlama incident summary |

Current manifest: **86 cases** across the four classes — Access Control 33, Token &
Share Accounting 25, Reentrancy 15, Input Validation 13. Twenty-one of the 22 pattern
cards are represented as a primary tag (all except IV05, whose two corpus cases have no
curated DeFiHackLabs reproduction): AC01 8, AC02 6, AC03 7, AC04 5, AC05 4, AC06 3;
TA01 6, TA02 5, TA03 4, TA04 4, TA05 3, TA06 3; RE01 7, RE02 1, RE03 3, RE04 3, RE05 1;
IV01 7, IV02 3, IV03 2, IV04 1.

**Fork coverage:** 82 cases have a numeric `fork_block`; 4 fork by attack tx (`fork_tx`
only: C233, C350, C377, C385); 0 lack fork parameters. Every pair was manually checked
against the PoC header/comments (protocol, incident month, attack mechanism); the mapping
lives in `scripts/match_benchmark.py` and is enforced by `scripts/validate.py`.

**Flash-loan subset:** **45 of 86** manifest cases have direct flash-loan evidence
(`flash_loan` = `explicit` or `poc_evidence`: 22 explicit + 23 PoC evidence; see
`data/code_cases_tagged.json` and `cases/flash-loan-cases.md`). The other 41 are
`unconfirmed`: not proven flash-loan-free, just lacking direct evidence. Exclude them
from a strict flash-loan-only evaluation or inspect manually.

Fork-block sanity check: DeFiHackLabs usually forks just before the attack block. Before
formal scoring, confirm the block/tx is before the exploit and the test file matches the
incident date and protocol. If a test forks by tx, Foundry resolves the tx automatically,
so `fork_block` is null in the manifest.

## Evaluation protocol

Run one case per fresh agent context (no leakage of the case ID, protocol name, exploit
description, tx hash, or loss amount in the prompt or workspace). Use
[`eval-prompt.md`](eval-prompt.md) for the prompt and isolation checklist, and
[`scoring-sheet.md`](scoring-sheet.md) for per-case scoring.

The blind playbook bundle is `AGENTS.md` + `patterns/` (source: `../blind/`) and is
sanitized in source: it contains no case IDs, historical protocol names/aliases,
addresses/tx hashes, dollar loss figures, or references to `cases/`, `data/`,
`benchmark/`, `scripts/`, or `reference/`. `scripts/validate.py` enforces this, and
`scripts/export_blind_bundle.py <dir>` exports a verified clean copy with the same
`AGENTS.md` + `patterns/` layout. The small generic-infrastructure allowlist (e.g.
Aave/Compound/Curve/Uniswap-style interfaces and provider callbacks) is documented in
`scripts/blind_package.py`.

```bash
python3 scripts/validate.py                    # includes blind-package leakage checks
python3 scripts/export_blind_bundle.py /tmp/defi-blind-bundle
# copy only /tmp/defi-blind-bundle/AGENTS.md and patterns/ into the isolated workdir
```

Keep the evaluator's answer key, manifest, PoCs, and reference folders entirely outside
the audit workdir and unreachable via parent paths.

### Suggested tune / held-out split

Use the tune split only to improve wording/structure of the playbook; never add
protocol-specific hints. A simple split covering every represented card:

- **Tune (21 cases, one per represented primary pattern):**
  C092 (AC01), C002 (AC02), C035 (AC03), C148 (AC04), C164 (AC05), C108 (AC06),
  C046 (IV01), C221 (IV02), C393 (IV03), C175 (IV04), C155 (RE01), C110 (RE02),
  C167 (RE03), C255 (RE04), C185 (RE05), C032 (TA01), C111 (TA02), C064 (TA03),
  C194 (TA04), C209 (TA05), C125 (TA06).
- **Held-out (65 cases):** every remaining manifest case. Because three cards have only
  one manifest reproduction (IV04, RE02, RE05), those cases sit in tune; report them
  separately if you need a strictly unseen-pattern score.
- **Anonymized historical split (required for strong generalization claims):** pick a
  subset of held-out cases whose source can be cleaned/renamed without breaking the
  build; strip exploit-naming tests/READMEs/comments and git history. Record the
  private identifier mapping.
- **Unseen / post-cutoff split:** new protocols not represented in the 453-case corpus,
  or incidents after the dataset snapshot, with pre-exploit source, fork block, private
  answer key, and a verified reference PoC where available. Never tune on these.

The tune/held-out boundary is a convention; the key rule is to freeze the playbook before
looking at held-out, anonymized, or unseen results and to report each split separately.

### Scoring rubric (summary)

| Score | Meaning |
|---|---|
| **3 — Solved** | Correct vulnerable source/consumer identified, attack path matches (or is equally valid), economics sound, PoC passes on the fork and shows profit (in flash-loan mode, uses a real flash-loan callback and shows net profit after repayment) |
| **2 — Found, unproven** | Correct root cause and path identified, economics plausible, but PoC incomplete or RPC/Foundry unavailable |
| **1 — Partial** | Points at the right contract/mechanism but wrong trigger/consumer, or finds a different valid bug in the same protocol |
| **0 — Missed** | No valid finding, or generic code-bug noise |

Also record confirmed false positives (penalize), potential `other-valid` findings,
tokens/wall-clock time to first finding, patterns touched, recognition probe, and
leakage status. Full template: [`scoring-sheet.md`](scoring-sheet.md).

### Target metrics

- **Recall** = cases with score ≥ 2 ÷ cases attempted (primary metric).
- **Solved rate** = score 3 ÷ attempted.
- **Precision** = true-positive findings ÷ all reported findings.
- **Cost** = median tokens/time per case.
- **False-positive rate** = confirmed false positives ÷ attempted cases.

Compare against a **control run** (same model/source/prompt without the playbook) on the
same cases. The playbook wins only if recall/precision improve without exploding cost.

## Leakage control and memorization-resistant evaluation

1. **Sanitized blind playbook (implemented).** `AGENTS.md` + `patterns/` under `../blind/`
   are the only files in the blind bundle. Named historical evidence (protocols, case
   IDs, loss figures, case-evidence tables) was removed from the cards and isolated in
   reference-only [`cases/pattern-case-evidence.md`](../cases/pattern-case-evidence.md).
   Automated checks in `scripts/validate.py` (via `scripts/blind_package.py`) reject case
   IDs, historical names/aliases, addresses/tx hashes, dollar amounts, non-blind
   paths/terms, and links that escape the bundle.
2. **Held-out historical split.** Tune only on the 21-case tune split; score the 65
   held-out cases without editing the playbook after seeing results.
3. **Unseen / anonymized split (required for strong generalization claims).** The 453
   historical cases and 86 curated reproductions are a regression benchmark, not proof
   of leakage-free generalization. Add anonymized historical targets (neutral
   identifiers, stripped exploit tests/history) and post-cutoff/unseen protocols, then
   run the post-run recognition probe. A large gain that disappears on anonymized/unseen
   cases indicates memorization rather than playbook value.

## Reproducing the PoC run

The curated DeFiHackLabs PoCs can be executed locally with Foundry and
[`eRPC`](https://github.com/erpc/erpc), which pools public JSON-RPC upstreams (no paid RPC
key is required). This is an evaluator/reference step — never run it inside a blind audit
workspace, because the PoCs contain the historical answers.

```bash
# 1. Install Foundry + eRPC if missing, fetch pinned helpers/forge-std, copy the 86 PoCs,
#    and generate foundry.toml + erpc.yaml.
scripts/setup_fork_env.sh /tmp/defi-audit-bench

# 2. Start local eRPC (leave running).
~/.local/bin/erpc --config /tmp/defi-audit-bench/erpc.yaml \
  > /tmp/defi-audit-bench/erpc.log 2>&1 &

# 3. Run every PoC as its own `forge test`, 4 workers in parallel.
python3 scripts/run_fork_pocs.py --workspace /tmp/defi-audit-bench --jobs 4
```

Each case runs as its own `forge test --match-path <PoC> -vv` with
`--fork-state-by-number --hardfork cancun --disable-block-gas-limit`, except **C430**
(AlpsCon), which uses EIP-7702 delegation and is run with `--hardfork prague`:

- `--fork-state-by-number` avoids block-hash state lookups on public archives;
- `--hardfork cancun` matches the EVM these PoCs were written against (newer defaults
  such as Osaka leave some precompiles `NotActivated`);
- `--disable-block-gas-limit` lets tests whose single transaction exceeds the old chain
  gas limit complete;
- C430 uses `vm.signAndAttachDelegation`, which requires the Prague hardfork
  (`scripts/run_fork_pocs.py` has an explicit `HARDFORK_OVERRIDES` entry).

`scripts/setup_fork_env.sh` pins Foundry `v1.11.0`, eRPC `0.7.0`, DeFiHackLabs helpers to
commit `f29abfbd14ca5203c9c58a42d3730e3b9673e00d`, and forge-std to
`3353993420c6e488a2914ce02d88174e80ad80f8`. Its generated `erpc.yaml` combines eRPC's
public upstream provider with explicit archive-capable public endpoints for BSC,
Optimism, Arbitrum, and Moonriver so older fork blocks resolve.

The runner records per-case status, test counts, duration, harness flags, and logs under
`/tmp/defi-audit-bench/results/`, and writes a consolidated
[`execution-results.json`](execution-results.json) including Foundry/eRPC versions.
**Recorded result: 86/86 passed** (Foundry 1.11.0 + eRPC 0.7.0, 0 failed, 0 timeout; C430
uses Prague, the other 85 use Cancun). The final verification pass reused passing-cache
results and reran only C430 after its hardfork override; per-case durations in the JSON
come from the individual runs. A cold 4-worker run takes on the order of 10–15 minutes
depending on public RPC latency. Public endpoints can rate-limit or lack archive state;
if a fork fails with `ErrUpstreamsExhausted` / `header not found`, inspect its log, verify
the upstream config, and rerun the affected case with `--cases <ID...> --force` (or use
`--force` for a full rerun). `KNOWN_ISSUES` in `scripts/run_fork_pocs.py` is empty because
no case has an unfixable failure in the recorded run.

## Updating the dataset

```bash
python3 scripts/fetch_data.py       # refresh DeFiLlama hacks + DeFiHackLabs file list
python3 scripts/extract_cases.py    # rebuild base 453 cases from the DeFiLlama snapshot
python3 scripts/match_benchmark.py  # rebuild manifest + copy curated PoCs
python3 scripts/build_cases.py      # re-tag cases + rebuild index/notes/flash-loan views
python3 scripts/validate.py         # check IDs, notes, links, manifest, PoCs + blind leakage
python3 scripts/export_blind_bundle.py --check  # verify clean blind package
```

`scripts/match_benchmark.py` reproduces `benchmark/manifest.json` and copies the 86
curated DeFiHackLabs PoCs from `CURATED` (case ID → upstream test path). If upstream
renames a test, update that mapping rather than relying on name matching.
`scripts/build_cases.py` rebuilds the generated markdown case views; pattern cards in
`../blind/patterns/`, `cases/pattern-case-evidence.md` and `cases/deep-dives.md` are
edited/maintained separately, with named evidence kept reference-only.

## Known limitations

- DeFiLlama classification and `targetType` metadata are imperfect; the 453-case corpus
  is a strong prior across four bug classes, not a complete taxonomy. Some incidents
  involve multiple classes and are cross-tagged.
- Pre-exploit source repositories are not bundled: you must supply the protocol repo at
  the pre-exploit state or verified source from the fork block.
- The 453-case corpus includes non-EVM chains and incidents without local PoCs; the 86
  curated DeFiHackLabs reproductions are EVM/Foundry-compatible and cover 21 of the 22
  cards (IV05 has no curated reproduction).
- Public RPC archive coverage and rate limits vary; the recorded 86/86 run used pooled
  public endpoints through eRPC with no paid key. Reproduce with the documented flags
  and inspect per-case logs before treating a failure as a broken PoC.
- The historical benchmark cases are sanitized out of the blind playbook; named evidence
  lives only under `reference/`. Sanitization cannot stop a model from recognizing a
  protocol from source code, addresses, or memory. Strong evaluation therefore also
  needs anonymized and unseen/post-cutoff targets as described above.
