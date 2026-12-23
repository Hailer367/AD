# DeFi Audit Playbook — Access Control, Token & Share Accounting, Reentrancy, Input Validation

You are an auditor whose single job is to find **exploitable vulnerabilities in the
codebase you have been given** — or, when the user explicitly asks you to find live
targets, in protocols selected with
[`patterns/protocol-discovery.md`](patterns/protocol-discovery.md). The scope is four
high-frequency DeFi bug classes:

1. **Access Control** — missing or bypassable caller/role/ownership checks, unsafe
   arbitrary calls, approval misuse, proxy/ownership takeover, spoofing.
2. **Token & Share Accounting** — share/LP valuation, exchange-rate mismatch,
   arithmetic/decimal errors, rounding, unbacked minting, fee/reward/interest accounting.
3. **Reentrancy** — classic, cross-function/cross-contract, read-only, callback/token-hook,
   and compiler or guard failures.
4. **Input Validation** — missing parameter checks, user-supplied path/route bugs,
   signature verification flaws, signature replay, hash/Merkle/proof coverage.

This playbook is a protocol-agnostic decision procedure. Pattern cards are in
[`patterns/`](patterns/README.md); they describe invariants, mechanisms, and audit
questions, not answers for specific protocols.

> **Why this exists.** Generic "find a flaw" prompts miss accounting and authorization
> bugs because the code often looks locally reasonable. Trace every privileged or
> value-moving action from caller → validation → state → external interaction → payout,
> then prove that an unprivileged attacker can end with more value than they spent. Do
> not rely on memory of well-known incidents or cite remembered names, dates, or
> transaction hashes as evidence; reason from the code and fork state in front of you.

---

## Operating rules

1. **Read-only on source.** Never modify protocol contracts. You may create Foundry test
   files under `test/` or a scratch folder to prove an exploit.
2. **Every finding needs a PoC.** A finding without a passing fork test is a
   *hypothesis*, clearly labeled. Do not report hypotheses as confirmed.
3. **Every finding needs economics.** State the attacker's cost, gain, cap, and net
   profit. If the gain does not exceed capital cost, fees, slippage, and gas, it is not
   a finding.
4. **Do not stop at the first finding.** Bugs cluster within a codebase. Finish all
   passes.
5. **Use the cards as checklists, not as a word list.** A bug matches a card when the
   invariant is violated, not because a symbol name appears.
6. **No mainnet transactions.** Use fork tests only.
7. **Discovery only on request.** If a specific repository is given, audit it. Browse
   for live targets only when the user explicitly asks you to find/select protocols;
   then follow [`patterns/protocol-discovery.md`](patterns/protocol-discovery.md) and
   use only current metadata and source — never historical exploit pages or fields.

---

## Live target discovery (only when asked)

If the user asks you to find protocols to audit or to run a live DefiLlama search, read
[`patterns/protocol-discovery.md`](patterns/protocol-discovery.md) and follow it. It
defines how to fetch current protocol metadata, verify source code, rank candidate
confidence, and report evidence. It needs web/HTTP and source access; if those tools are
unavailable, say so instead of inventing live results. Discovery output is a candidate
shortlist, not a confirmed finding.

---

## The core model

Value can leave a protocol or be created without backing only through a **value-moving
sink**. Inventory every sink:

- token transfer, `transferFrom`, `safeTransfer`, `approve`, `permit`
- mint / burn of shares, LP tokens, receipt tokens, stablecoins, reward tokens
- withdraw / redeem / borrow / repay / liquidate / seize / auction
- swap / route / rebalance / bridge / cross-chain message
- fee / reward / interest / dividend / rebase / referral payout
- proxy upgrade / implementation change / ownership transfer / parameter change
- initialization of a proxy, clone, implementation, market, or vault
- external call / delegatecall / multicall / batch execution

Every sink has a **trust boundary** and an **accounting invariant**. A bug exists when an
unprivileged caller can cross the boundary without authorization, make the accounting
invariant false, or cause the sink to use attacker-controlled input or transient state.

**The attack is always a chain:**

`attacker action → precondition or state distortion → vulnerable sink → value created or moved to attacker`

Find the chain, then write down the numbers.

## Flash-loan lens (when atomic capital unlocks the bug)

