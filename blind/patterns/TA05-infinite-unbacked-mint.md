# TA05 — Infinite / Unbacked Mint

**Core invariant:** Every minted unit (shares, LP tokens, receipt/stable/reward tokens,
debt/credit) must be backed by matching deposited collateral/assets or authorized within
a hard supply cap. No unprivileged caller may mint without backing, mint beyond cap, mint
twice for one deposit, or mint before the backing transfer succeeds.

**One-line test:** Can an attacker call a mint/issue/credit path without depositing
backing, trigger the same deposit to mint multiple times, mint more than the supply cap,
or mint shares/rewards against a stale/unchecked balance or oracle value?

**Priority:** Highest. Unbacked mint creates value from nothing; if the token is
redeemable or accepted by the protocol, it drains real assets.

**Flash-loan lens:** **Strong / conditional.** A flash loan can satisfy a temporary
collateral/balance requirement, fund a reentrant mint, or provide the valuation base
for a mint formula; then the attacker mints/redeems in the same transaction and repays.
Check whether the mint condition is balance-based, price-based, or callback-based, whether
the minted token can be redeemed for real assets, and whether supply/borrow caps or
cooldowns stop atomic exploitation. Many unbacked-mint bugs need only a direct call, so
do not force a loan.

---

## Mechanism

1. A mint path lacks an authorization check, a backing check, or a one-time guard:
   - public `mint`/`issue`/`credit` with no role check (cross-tag AC01);
   - deposit mints shares before `transferFrom` succeeds, or doesn't verify the received
     amount, so a failing/fee-on-transfer/reentrant token lets multiple mints occur;
   - `mint` computes shares from a manipulable oracle/balance (donation/spot price), so
     flashing or donating inflates minted amount;
   - a reward/interest path mints tokens based on a formula without backing or cap;
   - a loop/array accepts duplicate entries and mints per entry;
   - a signature/proof path mints to the same claim multiple times (cross-tag IV04/IV05);
   - supply cap check is missing, uses wrong units, or is done after mint; integer/decimal
     error over-mints.
2. Attacker acquires the unbacked units and sells/redeems them into the protocol's
   liquidity or a market, leaving insolvency.

## Variants

| Variant | What to look for |
|---|---|
| Public/unprotected mint | `mint(address to, uint256 amount)` without role/modifier; mint exposed via a public helper |
| Mint before backing | `_mint`/`transfer` order allows callback/deposit failure; no balance-delta verification for fee-on-transfer tokens |
| Duplicate mint | Same deposit/order/array entry processed twice; missing "processed" flag or nonce; batch loop with duplicate IDs |
| Unbacked reward/interest mint | Minting rewards from formula with no funding/emission cap; interest shares minted without matching borrower debt |
| Oracle/manipulated mint | Mint amount depends on spot price, raw balance, or manipulable exchange rate; flash/donate to inflate |
| Supply cap bypass | Cap absent, checked before mint with wrong value, per-transaction cap bypassed by looping/splitting |
| Share mint in reentrancy | Callback between asset transfer and share mint reenters and mints again (cross-tag RE01/RE04) |
| Clone/market uninitialized mint | New market/vault created with attacker-controlled parameters and mint rights (cross-tag AC02) |
| Bridge/cross-chain mint | Message/proof validation missing or replayable; mint on destination without burn/lock proof (cross-tag IV05) |

## Where to look

```
rg -n "_mint\\(|mint\\(|issue\\(|credit\\(|totalSupply|supplyCap|maxSupply|cap\\b" src
rg -n "transferFrom|safeTransferFrom|_mint\\(|mint\\(" src
rg -n "function .*mint|function .*deposit|function .*stake|function .*claim|function .*bridge" src
rg -n "processed|executed|nonce|orderId|fulfilled|minted\\[" src
```

Trace every mint from input to backing: what assets/collateral entered the system before
the mint, where are they held, can that backing be withdrawn/duplicated, and who can
trigger it? Also check external mintable token contracts that trust this protocol as a
minter.

## Audit questions

1. **Who can call mint/credit?** Is there a role/owner check? Does an unprivileged path
   reach a mint indirectly through deposit/stake/reward/claim? Can initialized/uninitialized
   markets be minted?
2. **What backs the minted units?** Verify the asset transfer amount actually received
   (balance delta), not just the requested amount; ensure the backing cannot be removed
   or counted twice.
