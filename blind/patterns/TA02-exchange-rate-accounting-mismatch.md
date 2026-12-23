# TA02 — Exchange-Rate / Accounting Mismatch

**Core invariant:** Every deposit, withdraw, mint, redeem, borrow, repay, liquidation,
and reward calculation must use consistent units (shares vs assets, token decimals,
scaled vs unscaled amounts, debt vs collateral) and a rate that is current and same for
both sides of the operation. An exchange rate or accounting state changed on one path
must be reflected before another path consumes it.

**One-line test:** Does any value-moving formula mix shares and assets, token decimals,
scaled and unscaled balances, two different exchange rates, debt and collateral sides, or
stale/updated-later accounting, so one party receives more (or owes less) than the true
conversion?

**Priority:** High. A units or rate mismatch is often a repeatable per-transaction
arbitrage that can be amplified with capital.

**Flash-loan lens:** **Conditional / strong** when the mismatch produces a per-call
gain or arbitrage between two conversion paths. Flash loans can amplify the size of a
single deposit/withdraw/borrow or loop the mismatch, provided no cooldown/snapshot blocks
it. Compute per-unit gain × loops/capital vs. loan premium, swap fees, caps, and gas.
If the rate comes from a stale admin/keeper update, a loan usually does not help — report
the root cause directly.

---

## Mechanism

1. Two paths use inconsistent conversion logic:
   - deposit mints shares using live `totalAssets/totalSupply` but redeem burns using a
     cached rate (or vice versa);
   - an LST/restaking receipt token is treated as 1:1 with its underlying while the
     protocol also has an exchange rate, or the rate is applied twice;
   - token A has 6 decimals and token B has 18, and one side subtracts/adds decimals
     incorrectly;
   - collateral is valued in USD with one oracle/decimals while debt uses another, or
     debt accrues to a different index than collateral;
   - an exchange rate is updated after a user-facing operation, or the preview function
     and actual mutation disagree.
2. Attacker chooses the side of the mismatch that receives the favorable unit/rate
   (e.g., deposit when shares are overvalued, withdraw when assets are undervalued; or
   borrow when debt is undercounted).
3. Repeat/extract until the pool's balance, cap, or rate converges; unwind if temporary
   state was used.

## Variants

| Variant | What to look for |
|---|---|
| Shares vs assets confusion | Formula mixes `totalSupply` with asset amount without conversion; `preview*` differs from actual mint/redeem |
| Decimal scaling mismatch | One token's `decimals()` ignored or hardcoded; normalize to 18 then scale twice; `1e6` vs `1e18` |
| Stale exchange rate | Cached rate read before an update/accrual; update happens after transfer; rate not refreshed on deposit/redeem |
| Receipt/wrapper rate | Wrapped/staked/restaking token treated 1:1 or valued with wrong rate/direction; rate applies to wrong leg |
| Debt/collateral unit mismatch | Borrow shares vs asset debt index; collateral factor applied to already-scaled value; interest index not applied to one side |
| Two-path accounting mismatch | `deposit` and `withdraw` update different counters; fee shares vs assets converted at different prices; reward debt vs balance |
| Token amount vs share amount in events/limits | Caps/min amounts compared in wrong unit, allowing bypass or blocking |
| Conversion direction | `convertToShares` called where `convertToAssets` expected, or rate inverted (assets/share vs share/asset) |

## Where to look

```
rg -n "decimals\\(|10\\*\\*|1e18|1e6|1e8|1e27|1e36|scale|normalize|wad|ray" src
rg -n "convertToShares|convertToAssets|exchangeRate|getRate|pricePerShare|index|accrue|preview" src
rg -n "totalDebt|totalCollateral|debt|collateral|borrow|supply|redeem|withdraw|deposit" src
```

Write out the unit of every variable in the formula (shares, assets, 1e18-scaled USD value, token
native decimals, ray) before judging. Check getters/setters that update rates and every
path that consumes them.

## Audit questions

1. **What are the units?** Label every term in the formula: token raw units, normalized
   assets, shares, USD value, index/rate. Does each multiplication/division preserve the
   intended unit?
2. **Are both legs consistent?** Does deposit use the same conversion function/rate as
   withdraw/redeem? Does borrow use the same debt index as repay? Does collateral value
   use the same decimals as debt value?
3. **When is the rate updated?** Is it updated before computing user amounts, or after
   transferring/minting? Can a user act between an external state change and the rate
   update?