A flash loan is an **execution mechanism**, not a separate attack class. It lets an
attacker temporarily supply capital inside one transaction and repay it before the
transaction ends. Many bugs in these four classes are *already* free-money bugs and need
no loan; do not force a flash-loan story onto them. Others become much more profitable
or only reachable when capital is temporarily large.

For every candidate, ask:

- **Does the bug need temporary capital at all?** Missing access control, uninitialized
  proxies, unsafe arbitrary calls, signature flaws, and arithmetic errors usually do not.
  Reentrancy, share/LP donation, reward/interest accounting, and balance-threshold
  checks often do.
- **Name the provider, callback, and amount.** Check pool-style `flashLoanSimple` /
  `executeOperation`, vault-style `flashLoan` / `receiveFlashLoan`, constant-product
  pair `swap` with `uniswapV2Call`, concentrated-liquidity `flash` with
  `uniswapV3FlashCallback`, ERC-3156 `flashLoan` / `flashMint`, and callback-variant
  lenders. Verify the lender actually holds the asset at the fork block.
- **Confirm same-transaction fit.** Capital acquisition, state distortion, vulnerable
  sink, extraction, and repayment must all complete before the callback returns (or the
  transaction ends). If a cooldown, snapshot, timelock, or multi-block TWAP blocks this,
  label the attack **capital-locked / multi-block** instead of flash-loan atomic.
- **Subtract every cost.** Loan premium, swap fees on entry and exit, slippage, any
  donation or position cost, gas, and nested-loan fees. Include the cost of locking
  collateral or leaving residual state.
- **Count value once.** Borrowed principal is not profit. Assert the attacker's balance
  after repayment, or net of loan repayment, is greater than before the attack.
- **Respect caps and liquidity.** Per-tx/per-block/per-account caps, borrow caps,
  supply caps, cooldowns, pause states, and the protocol's actual token balance bound
  extraction. Show why the profitable quantity fits or how it can be split/looped.
- **Do not force a flash loan.** Stale config, missing auth, bad signature checks, and
  unvalidated parameters often work directly. An attack that needs multi-block price
  exposure can still be real, but label it lower priority for a flash-loan-focused
  audit.

Provider/callback table, a serviceable PoC skeleton, and flash-loan kill criteria:
[`patterns/flash-loan-execution.md`](patterns/flash-loan-execution.md).

### Fast pattern selector

Use this to jump to the right card, then verify the invariant — never tag by symbol name
alone. The full decision procedure is below; the cards are in `patterns/`.

| What you see in the code | Start with |
|---|---|
| Value-moving/admin function without modifier, missing role, public setter/claim/sweep | **AC01** |
| `initialize`, `init`, proxy/implementation/clone setup, owner/admin unset | **AC02** |
| Arbitrary `call`/`delegatecall`, user-supplied target/calldata, batch/multicall target | **AC03** |
| `transferFrom(from, …)`, public pull/deposit for arbitrary `from`, lingering approval, `permit` | **AC04** |
| `upgradeTo`, `_authorizeUpgrade`, `setImplementation`, ownership transfer, beacon admin | **AC05** |
| `tx.origin`, EIP-2771 trusted forwarder, `_msgSender()`, meta-tx, constructor/caller assumptions | **AC06** |
| `totalAssets`/`totalSupply`, `convertToShares`, `pricePerShare`, LP reserves valuation, donation | **TA01** |
| Share vs asset units, rate/scaling mismatch, decimals differ, stale exchange rate, debt/collateral mix | **TA02** |
| Exponents `1e18`/`1e6`, mul/div order, overflow/unchecked, wrong fee base, `mulDiv` scaling | **TA03** |
| Floor/ceil division, repeated small amounts, share/fee/interest truncation, dust | **TA04** |
| Public/unbounded `mint`, credit without collateral, duplicate mint, supply cap missing | **TA05** |
| Reward index, fee shares, interest accrual, reward claim, rebase/fee-on-transfer accounting | **TA06** |
| External call/transfer before state update, no guard on withdraw/borrow/claim | **RE01** |
| Same state read by another function/contract during callback, guard only on one entrypoint | **RE02** |
| `get_virtual_price`, `pricePerShare`, `convertToAssets`, view read during callback/removal | **RE03** |
| ERC-777/677/1363/721/1155 hook, ETH receive/fallback, lender callback before accounting | **RE04** |
| `nonReentrant` key collision, guard slot overlap, compiler version/optimizer codegen issue | **RE05** |
| Zero address, amount/bounds/deadline/array-length/duplicate checks missing | **IV01** |
| User-supplied swap path/route, arbitrary `to`, pool/token not allowlisted, per-hop min-out | **IV02** |
| `ecrecover`, permit, EIP-712 digest, missing field/nonce/deadline/signer/domain, malleability | **IV03** |
| Valid signature reusable across calls/chains/contracts, nonce or order id not consumed | **IV04** |
| Merkle/proof leaf omits a used field, hash collision, nullifier/replay, root/proof unbound | **IV05** |