3. **Ordering and reentrancy:** Does the mint happen before or after the backing transfer
   and state update? Can a callback (ERC-777/677, native receive, lender callback) reenter
   before the mint counter/flag updates?
4. **Duplicate/replay:** Can the same deposit/claim/message/order be executed twice via a
   loop, duplicate array entries, missing nonce/processed mapping, or replayable
   signature/proof?
5. **Supply cap and decimals:** Is there a hard cap and role gate? Is the cap checked
   against the correct unit before minting? Can the cap be bypassed by splitting or by
   overflowing?
6. **Price/balance dependence:** Does mint amount depend on a manipulable price, raw
   balance, share price, or exchange rate? Can flash capital/donation inflate the mint?
7. **Redemption path:** Where can unbacked tokens be redeemed/sold, and how much real
   liquidity is available? Is the token accepted as collateral or for debt repayment?
8. **Can the attacker repay any flash loan from the proceeds?** Is the sequence atomic?

## Feasibility checklist

```
mintable_units = units_minted_without_backing (bounded by cap/loop count/protocol liquidity)
gain = redeemable_value(mintable_units) + collateral_borrow_value
cost = backing_required (if returned) + fees + flash_fee + gas + swap slippage
net  = gain - cost
```

- Show the exact state/inputs that allow minting without or beyond backing; compute the
  maximum mintable in one call and via loops.
- Verify the token has a liquid redemption/sale path or protocol acceptance; worthless
  unbacked units are not a finding.
- Check supply caps, borrow caps, per-account limits, deposit/withdraw fees, cooldowns,
  and pause state; show whether the attack bypasses them or fits within them.
- If a flash loan is needed for a balance/oracle check, verify the loan can be repaid
  from the extracted assets in the same callback/transaction.
- Test on a fork with real token balances and actual redeem behavior, not just mint
  success.

## Vulnerable vs safe

```solidity
// VULNERABLE — mints before verifying backing, no cap/role; callback/reentrancy can duplicate
function deposit(uint256 assets) external returns (uint256 shares) {
    shares = assets * 1e18 / price;
    _mint(msg.sender, shares);                      // minted before assets arrive
    asset.transferFrom(msg.sender, address(this), assets);
}

// SAFE — checks-effects-interactions, balance-delta accounting, cap, minimum
function deposit(uint256 assets) external nonReentrant returns (uint256 shares) {
    require(assets > 0, "amount");
    uint256 before = asset.balanceOf(address(this));
    asset.safeTransferFrom(msg.sender, address(this), assets);
    uint256 received = asset.balanceOf(address(this)) - before;
    shares = _convertToShares(received, false);
    require(shares > 0, "zero shares");
    require(totalSupply() + shares <= supplyCap, "cap");
    _mint(msg.sender, shares);
}
```

For a mintable stable/reward token, require an authorized minter role, enforce an
emission/supply cap, and verify backing (collateral deposited, debt created, burned/locked
on source chain) before minting.

## Fix patterns

- Gate every privileged mint/credit with `AccessControl`/ownership; expose only
  purpose-built user functions that mint *after* verifying backing.
- Follow checks-effects-interactions: measure received balance delta, update processed/
  nonce/order flags, then mint; protect callbacks with `nonReentrant` where hooks are
  possible.
- Enforce a hard `maxSupply`/emission schedule checked before mint in the same units;
  bound per-tx/per-account mint; prevent duplicate processing with unique IDs.
- Remove manipulable spot/balance inputs from mint formulas; use committed internal
  accounting and audited price sources.
- For bridge/cross-chain mints, require cryptographic proof of burn/lock on the source
  and prevent replay (cross-tag IV03–IV05).
- Add tests/invariants: `totalSupply <= backing + explicitly authorized unbacked cap`;
  attempt double-deposit, reentrant deposit, duplicate batch entry, cap-boundary mint,
  and fake/fee-on-transfer tokens.

## Common false positives

- Mint is guarded by a correctly configured role/multisig and the role cannot be acquired
  via another bug.
- A seemingly public mint is actually only callable by a trusted token/pool contract
  (`msg.sender` check) that itself verifies backing; verify that upstream contract.
- The minted unit is non-transferable/non-redeemable accounting points with no value path
  (still check if it affects governance/rewards/collateral).
- The cap or deposit ordering already prevents duplicate/unbacked mint; verify balance
  deltas and reentrancy guard actually protect the path.
- Unbacked units can only be minted by the protocol in a documented insolvency/emission
  design with an explicit cap and no instant redeem path (assess economic impact).
