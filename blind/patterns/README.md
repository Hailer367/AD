# Pattern Cards — DeFi Audit (Access Control · Token & Share Accounting · Reentrancy · Input Validation)

Twenty-two protocol-agnostic attack-pattern cards, plus a flash-loan execution lens and
a live target-discovery guide. Each card states the **invariant**, mechanism, where to
look, audit questions, feasibility/economics checklist, vulnerable vs safe code, fix
patterns, and common false positives. The cards reason from mechanics, not protocol-name
recall.

| ID | Card | Why it matters |
|---|---|---|
| [AC01](AC01-privileged-function-missing-auth.md) | Privileged Function Missing Authorization | Highest-frequency direct-drain class: value-moving/admin function lacks an effective check |
| [AC02](AC02-initialization-reinitialization.md) | Initialization / Reinitialization | Uninitialized proxies, implementations, clones, and vaults become attacker-owned |
| [AC03](AC03-unvalidated-external-call.md) | Unvalidated / Arbitrary External Call | User-controlled target/calldata makes the contract call itself out of funds |
| [AC04](AC04-approval-transferfrom-abuse.md) | Token Approval / transferFrom Abuse | Victim or protocol approvals pulled via public `from` or unbound permit/spender |
| [AC05](AC05-proxy-upgrade-ownership-takeover.md) | Proxy Upgrade / Ownership Takeover | Upgrade, ownership, or implementation takeover replaces code or captures admin |
| [AC06](AC06-caller-impersonation-spoofing.md) | Caller Impersonation / Spoofing | `tx.origin`, trusted forwarder, meta-tx, or caller-assumption bypasses authorization |
| [TA01](TA01-share-lp-valuation-donation.md) | Share / LP Valuation & Donation | Share price / LP value inflated or diluted by donations, raw balances, or spot reserves |
| [TA02](TA02-exchange-rate-accounting-mismatch.md) | Exchange-Rate / Accounting Mismatch | Mismatched units, stale rates, decimals, or debt/collateral accounting |
| [TA03](TA03-arithmetic-decimal-error.md) | Arithmetic / Decimal Error | Wrong exponent, scaling, operation order, overflow, or fee base |
| [TA04](TA04-rounding-precision.md) | Rounding / Precision | Floor/ceil direction, truncation, and repeatable dust extraction |
| [TA05](TA05-infinite-unbacked-mint.md) | Infinite / Unbacked Mint | Shares/rewards/credit minted without backing or beyond cap |
| [TA06](TA06-fee-reward-interest-accounting.md) | Fee / Reward / Interest Accounting | Stale principal, double accrual, flash snapshot capture, fee-on-transfer errors |
| [RE01](RE01-classic-reentrancy.md) | Classic Reentrancy | External call before state update lets callback reenter and see stale state |
| [RE02](RE02-cross-function-cross-contract-reentrancy.md) | Cross-Function / Cross-Contract Reentrancy | Reentry through another function or contract sharing state |
| [RE03](RE03-read-only-reentrancy.md) | Read-Only Reentrancy | Transient view price during callback trusted by a third-party consumer |
| [RE04](RE04-callback-token-hook-reentrancy.md) | Callback / ERC777 / Token-Hook Reentrancy | Token/ETH/lender hooks fire before accounting is finalized |
| [RE05](RE05-compiler-reentrancy-guard-bug.md) | Compiler / Reentrancy-Guard Bug | Guard ineffective due to compiler codegen, key collision, or storage overlap |
| [IV01](IV01-missing-input-validation.md) | Missing Input / Parameter Validation | Missing zero/bounds/deadline/length/duplicate/state validation on value paths |
| [IV02](IV02-user-supplied-path-route.md) | User-Supplied Path / Route Validation | Path/route/recipient controls where swaps and payouts go |
| [IV03](IV03-signature-verification-flaw.md) | Signature Verification Flaw | Forged/altered signature accepted due to digest, signer, domain, or malleability flaw |
| [IV04](IV04-signature-replay.md) | Signature Replay | Valid signature reused across calls, chains, or contracts |
| [IV05](IV05-hash-merkle-proof-coverage.md) | Hash / Merkle / Proof Coverage | Proof commits to too little or is replayable/collision-prone |

## Flash-loan focus

If the goal is specifically **flash-loan-funded exploitation**, read
[`flash-loan-execution.md`](flash-loan-execution.md) **before** or alongside the cards.
It explains provider/callback mechanics, atomic sequencing, fee math, and kill criteria.

**Classes that often need temporary capital:** share/LP donation (TA01), exchange-rate
mismatches when trading capital unlocks extraction (TA02), rounding loops when capital
crosses minimum thresholds (TA04), fee/reward/interest snapshot capture (TA06), classic
and callback reentrancy (RE01/RE04), read-only reentrancy (RE03), and accounting/callback
reentrancy combinations (TA06 + RE01/RE04).

**Often free-money bugs — do not force a loan:** missing authorization (AC01–AC05), caller
spoofing (AC06), arithmetic errors (TA03), unbacked mint (TA05), input validation
(IV01/IV02), signature/proof flaws (IV03–IV05). A flash loan can still amplify or
provide a threshold balance for these, but report the real root cause first.

## Live target discovery

If the user asks you to **find protocols to audit** or to run a live DefiLlama search
rather than giving you a repository, start with
[`protocol-discovery.md`](protocol-discovery.md). It covers current protocol-metadata
filtering, source verification, code triage, confidence levels, and the candidate report
format. It needs web/HTTP and source access; use current data only and never historical
exploit/incident pages or fields.

## How to use these cards

1. Start with [`../AGENTS.md`](../AGENTS.md) — it defines the audit order and mandatory
   PoC/economics requirements.
2. Read the **relevant** card(s) when you reach that stage; do not load all 22 cards at
   once if you can avoid it.
3. For each candidate finding, complete the card's **feasibility checklist** before
   reporting. A finding without a cost/gain calculation is a hypothesis.
4. Verify the invariant against the target code and fork state; reason from code and
   mechanics, not from protocol names. Do not cite remembered incident names, dates, or
   transaction hashes as evidence.

## Priority order (typical frequency and impact)

1. **AC01 / AC03 / AC04 / TA01 / IV01** — most common primary classes and usually direct
   or high-impact drains.
2. **AC02 / AC05 / TA02 / TA03 / RE01 / RE04** — takeover, accounting, and callback bugs.
3. **TA05 / TA06 / IV03 / AC06 / RE03 / TA04 / IV02** — unbacked mint, reward/interest,
   signature flaws, spoofing, read-only reentrancy, rounding, routing.
4. **IV04 / IV05 / RE02 / RE05** — replay/proof/guard/compiler edge cases; still verify,
   but do not let rarity make you skip the audit questions.

Never stop after finding one issue: these classes frequently co-occur (e.g., AC03
arbitrary call enabling TA05 mint; RE01 reentrancy into TA01 share accounting; IV03
signature flaw enabling AC04 approval drain; AC01 missing auth on TA06 fee setter).