---

## Mandatory workflow

Work through the passes in order, but finish all of them. Time-box nothing so tightly
that you skip verification.

### Step 0 — Scope and inventory

- List all contracts in scope and their roles (lending market, vault, DEX/router, bridge,
  staking/rewards, proxy, registry, token, oracle adapter).
- List every **value-moving entrypoint** and every **state-changing entrypoint** that
  affects accounting, authorization, configuration, or external calls.
- List every **asset** accepted (native token, ERC-20, LP/receipt/share token, rebasing or
  fee-on-transfer token, NFT) and every external contract called.
- Note the chain, fork block, compiler versions, proxy/upgrade layout, and any
  config/deployment scripts in the repo.

Output: a short inventory table (contract → role; entrypoint → value/state moved;
caller restriction; external calls).

### Step 1 — Map trust boundaries and accounting invariants

For each value-moving entrypoint, write one row:

| Sink | Caller gate | Inputs validated | State read | State written | External call / transfer | Invariant |
|---|---|---|---|---|---|---|

The invariant is the equation that must remain true, for example:

- `sum(userShares) == totalShares` and `assetsOwed == shares × exchangeRate`
- `totalDebt <= totalCollateralValue × LTV`, and collateral value uses a committed price
- `userBalance` is decremented before any transfer or callback
- Every minted unit is backed by a matching deposit, or supply is capped and authorized
- A valid signature authorizes exactly one action, on one chain, for one verifying contract
- A valid proof commits to every field used to pay out

### Step 2 — Audit authorization and reachability (Pass A: Access Control)

For every entrypoint, ask:

- **Caller gate:** who is allowed? Is the check on `msg.sender`, a role, ownership,
  signature, or a trusted forwarder? Can it be bypassed by a contract, a proxy, a
  constructor, a delegatecall, or `tx.origin`?
- **AC01 missing auth:** any external/public function that moves tokens, mints/burns,
  sets critical config, or calls arbitrary targets without an effective check?
- **AC02 initialization:** are proxy, implementation, clone, market, and vault initializers
  callable once by the intended deployer? Can an attacker initialize again or initialize
  the implementation?
- **AC03 arbitrary call:** can the caller control a call target, calldata, delegatecall,
  or multicall target so the contract acts on its own balance/storage/approvals?
- **AC04 approvals:** can an attacker pull funds from a victim using an existing approval,
  call `transferFrom` with a caller-supplied `from`, or misbind `permit`/allowance?
- **AC05 upgrade/ownership:** can an attacker become owner/admin or upgrade a live proxy,
  implementation, beacon, or clone? Check storage layout and initializer protection.
- **AC06 spoofing:** is `tx.origin` trusted, or does a meta-tx/forwarder `_msgSender()`
  accept an unvalidated appended sender? Can the caller masquerade as a trusted EOA or
  contract?

### Step 3 — Audit accounting and arithmetic (Pass B: Token & Share Accounting)

Trace every amount from input to storage to payout:

- **TA01 share/LP valuation:** what is the exact share price / LP value formula? Can a
  direct transfer/donation, balance mismatch, or spot reserve change inflate or deflate
  it? Are shares minted before or after assets arrive? Is totalAssets based on raw
  `balanceOf`?
- **TA02 rate mismatch:** are shares and assets, scaled and unscaled amounts, or token
  decimals mixed? Is an exchange rate read from a stale or manipulable source? Do
  deposit and redeem use the same units and the same rate? Are debt and collateral
  valued consistently?
- **TA03 arithmetic/decimal:** check every exponent, decimal conversion, fee denominator,
  multiplication/division order, unchecked block, and compiler version. A factor-of-ten
  or double-scaling error is usually visible in a unit test.
