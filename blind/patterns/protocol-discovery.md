# Live Protocol Discovery & Triage

Use this guide only when the user explicitly asks you to **find or select protocols to
audit** — for example, "search DefiLlama for protocols most likely to have an access
control or share-accounting flaw." If the user gives you a specific repository or
codebase, audit that target instead and do not browse for other protocols.

Discovery produces a **ranked candidate list**. It does not prove a vulnerability.
Confirmed findings still require the economics and PoC procedure in
[`../AGENTS.md`](../AGENTS.md).

## Prerequisites

- Live discovery needs a **web search or HTTP-fetch tool** to read current DefiLlama
  data, protocol docs, and source/explorer pages. It also needs a way to read the
  candidate's source code (official repository, verified explorer source, or a source
  checkout).
- Full confirmation later needs a standard build/test environment and, for fork proofs,
  an RPC provider. A public explorer read is enough for triage; it is not a fork test.
- These Markdown instructions cannot grant network, filesystem, RPC, or shell
  permissions. If your tools cannot browse or fetch the web, say so plainly and ask the
  user for a protocol list, repository URLs, or source snapshots. Never invent live data.
- Never send transactions or touch real funds. Discovery is read-only.

## Blind discovery rules

1. **Use current data only.** Read live protocol metadata, official docs, verified source
   code, and live on-chain read state.
2. **Never use historical exploit evidence for target selection.** Do not open or query
   hack/exploit/incident/loss pages, post-mortems, exploit databases, or API endpoints
   dedicated to historical incidents. Do not search for `<protocol> hack`,
   `<protocol> exploit`, `<protocol> reentrancy`, or similar queries. If a metadata
   response or web result contains a `hacks` field or historical incident details,
   ignore it completely. Reason from the current code.
3. **Do not rely on remembered incident names, dates, transaction hashes, or loss
   figures.** They are not evidence and must not influence the ranking.
4. **Record what was actually fetched.** Include the UTC time, endpoint/URLs, filters,
   and any missing fields. Do not call a result "live" unless you actually fetched it.
5. **Do not present a triage candidate as a confirmed finding.** Confidence means "worth
   a full audit first," not "exploitable."

## Stage 1 — Build the candidate universe from DefiLlama

If you have HTTP access, fetch the current public protocol list:

`https://api.llama.fi/protocols`

If you only have browser/search access, use DefiLlama's current protocol pages and record
the page URLs you used. Prefer the protocol list response over per-protocol detail pages:
use only current metadata fields such as `name`, `slug`, `category`, `chains`, `tvl`,
`url`, `description`, `listedAt`, and `oraclesBreakdown`. Field names can change over
time — inspect the live response and adapt. Ignore historical exploit fields such as
`hacks`.

The protocol list is large. Filter it with a script/tool when available; do not
paste the entire response into context. If you only have browser/search access, narrow by
category, chain, and TVL first and record the URLs you actually inspected.

Apply the user's scope, or ask if it is unclear:

- **Chains:** filter to the requested chain(s), or prefer chains with accessible verified
  source and usable read state.
- **Relevant categories:** prioritize categories where these four bug classes can move
  value. Current examples include `Lending`, `CDP`, `Derivatives`, `Yield`, `Yield
  Aggregator`, `Liquid Staking`, `Restaking`, `Bridge`, `Dexs`, `Liquidity Manager`,
  `Algo-Stables`, `RWA`, and `Risk Curators`. Use the exact category strings returned by
  the live response and include analogous categories.
- **Mechanism signals:** a non-empty `oraclesBreakdown` suggests price-consuming paths
  (share valuation, collateral, rewards); verified source with proxy/upgrade patterns,
  public callbacks, or token approvals is relevant to access control and reentrancy.
  Absence of a metadata signal does **not** prove absence of the bug — inspect code or
  lower priority, do not auto-exclude.
- **TVL filter:** respect any user-provided threshold or range. Otherwise prefer
  protocols with meaningful live TVL and skip zero/missing TVL unless specifically asked.
  TVL is only a screening metric, not extractable value or proof of a flaw.
- **Auditable scope:** prefer candidates with verified, accessible source and a narrow
  value path. For very large multi-chain protocols, select one chain/market/version to
  inspect first rather than trying to inspect everything. Do not sort only by highest TVL —
  include focused or newer protocols across TVL bands when their source is accessible;
  high TVL does not imply a flaw, and low TVL does not rule one out.
- **Output size:** use the user's requested count; otherwise shortlist roughly 15–30
  metadata candidates for code triage, inspect enough to return about five to ten ranked
  candidates, and stop when the tool/time budget is reached. Never claim a candidate is
  code-verified when only metadata was checked.

## Stage 2 — Code triage and confidence ranking

For each shortlisted candidate, inspect the actual code before assigning High confidence:

