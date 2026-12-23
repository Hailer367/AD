# RE03 — Read-Only Reentrancy

**Core invariant:** A view/pricing getter that external protocols trust (LP virtual
price, share price, `convertToAssets`, reserves, totalAssets, oracle quote) must return a
consistent, committed value even while the underlying pool/vault is in the middle of a
state-changing operation such as liquidity removal, redemption, swap, or transfer. A
callback must not expose a transient value that a third-party consumer uses to lend,
borrow, liquidate, or mint against.

**One-line test:** During a callback/transfer/withdrawal from a pool or vault, does a
view function used as a price/collateral/share-price source report a transiently
distorted value (e.g., `get_virtual_price`, `pricePerShare`, `convertToAssets`,
`totalAssets`, reserves) while totalSupply/balances are temporarily inconsistent, and can
a third-party consumer act on it?

**Priority:** High. Read-only reentrancy is subtle because the victim code has no state
change itself; the bug is the combination of transient state in one contract and a
consumer that trusts the view during the callback.

**Flash-loan lens:** **Core.** A flash-funded pool exit/removal/large swap triggers the
callback while the view is distorted. Inside the callback the attacker borrows against
inflated collateral or liquidates/claims at the wrong price in a consumer contract, then
finishes the original operation and repays. Verify the callback is reachable with the
available liquidity, the consumer trusts the distorted view without a guard/commit check,
and the sum of loan fee + swap/withdraw fees + gas is below the extraction.

---

## Mechanism

1. A pool/vault performs an operation that temporarily separates its balances from its
   supply/accounting:
   - removes/burns liquidity: sends underlying tokens to the user **before** burning
     LP shares or updating reserves/totalAssets;
   - redeems shares: transfers assets before updating `totalSupply`/`totalAssets`;
   - swaps: transfers output before updating reserves;
   - transfers/burns a token with a callback (ERC-777/677/1363) or sends native ETH.
2. During the recipient callback (native receive/fallback, token hook, or arbitrary
   call), the pool is in an inconsistent transient state:
   - `totalAssets`/balances are lower (sent out) while `totalSupply` is still high, or
   - reserves/`get_virtual_price`/`pricePerShare` is based on temporary balances and
     looks depressed/inflated depending on the formula.
3. A third-party protocol (lending market, vault, liquidation engine, reward pricer)
   reads the pool's view getter during that callback (attacker calls the consumer from
   inside the callback) and values collateral/shares/debt at the transient price.
4. The attacker borrows more than fair, liquidates at the wrong price, or mints/redeems
   at favorable terms; the pool operation completes, the view returns to normal, and the
   attacker keeps the excess (subject to repaying the flash loan).

## Variants

| Variant | What to look for |
|---|---|
| LP virtual price during removal | Pool sends underlying/ETH before burning LP/totalSupply or updating `get_virtual_price`; consumer values LP as collateral |
| Vault share price during redeem | `convertToAssets`/`pricePerShare` computed from balances/totalAssets while supply is not yet burned or assets sent |
| Pool reserve view during swap | `getReserves`/balanceOf read during callback while reserves have not been updated |
| Using totalSupply/totalAssets order | `burn`/`transfer` ordering makes share price spike or crash (balance out before supply down → price up; or supply up/balance down → price down) |
| Read-only reentrancy into liquidation | Consumer liquidates a position using a transiently low collateral price during callback |
| Read-only reentrancy into mint | Consumer mints shares/borrows against a transiently high LP/share price |
| View without reentrancy check | Consumer calls a pool view getter directly with no lock/commit check, even though the pool has a lock |
| Cross-contract stale totalAssets | `totalAssets()` reads `balanceOf(this)` and includes/excludes in-flight transfers |

## Where to look

```
rg -n "get_virtual_price|pricePerShare|price_per_share|convertToAssets|convertToShares|totalAssets|getReserves|balances\\(" src
rg -n "removeLiquidity|remove_liquidity|redeem|burn\\(|swap\\(|withdraw\\(" src
rg -n "nonReentrant|unlocked|locked|lock|reentrancy" src
rg -n "transfer\\(|call\\{value|safeTransfer|tokensReceived|onTokenTransfer" src
```

Identify every price/share/collateral view getter and whether a state-changing operation
can be mid-flight when it is called. Then find every consumer that trusts it (lending
markets, liquidators, reward calculations) and check whether the consumer guards against
inconsistent pool state or uses committed values.

## Audit questions

1. **What does the view compute?** Write the exact formula for `get_virtual_price`,
   `pricePerShare`, `convertToAssets`, `totalAssets`, reserves. Does it read raw
   balances or state variables updated after external calls?
