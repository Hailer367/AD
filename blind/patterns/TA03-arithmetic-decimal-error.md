# TA03 — Arithmetic / Decimal Error

**Core invariant:** Every value-moving calculation must use the correct exponents,
decimal normalization, operation order, fee denominator, and overflow semantics. A
computed amount must be dimensionally correct (units in = units out) and must not become
wildly wrong for reachable inputs.

**One-line test:** Is there a wrong exponent/scaling factor, `mul`/`div` ordering that
truncates or overflows, wrong percentage denominator, unchecked arithmetic, or
compiler/type issue in a formula that determines shares, payouts, debt, fees, prices, or
caps?

**Priority:** High. Arithmetic bugs can be free money, bypass caps, or drain liquidity
with a single crafted call; many are visible by tracing units carefully.

**Flash-loan lens:** Usually **not needed** — a wrong formula pays the attacker directly
or mints excess value. A flash loan only helps if the exploit requires a temporary
balance, a minimum-size threshold, or repeated looping where capital scales the payout;
even then, the arithmetic error is the root cause. Check whether the payout is bounded by
protocol balance and whether a single call suffices.

---

## Mechanism

1. A formula has a scaling or operation-order error:
   - applying `1e18` to a 6-decimal token (or normalizing twice), or omitting a decimal
     adjustment between two tokens;
   - `a / b * c` instead of `a * c / b`, causing truncation to zero or severe precision
     loss;
   - wrong fee denominator (`1e4` vs `1e2` vs `1e18`), or fee applied to gross instead of
     net (or vice versa);
   - wrong sign/inversion (multiply instead of divide by an exchange rate);
   - unchecked arithmetic wrapping in an older Solidity version or `unchecked` block;
   - <code>uint8/uint16/uint32</code> truncation or cast from a larger value;
   - compound interest formula using wrong exponent/periods or linear vs compounding.
2. Attacker supplies inputs that land on the broken branch or scale the error to a
   meaningful amount, receiving excess shares/tokens, paying too little debt/fee, or
   bypassing a cap/limit.

## Variants

| Variant | What to look for |
|---|---|
| Wrong exponent/decimals | `1e18` with USDC (1e6), missing normalization, double scaling, hardcoded decimals for arbitrary tokens |
| Operation order | Division before multiplication; `amount * fee / 1e4` vs `amount / 1e4 * fee`; truncation to zero in shares |
| Wrong fee/percentage base | `BPS`/`WAD`/`RAY` constants swapped; percent vs basis points; fee denominator off by 100× |
| Inverted rate | Multiplying by rate where dividing is required (or opposite) on one branch |
| Overflow/underflow | Solidity <0.8, `unchecked`, `uint` casts, `int`/`uint` mixing, `type(uint256).max` math |
| Type/cast truncation | `uint128(amount)`, `uint64(timestamp)`, `int256` conversion, decimal cast |
| Share/debt index error | Linear vs compounded interest, wrong time unit (seconds vs days/year), index applied twice |
| Curve/slippage math error | Wrong invariant scaling, missing fee subtraction, amount-in vs amount-out confusion |
| Cap/limit comparison error | Limit compared in wrong unit so cap is effectively removed or bypassed |

## Where to look

```
rg -n "1e18|1e6|1e8|1e27|1e36|1e4|1e2|WAD|RAY|BPS|PRECISION|DECIMALS|decimals\\(" src
rg -n "unchecked|uint8\\(|uint16\\(|uint32\\(|uint64\\(|uint128\\(|int256\\(|uint256\\(" src
rg -n "\\* .* / |/ .* \\* |mulDiv|mulWad|divWad|rpow|exp|pow|fee|interest|rate|price|amount" src
```

Also inspect compiler version (`pragma`, `foundry.toml`/Hardhat config) and every custom
fixed-point math library. Trace the units of every multiplication and division.

## Audit questions

1. **What is the unit of each input and output?** Write the dimensional equation; check
   the decimal scaling for every token/rate (native decimals, 18-decimal USD, BPS, RAY).