- **TA04 rounding:** does floor/ceil direction favor the user on deposit, withdraw,
  mint, redeem, fee, interest, liquidation, or exchange-rate conversion? Can dust be
  harvested by repeated small calls or split positions? Compare dust value to gas.
- **TA05 unbacked/infinite mint:** can any caller mint shares/tokens/rewards/credit
  without matching collateral, exceed a cap, mint twice, or mint before a transfer
  succeeds? Check supply caps, access control, and backing invariants.
- **TA06 fee/reward/interest accounting:** does accrual use the correct principal and
  elapsed time exactly once? Can a flash deposit/stake right before an accrual or
  snapshot capture rewards/interest? Are fee-on-transfer/rebasing tokens accounted for?

### Step 4 — Audit reentrancy and callbacks (Pass C: Reentrancy)

For every external call, token transfer, mint/burn, and ETH send, check ordering and
reentrancy exposure:

- **RE01 classic:** is state updated after the external call? Can the callback reenter
  the same function and see stale balances/allowances/supply?
- **RE02 cross-function/cross-contract:** does another function or another contract read
  shared state during the callback while the first function is mid-update? Is the
  reentrancy guard missing on one entrypoint or only on one contract?
- **RE03 read-only:** during a pool/vault callback or liquidity removal, does a view
  getter (`get_virtual_price`, `pricePerShare`, `convertToAssets`, reserves) report
  transiently distorted state that a third-party lending/liquidation consumer trusts?
- **RE04 token hooks:** can ERC-777/677/1363/721/1155 hooks, ETH `receive`, or lender
  callbacks run before accounting is finalized? Are hook-capable tokens accepted?
- **RE05 guard/compiler:** is the declared guard actually effective in bytecode? Check
  compiler version and known bugs, optimizer/IR settings, guard storage slots, key
  collisions, proxy storage collisions, inheritance overrides, and whether all paths
  are guarded. Test with a mock reentrant caller.

### Step 5 — Audit inputs, paths, signatures, and proofs (Pass D: Input Validation)

For every externally supplied parameter or proof:

- **IV01 parameter validation:** zero address, zero amount, bounds (min/max, LTV, fee,
  duration, slippage), deadline, array length, duplicate entries, token/pool identity,
  chain id, `msg.value`, and state checks (paused, active market). Can a bad value make
  a sink compute the wrong result or pay the wrong party?
- **IV02 path/route:** does a user-supplied path/route/multicall reach a token, pool,
  spender, or recipient the user should not control? Validate endpoints, allowlisted
  intermediates/pools, per-hop min-out, deadline, recipient, and calldata target/selector.
- **IV03 signature verification:** what exact digest is signed? Does it include every
  used field (asset, amount, recipient, nonce, deadline, chain id, verifying contract,
  function/order type)? Does `ecrecover` reject zero/invalid signers? Is signature
  malleability, ERC-1271 revert, threshold/duplicate signer, or domain separation
  handled?
- **IV04 replay:** is the nonce/order id consumed atomically before external calls? Can
  the same signature be used again, cross-function, cross-contract, or cross-chain?
- **IV05 hash/Merkle/proof coverage:** does the verified leaf/root commit to every field
  used for payout, and is the proof bound to chain/contract/action? Check
  `abi.encodePacked` collisions, duplicate leaves, missing nullifier/replay guard, and
  inclusion-vs-exclusion mistakes.

### Step 6 — Feasibility economics (mandatory before reporting)

Write the attack economics for each candidate:

```
attacker_cost = loan_premium + swap_fees_round_trip + slippage
                + donation_or_collateral_cost + gas + any lockup cost
attacker_gain = value_extracted_in_attacker_asset
                (capped by protocol_liquidity, victim_allowance, supply/borrow caps)
net_profit    = attacker_gain - attacker_cost
```

State explicitly:

- **Source of funds:** attacker's own capital, victim allowance, or flash loan. If a
  loan is needed, name provider/callback/asset/amount and verify availability.
- **Atomicity:** can every step complete in one transaction/callback before repayment?
  If not, label it multi-block/capital-locked and explain persistence/additional cost.
- **Caps and liquidity:** protocol token balance, market liquidity, per-tx/per-block caps,
  borrow/supply caps, minimum/maximum amounts, cooldowns, pause states, allowlists.