2. **Order of operations during exit/swap:** When are balances sent, shares burned,
   reserves/totalSupply updated? Is there any external call/callback between the asset
   change and the accounting change?
3. **Callback reachability:** Can the attacker receive control (native receive, hook
   token, arbitrary call) while the state is inconsistent? Is the trigger flash-fundable
   with available liquidity?
4. **Consumer trust:** Does a third-party consumer read this getter during the callback?
   Does it verify the pool is unlocked / use a committed price / call a reentrancy-safe
   variant? Does the pool's own `nonReentrant` lock protect the view consumer? (Usually
   it does not — the consumer is a different contract.)
5. **Direction and magnitude:** Does the transient state make the view too high (borrow
   more/mint more) or too low (liquidate/buy cheap)? How much value does one unit of
   distortion unlock?
6. **Aftermath:** Does the attack unwind cleanly and leave the protocol with bad debt or
   under-collateralized positions? Can it be repeated?
7. **Is there a snapshot/commit path?** Some consumers use the previous block's value or
   check `totalSupply` consistency; verify whether it blocks the transient state.

## Feasibility checklist

```
gain = extra_borrow_or_mint_or_liquidation_bonus_from_distorted_view
       - cost_of_triggering_pool_operation (fees/slippage/premium)
cost = flash_fee + swap/withdraw fees + slippage + gas
net  = gain - cost
```

- Reproduce the callback on a fork: show the view value before, during callback, and
  after the pool operation; use the real consumer's borrow/liquidate function inside the
  callback.
- Confirm the pool's state is actually inconsistent during the callback and the consumer
  does not revert on a lock/consistency check.
- Compute the inflated collateral value/borrow capacity or liquidation gain and verify
  the protocol has enough liquidity/caps.
- Ensure the trigger operation's cost plus flash premium is less than the extraction;
  account for any deposit/withdraw fees and the need to hold the LP/shares.
- Check if the consumer uses a stale/previous-block price or other guard that would
  prevent the transient value from being used.

## Vulnerable vs safe

```solidity
// VULNERABLE — sends assets before burning shares / updating totalSupply
function redeem(uint256 shares) external nonReentrant {
    uint256 assets = shares * totalAssets() / totalSupply();
    asset.transfer(msg.sender, assets); // callback: totalSupply still high, totalAssets low
    _burn(msg.sender, shares);
}
// Consumer prices LP with pool.get_virtual_price()/convertToAssets() during callback

// SAFE — update accounting before external transfer; view uses committed totals
function redeem(uint256 shares) external nonReentrant {
    uint256 assets = _convertToAssets(shares, Math.Rounding.Floor);
    _burn(msg.sender, shares);
    _totalAssets -= assets;                 // internal accounting updated first
    asset.safeTransfer(msg.sender, assets);
}
// Consumer: use committed/stored price or reject if pool reports inconsistent state
```

For pools that must send native ETH, either send last (after all state updates) or use
a pull-payment/withdrawal pattern; consider exposing a `get_virtual_price` that uses
stored reserves/totalSupply rather than raw balances, and ensure consumers check
consistency (e.g., compare `totalSupply`/balances or use a reentrancy-safe oracle).

## Fix patterns

- Update all accounting (totalSupply, totalAssets, reserves, share price inputs) before
  any external transfer/callback; never read raw balances transiently after sending.
- Use stored/committed reserves or internal asset accounting for view getters instead of
  live `balanceOf`/`selfbalance` mid-operation.
- Make consumers robust: read the pool's price with a consistency check, use a committed
  previous-block price, or require the pool be unlocked/invariant-consistent before
  lending/liquidating.
- Do not rely on the pool's `nonReentrant` lock to protect external consumers; they are
  separate contracts. Add a guard or commit/check in the consumer itself.
- Prefer pull-payment for native transfers; if native send is required, finalize state
  before sending and guard the function.
- Add tests: remove liquidity/redeem from a contract whose `receive`/hook reads the
  view and calls a mock lending market; assert the view matches committed state and the
  consumer cannot over-borrow/liquidate unfairly.

## Common false positives

- The view getter uses stored/committed values updated before the external call, so it is
  consistent throughout the callback.
- The consumer uses a previous-block/cached price or checks the pool is not in an
  inconsistent state, rejecting the transient value.
- The pool updates supply/balances before the external call (CEI) and has no transient
  window; verify the exact order including hooks and native sends.
- No external consumer actually reads the view during a callback; the getter is UI-only.
- The transient distortion is tiny, cannot be triggered atomically with enough size, or
  the extraction is below fees/gas; show the numbers.