4. **Is the rate source current and resistant?** Admin/keeper-updated, spot-derived,
   or stale-cached? Does the protocol trust an external wrapper's rate without checking
   freshness/direction?
5. **Preview vs execution:** Does `previewDeposit`/`previewRedeem`/`previewMint` match
   the actual state-changing function? A mismatch often means fees, rounding, or rate
   timing differ.
6. **What is the per-call profit?** Model a single deposit/withdraw or borrow/repay cycle
   in exact units and check whether the attacker ends with more assets or less debt.
7. **Caps/loops:** Does the mismatch persist at larger size or converge due to supply
   changes? Can it be looped or split across accounts?

## Feasibility checklist

```
per_unit_gain = |actual_assets_returned - fair_conversion_at_consistent_rate|
total_gain    = per_unit_gain * achievable_size (bounded by caps/liquidity)
cost          = flash_fee + swap_fees + slippage + gas (+ lockup cost)
net           = total_gain - cost
```

- Compute the exact integer math for one cycle, including decimals and rounding.
- Verify the input/output token balances at the fork block and whether the protocol can
  pay the gain.
- If the strategy loops, compute how the rate/state changes each iteration and whether
  caps, cooldowns, or fees stop it.
- If a flash loan is needed to reach the minimum/optimal size, confirm the rate mismatch
  is still profitable after the premium and that repayment can happen in the same tx.
- For stale-rate bugs, check whether the stale value is actually wrong at the fork block
  and whether anyone can trigger the update before the exploit (front-run/keeper).

## Vulnerable vs safe

```solidity
// VULNERABLE — deposit uses live totalAssets but redeem uses cached rate
function deposit(uint256 assets) external returns (uint256 shares) {
    shares = assets * totalSupply() / totalAssets(); // live
    asset.transferFrom(msg.sender, address(this), assets);
    _mint(msg.sender, shares);
}
function redeem(uint256 shares) external returns (uint256 assets) {
    assets = shares * cachedRate / 1e18; // stale/different unit
    _burn(msg.sender, shares);
    asset.transfer(msg.sender, assets);
}

// SAFE — one conversion path, same rate, rounded consistently
function _convertToAssets(uint256 shares, bool roundUp) internal view returns (uint256) {
    return shares.mulDiv(totalAssets() + 1, totalSupply() + 10**_decimalsOffset(),
                         roundUp ? Math.Rounding.Ceil : Math.Rounding.Floor);
}
function deposit(uint256 assets) external returns (uint256 shares) {
    shares = _convertToShares(assets, false);
    require(shares > 0, "zero shares");
    asset.safeTransferFrom(msg.sender, address(this), assets);
    _mint(msg.sender, shares);
}
function redeem(uint256 shares) external returns (uint256 assets) {
    assets = _convertToAssets(shares, false);
    _burn(msg.sender, shares);
    asset.safeTransfer(msg.sender, assets);
}
```

For wrapper/restaking rates, convert both deposit and withdraw through the same current
rate function, verify direction, and bound stale rates with freshness checks or
committed snapshots.

## Fix patterns

- Use a single conversion function for both directions, taking a rounding direction
  parameter; use OpenZeppelin `Math.mulDiv` to avoid overflow/precision loss.
- Normalize all token decimals explicitly via `decimals()` and store/compute in a
  documented base unit; test with mixed 6/8/18-decimal tokens.
- Update accrual/rate state before user operations; use checks-effects-interactions and
  read the same rate for both quote and execution.
- For external receipt/wrapper tokens, verify the exchange rate direction and freshness;
  never treat a rate-bearing token as 1:1.
- Align debt/collateral indices and apply interest accrual to both sides symmetrically;
  verify liquidation math uses the same units as borrow/repay.
- Add unit tests and invariant/fuzz tests for deposit→redeem circularity: depositing and
  immediately redeeming must never return more assets than deposited (after fees), and
  borrow→repay must not reduce debt below zero or leave collateral misvalued.

## Common false positives

- Both paths call the same conversion helper with the same units; an apparent different
  variable is actually normalized before use.
- The cached rate is intentionally updated atomically in the same function or is only a
  view preview; execution always recomputes the live conversion.
- The mismatch is between display/preview rounding and execution by at most 1 wei, not a
  systemic unit or rate error.
- A fee/spread intentionally makes one direction differ, and the difference is bounded
  by documented fees and cannot be looped.
- The external rate is an intentionally conservative oracle with freshness/deviation
  guards; verify it actually moves value in the wrong direction only if an invariant is
  violated.