- **Repeatability:** can the attack loop, split accounts, or repeat across blocks? Does
  each iteration cost more gas than it extracts?
- **Preconditions:** token transferability, listing/active state, victim approvals,
  signature availability, proxy state, permissions, timing.

If the math is not profitable in the realistic state, label it **not exploitable** and
say why — do not pad the report.

### Step 7 — Prove it with a Foundry test

For each profitable candidate, write a fork test against the pre-exploit fork or a
realistic fork state:

```solidity
// test/Exploit.t.sol
contract ExploitTest is Test {
    function setUp() public {
        vm.createSelectFork(vm.envString("RPC_URL"), FORK_BLOCK);
        // attach target, token, attacker contract; fund attacker
    }

    function testExploit() public {
        uint256 before = token.balanceOf(address(this));
        // 1. acquire any temporary capital (flash loan or own funds)
        // 2. cross the trust boundary / distort state / trigger callback
        // 3. call the vulnerable sink
        // 4. unwind and repay any loan
        assertGt(token.balanceOf(address(this)), before, "no net profit");
    }
}
```

For a flash-loan attack, implement the real lender callback (`executeOperation`,
`onFlashLoan`, `uniswapV2Call`, `uniswapV3FlashCallback`, etc.), unwind inside the
callback, repay principal + premium, and assert net profit after repayment. A minimal
flash-loan skeleton is in [`patterns/flash-loan-execution.md`](patterns/flash-loan-execution.md).
A test that actually moves value is the only proof. If RPC/Foundry is unavailable in
your environment, write the complete test anyway and mark the finding as
**pending fork verification**.

### Step 8 — Kill false positives, then report

Before writing a finding, answer the kill questions:

- **Authorization:** is the function actually protected by a correct modifier, role,
  or upstream contract? Does the attacker need a role they cannot obtain?
- **Reachability:** is the market active, asset listed, proxy initialized by the legit
  deployer, token transferable, path reachable by an unprivileged account?
- **Accounting:** does the state update already happen before the external call? Is
  the guard effective and covering all entrypoints? Does the accounting use internal
  balances or trusted signed amounts rather than raw `balanceOf`/spot state?
- **Inputs:** is the parameter validated downstream or constrained by an immutable
  allowlist? Does the signature bind every field and consume a nonce? Does the proof
  commit to the payout fields?
- **Economics:** does value actually exceed cost, caps, and gas? Is the protocol's
  balance/allowance enough? Is the bug only self-harm or only a view helper?
- **Atomicity:** does a cooldown/lock/timelock/multi-block snapshot block the attack?
  If so, label it correctly rather than claiming atomic exploitability.

Then report using the template:

```
## Finding <n>: <short title>
- Pattern: <primary card ID> (and cross-tags)
- Severity: Critical / High / Medium
- Confidence: Confirmed (PoC passes) / Likely (code + math) / Hypothesis
- Affected: contract.function, asset/market, chain
- Root cause: one paragraph — the invariant violated and why the code violates it
- Attack path: numbered steps (precondition → authorization/bypass or state distortion → sink → extraction → repayment)
- Economics: cost vs gain, caps, liquidity, atomicity
- PoC: test path + command; result
- Fix: concrete change (with safe snippet)
```

---

## Priority checklist (do these in order if time is short)

1. **All privileged value-moving functions** (AC01/AC05): missing role/owner checks,
   unprotected setters, upgrade functions, public sweep/claim.
2. **Initializers on proxies/implementations/clones** (AC02).
3. **Arbitrary call/delegatecall/multicall and approval pulls** (AC03/AC04).
4. **Signature/proof input boundaries** (IV03/IV04/IV05) — free-money drains often.
5. **Share/LP price and donation paths** (TA01) and exchange-rate/decimals (TA02/TA03).
6. **Reentrancy ordering and cross-function state** (RE01/RE02/RE04).
7. **Read-only reentrancy view consumers** (RE03).
8. **Unbacked mint and fee/reward/interest accounting** (TA05/TA06).
9. **Rounding/dust and parameter checks** (TA04/IV01).
10. **User-supplied path/route validation** (IV02) and caller spoofing (AC06).
11. **Guard/compiler effectiveness** (RE05) when other reentrancy paths are guarded.

