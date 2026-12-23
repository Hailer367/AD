# TA04 — Rounding / Precision

**Core invariant:** Division and fixed-point conversion must round in the protocol's
favor on every state transition, and no user should be able to extract value by
splitting, repeating, or choosing amounts that exploit truncation/rounding direction.
Dust extraction must be bounded and uneconomical versus gas/caps.

**One-line test:** Does any share/asset conversion, fee, interest, liquidation, reward,
or exchange-rate calculation truncate in a direction that favors the caller, and can the
caller repeat or split calls (or choose a specific amount) to accumulate more value than
fees/gas?

**Priority:** Medium-High. Often small per call, but can become critical when scaled by
loops, large exchange rates, or combined with flash-supplied capital.

**Flash-loan lens:** **Conditional.** Flash loans can cross minimum-size thresholds,
supply the capital for many iterations in one transaction, or combine with a
rounding-favorable exchange rate. Compare dust per iteration × iterations against gas,
loan premium, and caps. If the exploitable amount is 1 wei per call and gas is above
dust, it is not a finding. If rounding error scales with position size (not just 1 wei),
it may be atomic and worth large capital.

---

## Mechanism

1. A calculation divides before/without rounding up where the protocol should receive
   the rounded-up amount:
   - share mint rounds **up** (user gets more shares than assets provided) or asset payout
     rounds **up** (user receives more assets than shares burned);
   - fee/reward/interest calculation rounds **down** to zero or to a lower amount on the
     user's obligation;
   - exchange-rate conversion truncates the protocol's claim on deposit/borrow/repay;
   - liquidation collateral seized rounds up while debt repaid rounds down, or debt
     accrual rounds down per second.
2. Attacker picks amounts where the remainder is largest, or splits one large action into
   many small actions to collect the rounding dust each time. In share/asset systems,
   repeated deposit/withdraw cycles can compound rounding in the attacker's favor.
3. The attacker ends with more assets or less debt than fair math; impact depends on dust
   size, iteration count, gas, and whether the error scales with amount.

## Variants

| Variant | What to look for |
|---|---|
| Share mint/redeem rounding | `shares = assets * supply / totalAssets` floors (ok) vs rounds up (bad); `assets = shares * totalAssets / supply` rounds up (bad) |
| Splitting deposits/withdrawals | Per-call rounding favor × many tiny calls; minimum amount missing or too low |
| Interest accrual truncation | Per-second index rounds down; repeated borrow/repay or long time with large principal |
| Fee rounding | Fee computed with floor on small amounts (fee=0) then repeated; protocol fee shares minted with wrong rounding |
| Liquidation rounding | Collateral seized rounds up, debt repaid rounds down, bonus truncation |
| Reward distribution | `rewardPerShare` floor leaves dust; last claimant or repeated claim exploits remainder |
| Fixed-point precision loss | Dividing by a large rate before multiplying; tiny exchange rate/decimals yields 0 or 1 unit mispricing |
| Round-trip cycles | deposit→redeem or borrow→repay yields ≥ input by 1+ unit, repeatable without net cost besides gas |

## Where to look

```
rg -n "mulDiv|/ totalSupply|/ totalAssets|\\* totalAssets|\\* totalSupply|/ 1e|\\* 1e" src
rg -n "accrue|interest|fee|reward|share|preview|convert|round|ceil|floor" src
rg -n "minAmount|minimum|MIN_|dust|require\\(.*> 0|== 0" src
```

Enumerate every division in value paths and determine its rounding direction. Check
whether OpenZeppelin Math rounding modes (`Floor`, `Ceil`) are explicitly chosen and
consistent. Test deposit→redeem and borrow→repay round trips with fuzzing.

## Audit questions

1. **Which direction does each division round?** For protocol safety: share mint should
   round down (fewer shares to user), asset withdraw down (less returned), debt/interest
   up (more owed), fees up (protocol gets at least fair fee). Identify any reversal.
2. **Is the rounding error bounded and in whose favor?** 1 wei vs 1 whole unit; does it
   scale with input size or with the number of calls?
3. **Can the operation be repeated?** Is there a deposit/withdraw/borrow/repay/claim
   cycle with no fee/cooldown/lock that leaves the attacker up by even 1 unit? Can it be
   looped in one transaction?