2. **Operation order:** Can any intermediate value overflow or truncate to zero? Does
   multiplying before dividing preserve the intended precision? Use `mulDiv` where
   available.
3. **Constants and denominators:** Verify each `1e*` constant matches its numerator/scale
   and that fee/LTV/liquidation thresholds use the same basis as their check.
4. **Every reachable branch:** Are there branches where a zero/dust/large input triggers
   underflow/wrap or a bad cast? Check full input ranges including near `type(uint256).max`
   and typical DeFi amounts.
5. **Compiler/overflow behavior:** Is the file on Solidity <0.8 without SafeMath, or using
   `unchecked` around user-influenced math? Check int/uint conversions and casting between
   widths.
6. **Repeatability/caps:** Can the bad formula be invoked repeatedly or with a size that
   hits the protocol's full liquidity/cap? Does a cap check use the same wrong unit?
7. **Actual profit:** Compute the exact output difference vs. correct math and whether
   the protocol can pay that amount.

## Feasibility checklist

```
gain = excess_tokens_or_shares_minted + underpaid_debt/fee + bypassed_cap_value
cost = gas (+ flash_fee only if a balance/size threshold requires borrowed capital)
net  = gain - cost
```

- Reproduce the incorrect formula in an isolated calculation and compare with correct
  integer math; show the exact input that triggers it.
- Confirm the attacker can reach that input through an unprivileged function and that
  downstream checks (caps, min/max, solvency) do not revert.
- Check the protocol's actual token balance/liquidity to bound the take.
- If looping is needed, count iterations vs. gas and whether each iteration updates state
  to reduce gain.
- For borrowing/debt errors, verify the attacker can walk away with borrowed assets and
  leave bad debt without needing to repay.

## Vulnerable vs safe

```solidity
// VULNERABLE — assumes 18-decimal asset; 6-decimal asset makes shares 1e12x too large
uint256 constant PRICE_SCALE = 1e18;
function sharesFor(uint256 assets) public view returns (uint256) {
    return assets * PRICE_SCALE / price; // missing token decimal normalization
}

// SAFE — normalize explicitly using token decimals and mulDiv
function sharesFor(uint256 assets, uint8 assetDecimals, uint8 shareDecimals)
    public view returns (uint256)
{
    uint256 assetsScaled = assets * 10**(18 - assetDecimals);
    uint256 sharesScaled = assetsScaled.mulDiv(10**shareDecimals, price); // price in 1e18
    return sharesScaled;
}
```

```solidity
// VULNERABLE — division before multiplication truncates to zero for small amounts
uint256 fee = amount / 10_000 * feeBps;
// SAFE
uint256 fee = Math.mulDiv(amount, feeBps, 10_000, Math.Rounding.Ceil);
```

## Fix patterns

- Normalize all token amounts to a canonical precision using `IERC20Metadata.decimals()`
  (or token-specific decimal config validated at listing); never hardcode 18 for
  arbitrary tokens.
- Use `Math.mulDiv` with an explicit rounding direction; multiply before dividing and
  keep fee constants consistent with their basis (e.g., BPS = 10_000).
- Remove or narrowly scope `unchecked`; validate inputs and use checked arithmetic for
  user-influenced values; cast only after range checks.
- Fit interest/index math to the correct time unit and compounding formula; test with
  long durations and small/large principal.
- Validate cap/min/max comparisons in the same unit as the value being compared.
- Add fuzz/invariant tests with values near 0, typical decimals (6/8/18), and near caps;
  assert value conservation and that no user can extract more than deposited/borrowed.

## Common false positives

- An apparent `amount / 1e18 * price` is actually safe because `amount` is already in
  the same 18-decimal unit and the precision loss is provably bounded below 1 wei.
- A hardcoded exponent is correct because that token's decimals are validated/immutable
  in the contract (still check arbitrary-token paths).
- The math looks wrong but is unreachable due to an upstream check, cap, or role gate;
  verify reachability.
- The loss/gain is tiny relative to gas and cannot be looped or scaled (see TA04).
- A custom math library is audited/forked and matches the reference implementation; check
  edge inputs rather than assuming from the code shape.
