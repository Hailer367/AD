# IV01 — Missing Input / Parameter Validation

**Core invariant:** Every externally supplied parameter that influences a value-moving
path must be validated against explicit invariants: non-zero addresses/amounts, bounds
(min/max, LTV, fee, duration, slippage), deadline, array lengths, duplicate entries,
correct token/pool/market identity, chain id, `msg.value`, and active/paused state. A
caller must not be able to make a sink compute or pay the wrong thing by passing an
unexpected value.

**One-line test:** Is there an unvalidated user-controlled parameter (zero address,
zero/too-large amount, out-of-range config, expired deadline, mismatched array lengths,
duplicate entries, wrong token/pool/market, wrong chain, missing active check) that can
make a value-moving function misbehave, mispay, bypass a cap, or brick/liquidate state?

**Priority:** High. Missing validation is broad and often directly exploitable (zero
recipient burns funds, arbitrary token/pool points to attacker contract, missing
deadline enables stale execution, duplicate entry double-claims).

**Flash-loan lens:** Usually **not needed** — bad parameters often directly drain or
misallocate value. A loan may matter if the exploit requires an amount/balance threshold
(e.g., minimum deposit/borrow) or if the invalid input enables a swap/route trade of
flash-funded size. Report the validation root cause; do not force a loan story.

---

## Mechanism

1. A function accepts parameters from `msg.sender` or calldata and forwards them into a
   sink (transfer, mint, swap, borrow, approve, external call, config write) without
   validating one or more invariants:
   - **Zero address/amount:** recipient `address(0)` burns/blackholes funds; amount 0
     creates weird state or bypasses fee/min checks; token `address(0)`.
   - **Bounds missing:** fee/LTV/liquidation threshold/leverage/duration not bounded;
     extraordinarily large or small values bypass caps or cause mispricing.
   - **Deadline/slippage missing:** stale pending transactions execute at a bad price or
     after market changes; `minOut`/`maxIn` can be zero.
   - **Array inconsistency:** token/amount/recipient/path arrays with mismatched lengths,
     duplicates, empty arrays, or indexes out of bounds; batch claims/transfers process
     duplicates or truncate.
   - **Identity/state:** user-supplied token/pool/market/oracle not checked against the
     registered set; paused/inactive market still operable; wrong chain id accepted.
   - **Value checks:** `msg.value` not matched to required amount; function payable when
     it should not be; missing refund/accounting.
   - **Ordering/duplicate:** parameter not recorded as used, allowing replay or
     double-processing; invalid phase/epoch accepted.
2. Attacker chooses the invalid value to reach a favorable branch, misdirect a payout,
   get extra shares/tokens, bypass a cap, or cause another user's operation to use an
   attacker-influenced parameter.
3. The sink executes on the invalid state; value moves to attacker or is destroyed /
   trapped to attacker's advantage.

## Variants

| Variant | What to look for |
|---|---|
| Zero/incorrect recipient | No `to != address(0)` check; payout sent to zero or attacker-controlled recipient; self-referral/self-liquidation |
| Zero/min/max amount | No `amount > 0`; no max cap; dust/first-deposit edge; amount exceeding balance/cap |
| Config bounds | Fees/LTV/liquidation bonus/leverage/duration/rate unvalidated; huge value bypasses limits or breaks downstream math |
| Missing deadline/slippage | Swap/mint/withdraw with no `deadline` and/or `minAmountOut = 0`; stale tx executes |
| Array length/duplicate | `tokens.length != amounts.length`; duplicate token/pool entries in batch processed twice; empty arrays skip checks |
| Token/pool identity | User-supplied token, pool, market, oracle, or router isn't checked against registry/whitelist |
| State/phase checks | Paused market, inactive asset, wrong epoch/phase, uninitialized config still allows calls |
| `msg.value` mismatch | Payable path doesn't verify sent value equals required amount; excess trapped or underpayment accepted |
| Missing chain/domain | Cross-chain message or signature accepts wrong chain/domain (cross-tag IV03/IV05) |

## Where to look

```
rg -n "function .*\\((address|uint|bytes|bool|.*\\[\\])" src
rg -n "require\\(|if \\(|revert|modifier|whenNotPaused|nonReentrant|valid" src
rg -n "address\\(0\\)|amount > 0|minAmount|maxAmount|slippage|deadline|length|duplicate|msg\\.value|paused|active" src
```

Read every externally callable function signature and trace each parameter to its sink.
Look for checks that exist on one overload but not another, or only in a front-end.

## Audit questions

1. **List every parameter and its invariant:** address non-zero/registered? amount > 0
   and within cap? array lengths equal and entries unique? timestamp deadline valid?
   fee/LTV/leverage bounded? token/pool/market in the correct registry?