4. **Can the attacker split or choose amounts?** Minimum deposit/withdraw/borrow amounts,
   per-tx caps, and dust thresholds can make repeated rounding unprofitable; verify their
   actual units and values.
5. **Exchange-rate amplification:** In low-decimal or high-share-price systems, a 1-wei
   truncation can be worth much more in underlying assets. Check `decimalsOffset`, share
   price magnitude, and token decimals.
6. **Round-trip invariants:** Does `redeem(deposit(x)) <= x` and
   `repay(borrow(x)) >= x` hold for all reachable x? Fuzz small, large, and boundary
   values.
7. **Flash-loan relevance:** Does capital scale the rounding gain, or only enable
   thresholds/loops? Do the numbers survive gas/premium?

## Feasibility checklist

```
gain_per_call = assets_received - fair_assets_for_shares (or excess_shares * share_price)
calls_needed  = target_profit / gain_per_call
cost          = calls * gas + fees + flash_fee (if any) + slippage
net           = gain_per_call * calls - cost
```

- Calculate exact dust per call in the smallest unit and convert to underlying value.
- Check gas cost: a 1-wei exploit repeated thousands of times is usually non-profitable
  unless gas is negligible or the dust scales with a large share price.
- Check whether the protocol's internal accounting pushes losses elsewhere (e.g., other
  depositors) or whether the attacker can withdraw the gain from real liquidity.
- If a flash loan is used, include premium and ensure the gain can repay the full
  principal + premium in the same tx; loop caps/gas may block.
- If rounding requires a victim or a later state change, label it accordingly and verify
  the realistic trigger.

## Vulnerable vs safe

```solidity
// VULNERABLE — asset payout rounds up; depositor gets 1 extra unit per redeem
function redeem(uint256 shares) external returns (uint256 assets) {
    assets = Math.mulDiv(shares, totalAssets(), totalSupply(), Math.Rounding.Ceil);
    _burn(msg.sender, shares);
    asset.transfer(msg.sender, assets);
}

// SAFE — mint down, redeem down, debt/fees up
function redeem(uint256 shares) external returns (uint256 assets) {
    assets = Math.mulDiv(shares, totalAssets(), totalSupply(), Math.Rounding.Floor);
    require(assets > 0, "zero assets");
    _burn(msg.sender, shares);
    asset.safeTransfer(msg.sender, assets);
}
function previewWithdraw(uint256 assets) public view returns (uint256 shares) {
    return Math.mulDiv(assets, totalSupply(), totalAssets(), Math.Rounding.Ceil);
}
```

Use `Math.mulDiv` with explicit `Rounding.Floor`/`Ceil`; check every fee and interest
formula so the protocol never loses the fractional unit. Virtual shares can also absorb
rounding dust; minimum deposit/withdraw prevents 1-wei loops.

## Fix patterns

- Choose and document rounding direction per formula: protocol-favorable rounding on
  every mint/burn/pay/charge transition; round debt and fees up, payouts and shares to
  users down.
- Use OpenZeppelin `Math.mulDiv(..., Rounding)` instead of raw `/`; avoid division before
  multiplication.
- Enforce minimum deposit/withdraw/borrow/repay amounts and dust thresholds where
  appropriate; charge a fixed fee that exceeds rounding dust if repeated tiny calls are
  possible.
- Maintain internal accounting and invariant tests: `totalAssets >= sum of user
  entitlements`, `redeem(deposit(x)) <= x` after fees, `repay(borrow(x)) >= x`.
- Add fuzz tests across decimals, share supply, exchange-rate magnitudes, and boundary
  inputs; assert the protocol never loses value to rounding.

## Common false positives

- The apparent favorable rounding is bounded to 1 wei and gas/minimum amounts make
  repetition strictly unprofitable; show the gas vs. dust calculation.
- Rounding actually favors the protocol on the critical side (mint down, redeem down,
  debt up) even if a view/preview helper rounds differently.
- A fee, cooldown, or minimum amount prevents the round trip/loop, and a single call's
  gain is bounded and below gas.
- The function is a view/preview helper with no state change or payout.
- Virtual shares or internal accounting absorb the residual so other users/protocol do
  not lose assets (verify the actual balance delta, not just the formula).