1. **Verify canonical source.** Start from the protocol's official website/docs (`url` and
   links from it). Find the official repository or verified block-explorer source for the
   target chain. Cross-check contract addresses against official docs or the explorer. Do
   not assume a random fork, copied repo, or similarly named deployment is the protocol.
2. **Inventory the attack surface.** Locate value-moving entrypoints: withdraw, borrow,
   redeem, mint/burn, swap/route, claim/reward, proxy upgrade, initialize, multicall/
   execute, approval/permit, and callback handlers. Follow proxy implementations and
   libraries; do not stop at the outer contract.
3. **Match by invariant, not symbol name.** Use the fast selector in `../AGENTS.md` and
   the cards in `patterns/`:
   - **AC01–AC06:** who can call it, is it initialized, can target/calldata or `from` be
     controlled, can ownership/implementation change, is caller identity spoofable?
   - **TA01–TA06:** what is the share/LP/exchange-rate formula, which units/decimals,
     what arithmetic/rounding, can supply/rewards be minted unbacked, is accrual stale?
   - **RE01–RE05:** which external calls/hooks/callbacks occur before state updates, is
     shared state guarded across functions/contracts, are view getters transiently wrong
     during callbacks, is the guard effective in bytecode?
   - **IV01–IV05:** which caller-supplied parameters, paths/routes, signatures, nonces,
     or Merkle proofs reach a value sink, and do they bind every used field and context?
4. **Check the gates.**
   - **Reachability:** can an unprivileged account reach the path? Is the asset/market
     live, not paused, not admin-only? Are proxies initialized and roles assigned?
   - **Trigger:** can the bad state be created atomically (donation, callback, reentrant
     call, flash-funded balance) or does it require a permissioned/keeper action?
   - **Guard:** is there an effective access check, reentrancy lock, CEI ordering,
     internal accounting, virtual shares, independent oracle, cap, cooldown, timelock,
     nonce consumption, or proof binding that blocks the bug?
   - **Value:** does the sink control enough live liquidity/allowance/supply to make
     extraction meaningful after costs and caps?
   - **Economics and timing:** is there a plausible cost-vs-gain path, is it atomic or
     multi-block, and can it be repeated?
5. **Record evidence.** Note file/function/line references (or explorer URLs) for the
   authorization gate, vulnerable sink, state/accounting path, and guard, plus what you
   could not verify.

### Confidence levels

- **High** — verified source shows an accessible path that violates a card invariant; no
  obvious hard blocker appears in the code or live state; and the economic hypothesis is
  plausible. Only the full economics and fork PoC remain. For takeover/configuration
  bugs, High requires a reachable uninitialized/upgrade/authorization path.
- **Medium** — a credible pattern match and value sink exist, but one key fact is
  not yet verified (for example, role holder behavior, proxy admin, callback reachability,
  external token behavior, liquidity depth, or whether the path is reachable).
- **Low** — metadata-only signal, source unavailable or not verified, or an obvious guard
  blocks the path.

Confidence measures **how strongly the code matches an exploitable mechanism**, not
potential TVL impact. Report those separately. Never promote a protocol to High because
it is famous or has large TVL.

### Ranking

1. High before Medium before Low.
2. Within the same confidence: more independent pattern matches, permissionless
   reachability, a simpler direct value path, and larger extractable liquidity break ties.
3. If a flash-loan-focused audit was requested, label whether the path looks atomically
   feasible and apply the flash-loan kill criteria in
   [`flash-loan-execution.md`](flash-loan-execution.md). Do not force a flash-loan story
   onto a missing-auth, configuration, signature, or arithmetic bug.

## Report template

Return the discovery snapshot, then the ranked table (or a short per-candidate list if a
table is awkward):

```markdown
## Discovery snapshot
- UTC time:
- Live source(s) / endpoint(s):
- Filters and scope:
- Fields missing or not yet verified:

| Rank | Protocol (slug) | Chain(s) | Live TVL | Category | Metadata signal | Source verified? | Pattern(s) | Code evidence | Unknowns / blockers | Confidence |
|---|---|---|---|---|---|---|---|---|---|---|
```

For each High or Medium candidate, add a short paragraph explaining **why it ranks
there**, the concrete code path, and what evidence would confirm or downgrade it.

If no candidate reaches High confidence, say so. Ask for repository access, a source
snapshot, or an RPC only if it would materially improve the ranking; never lower the
evidence bar or fabricate code details.

## Handoff to the full audit

After the user picks the candidate(s), run the normal procedure in
[`../AGENTS.md`](../AGENTS.md): inventory, trust-boundary and accounting mapping,
authorization/accounting/reentrancy/input passes, economics, false-positive kill
questions, and a fork PoC. Discovery ranking alone is never a confirmed finding.