2. **Where is validation enforced?** On-chain in the target contract, or only in a
   router/front-end? Can an attacker call the target directly to bypass front-end checks?
3. **What happens with boundary values?** zero, one, max uint, amount > balance, duplicate
   array entries, empty array, mismatched lengths, expired deadline, equal sender/
   recipient, self-referral, token == msg.sender.
4. **Can an invalid parameter redirect a payout?** Recipient, swap output `to`, fee
   recipient, referral address, liquidation receiver, order receiver.
5. **Can it bypass a cap/fee/limit?** Cap comparison with zero/wrong value, fee set to
   max/zero, LTV above 100%, liquidation bonus huge, duration zero causing immediate
   unlock.
6. **Is state checked before action?** Paused/inactive market, asset disabled, market
   not listed, phase/epoch expired, chain/domain valid.
7. **What is the exploit value?** Direct payout misdirection, excess mint/borrow, fee
   avoidance, double-claim, or blocking/griefing with economic loss.

## Feasibility checklist

```
gain = value_misdirected_or_excess_minted_or_fee_avoided
cost = gas (+ flash_fee if a minimum/balance threshold requires borrowed capital)
net  = gain - cost
```

- Pass the invalid value through the real entrypoint on a fork and observe the sink's
  effect (balance changes, state writes, recipient). Do not rely on code reading alone.
- Verify no downstream validation (router, adapter, registry) rejects the value before
  the sink; if calling through a router enforces a check, test direct contract calls.
- Check caps, paused states, and available liquidity; quantify the bounded gain.
- If a minimum deposit/borrow or amount threshold blocks direct exploitation, determine
  whether flash capital can satisfy it and be repaid from the gain in one transaction.
- For griefing/DoS-only issues without direct profit, label severity carefully and show
  concrete victim impact.

## Vulnerable vs safe

```solidity
// VULNERABLE — no recipient/amount/deadline/identity validation
function swap(address tokenIn, uint256 amountIn, address to) external {
    IERC20(tokenIn).transferFrom(msg.sender, address(this), amountIn);
    uint256 out = _swap(tokenIn, outToken, amountIn); // uses spot/zero minOut
    IERC20(outToken).transfer(to, out);
}

// SAFE — explicit validation at the boundary
function swap(
    address tokenIn,
    uint256 amountIn,
    uint256 minOut,
    uint256 deadline,
    address to
) external {
    require(block.timestamp <= deadline, "expired");
    require(to != address(0), "to");
    require(amountIn > 0, "amount");
    require(isSupported[tokenIn], "token");
    require(outToken != tokenIn, "same token");
    IERC20(tokenIn).safeTransferFrom(msg.sender, address(this), amountIn);
    uint256 out = _swap(tokenIn, outToken, amountIn);
    require(out >= minOut, "slippage");
    IERC20(outToken).safeTransfer(to, out);
}
```

For batch functions, require equal array lengths, reject duplicates, and bound array
length; for config setters, enforce min/max with role checks (cross-tag AC01); for
cross-chain, validate chain id/domain.

## Fix patterns

- Validate every external parameter at the public boundary: non-zero addresses/amounts,
  min/max bounds for config values, `block.timestamp <= deadline`, `out >= minOut`,
  array length equality and uniqueness, limits on array sizes, token/pool/market
  allowlists, correct chain/domain/epoch/phase, and `msg.value` matching.
- Do not rely on front-end or router checks; enforce in the contract that holds value.
- Use bounded types/constants for fees/LTV/leverage and check invariants like `ltv <=
  MAX_LTV`, `fee <= MAX_FEE`, `minOut > 0` where appropriate.
- Reject self-referential/zero recipients if they can destroy or misallocate value; use
  `SafeERC20` and check token addresses are contracts.
- Add fuzz/boundary tests for zero, max, duplicate arrays, mismatched lengths, expired
  deadline, unsupported token, paused state, and direct calls bypassing routers.

## Common false positives

- Validation happens in an upstream trusted contract that always calls this function with
  validated inputs, and the function is not externally reachable otherwise; verify the
  call graph and whether the target can be called directly.
- The unvalidated parameter only affects the caller's own funds/position and cannot move
  another user's or protocol's value.
- The function is view/pure or only emits events with no state/value effect.
- A missing explicit `require` is effectively enforced by an immutable type/registry/
  arithmetic invariant (e.g., token address comes from an immutable, arrays are generated
  internally and bounded).
- An aggressive bound/deadline is intentionally optional for a permissionless keeper whose
  worst case is bounded and non-extractive; verify the economics and no misdirection.