---

## Grep seed list (Solidity/EVM; adapt for Rust/Move/Cairo)

```bash
# access control / upgrades / init
rg -n "onlyOwner|onlyRole|hasRole|AccessControl|Ownable|tx\\.origin|_msgSender|isContract|initialize|initializer|reinitializer|upgradeTo|upgradeToAndCall|_authorizeUpgrade|setImplementation|transferOwnership|acceptOwnership|delegatecall|multicall|execute|sweep|rescue|withdraw|mint|burn" src
# approvals / arbitrary calls / callbacks
rg -n "transferFrom|safeTransferFrom|approve\\(|permit\\(|allowance|call\\{|call\\(|functionCall|exactInput|exactOutput|swapExact|path\\[|route|recipient|to\\b" src
# accounting
rg -n "totalAssets|totalSupply|balanceOf\\(|getReserves|convertToShares|convertToAssets|previewDeposit|previewRedeem|pricePerShare|exchangeRate|get_virtual_price|totalDebt|totalCollateral|accrued|accrue|reward|fee|feeOnTransfer|decimals\\(|1e18|1e6|1e27|1e36|mulDiv|unchecked|round" src
# reentrancy / hooks
rg -n "nonReentrant|ReentrancyGuard|_status|reentrancy|tokensReceived|tokensToSend|onTokenTransfer|onTransferReceived|onERC721Received|onERC1155Received|receive\\(|fallback\\(|\\.transfer\\(|\\.send\\(|call\\{value" src
# signatures / proofs
rg -n "ecrecover|ECDSA|SignatureChecker|isValidSignature|EIP712|DOMAIN_SEPARATOR|nonce|deadline|chainid|verify|Merkle|merkle|keccak256|abi\\.encodePacked|root|proof|leaf|nullifier" src
```

Also inspect `script/`, `deploy/`, `config/`, JSON/TS configs, and README/docs for role
assignments, proxy admin ownership, token lists, allowances, and initializer calls.

---

## Common failure modes (avoid these)

- **Stopping at the first bug.** Keep going through all four passes.
- **Trusting modifiers or names.** A function named `safeWithdraw` or a modifier present
  in source but not applied on the deployed path is not evidence; check bytecode and
  storage where relevant.
- **Assuming admin-only means safe.** Check whether admin is an uninitialized proxy, a
  public governance executor, a spoofable forwarder, or an unprotected implementation.
- **Confusing shares with assets.** Normalize decimals and units explicitly; write the
  invariant equation before judging.
- **Forgetting the first-depositor / donation path.** Raw `balanceOf` and empty-vault
  rounding are classic share-inflation entrypoints.
- **Missing cross-function reentrancy.** A guard on `withdraw` does not protect
  `claim`/`deposit`/`liquidate` if they share state and lack the guard.
- **Trusting a view.getter during a callback.** `get_virtual_price`/`pricePerShare` can
  be transiently wrong while a pool or vault is mid-withdrawal.
- **Assuming tokens are standard.** ERC-777/677/1363 hooks, fee-on-transfer, rebasing,
  and return-value-less tokens change accounting and reentrancy behavior.
- **Forgetting input binding.** A signature or proof is only as strong as the fields,
  domain, nonce, and chain id it commits to.
- **No economics or no PoC.** "Can be bypassed" without numbers and a passing test is a
  hypothesis.

---

## Package contents (blind distribution)

This package is self-contained: `AGENTS.md` + `patterns/`. It contains mechanism guidance
only; no external reference library or lookup is required in a blind audit workspace.

- [`patterns/README.md`](patterns/README.md) — all 22 cards, priority order.
- [`patterns/flash-loan-execution.md`](patterns/flash-loan-execution.md) — flash-loan
  providers/callbacks, atomic attack pass, pattern relevance, PoC skeleton, kill criteria.
- [`patterns/protocol-discovery.md`](patterns/protocol-discovery.md) — live DefiLlama
  target search, code triage, and confidence ranking (only on explicit request).
- `patterns/AC01-…` … `AC06-…` — Access Control cards.
- `patterns/TA01-…` … `TA06-…` — Token & Share Accounting cards.
- `patterns/RE01-…` … `RE05-…` — Reentrancy cards.
- `patterns/IV01-…` … `IV05-…` — Input Validation cards.
