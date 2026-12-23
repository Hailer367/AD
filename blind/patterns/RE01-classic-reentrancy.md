# RE01 — Classic Reentrancy

**Core invariant:** Any function that makes an external call (token transfer, native
send, callback, arbitrary call, mint/burn hook) must finalize all state the callee can
observe before the call, or hold an effective reentrancy guard covering every reentrant
entrypoint. A callback must not be able to enter the same function and observe stale
balances, shares, debt, or supply.

**One-line test:** Does a value-moving function transfer tokens/ETH or call an external
contract before updating its own balance/share/debt/supply state (or without a guard),
letting the recipient callback reenter the same function and withdraw/mint/claim again?

**Priority:** Highest. Classic reentrancy directly drains balances and is often atomic
with one attacker contract.

**Flash-loan lens:** **Strong.** Reentrancy is inherently atomic; flash capital may be
needed if the bug requires filling a balance/deposit first, or if the reentrant path
borrows/withdraws more than the attacker's own stake. Verify the borrowed asset is
available, the callback fires before state update, and the full borrow → deposit/enter →
reenter → drain → repay sequence fits before repayment. Some reentrancy drains need no
loan at all — do not force one.

---

## Mechanism

1. A function with value effect (withdraw, redeem, borrow, claim, liquidate, sell)
   performs an external call/transfer before decrementing the caller's balance/share/
   debt or updating total supply/reserves:
   ```
   require(balance[msg.sender] >= amount);
   token.transfer(msg.sender, amount); // or call{value: amount}("") or token hook
   balance[msg.sender] -= amount;      // too late: callback already ran
   ```
2. If the token/native transfer invokes code in the recipient (native receive/fallback,
   ERC-777/677/1363 hook, callback-capable token, or an attacker-controlled receiver in
   a generic call), the attacker reenters the vulnerable function while
   `balance[msg.sender]` is still un-decremented.
3. The second call passes the balance check again and transfers again; the attacker
   repeats until the contract's balance/pool is drained (subject to gas/call-depth).
4. The outer call eventually completes; the attacker keeps the extra value. State
   updates from nested calls may overwrite each other, leaving accounting inconsistent.

## Variants

| Variant | What to look for |
|---|---|
| Single-function withdraw/claim | `transfer`/`call` before balance/supply decrement, no guard |
| Borrow/liquidation reentry | Collateral/debt updated after transfer or external oracle/liquidation call; attacker reenters borrow/liquidate |
| Mint/redeem share reentry | `_mint`/`transfer` before totalSupply/totalAssets update; callback reenters deposit/redeem |
| ETH send reentry | `msg.sender.call{value: amount}("")` before state update; recipient fallback reenters |
| Token callback during transfer | Transferring a hook-capable token triggers recipient hook before debit |
| Cross-contract callback | External call to attacker contract or arbitrary "hook" runs before accounting finalize |
| Partial guard | Guard modifier on one overload/entrypoint but not another that touches same balance (cross-tag RE02) |
| Low-level call failure | `call` return ignored or reverted state inconsistency; reentrancy via failed inner call |

## Where to look

```
rg -n "\\.transfer\\(|\\.send\\(|\\.call\\{value|\\.call\\(|safeTransfer|transferFrom|_mint|_burn" src
rg -n "nonReentrant|ReentrancyGuard|_status|entered|locked" src
rg -n "balances\\[|shares\\[|deposits\\[|totalSupply|totalAssets|debt\\[|collateral\\[" src
```

For every external call/transfer, inspect the lines before and after: which state does
the callee/recipient depend on during the call, and is it finalized? Check token types
accepted: a hook-capable token turns any transfer into a reentry point. Check ETH send
methods (`call` forwards all gas by default; `transfer`/`send` only 2300 gas but can
still fail or be bypassed under gas stipend changes).

## Audit questions

1. **What external calls occur inside value-moving functions?** Token transfers, mint/burn
   hooks, ETH sends, arbitrary calls, oracle/pool calls, callbacks. For each, can the
   recipient/callee execute attacker code?
2. **What state is read during reentry?** Balances, shares, debt, allowances, totalSupply,
   totalAssets, reserves. Is the relevant state updated **before** the external call?
3. **Is a guard present and effective?** Does `nonReentrant` protect every entrypoint that
   shares the state? Does it use a working storage slot (not colliding in a proxy, cross-
   tag RE05)? Is the guard released before the external call or in a modifier that
   doesn't wrap the whole function?
4. **Does the order follow checks-effects-interactions?** Effects (balance decrement,
   share burn, debt update, processed flag) first, external interactions last. If a
   pull pattern is possible, prefer pulling over pushing ETH.
5. **Can the attacker reach the callback?** ETH fallback, ERC-777 `tokensReceived`/
   `tokensToSend`, ERC-677 `onTokenTransfer`, ERC-1363 `onTransferReceived`, ERC-721/1155
   receiver, lender callbacks, or a generic `call` into attacker code.
6. **What is the drain bound?** Contract token balance/ETH balance, pool liquidity,
   borrow cap, or share supply. Can the attacker loop/reenter multiple times within gas
   limits (63/64 rule)? Does a cap or automatic transfer revert stop after one iteration?
7. **Does the attacker need flash capital or own funds?** If a deposit/balance is needed
   first, compute loan premium and repayment from drained assets.

## Feasibility checklist

```
drain = min(reentrant_withdrawals_before_gas_or_balance_exhausted, protocol_balance)
gain  = drain - attacker_principal_deposit (if any, recovered or counted separately)
cost  = gas + flash_fee (if any) + token transfer fees
net   = gain - cost
```

- Prove the callback fires: use a recipient contract with a `receive`/hook/fallback and
  confirm the vulnerable external call invokes it (not a non-hook token or EOA transfer).
- Count how many reentrant calls fit/gas allows and whether state changes from each call
  reduce subsequent withdrawal capacity (e.g., balance only decremented at the end allows
  repeated full withdrawals).
- Verify the contract actually holds enough value to pay and that no earlier state
  change/cap stops the drain.
- For a flash-funded setup, ensure the drain can repay the loan within the same callback
  before returning to the lender.
- Test on a fork at the pre-exploit block with real token behavior.

## Vulnerable vs safe

```solidity
// VULNERABLE — state update after external call; callback reenters withdraw
function withdraw(uint256 amount) external {
    require(balance[msg.sender] >= amount, "balance");
    (bool ok, ) = msg.sender.call{value: amount}("");
    require(ok, "send");
    balance[msg.sender] -= amount;
}

// SAFE — checks-effects-interactions + guard; pull payment
function withdraw(uint256 amount) external nonReentrant {
    require(balance[msg.sender] >= amount, "balance");
    balance[msg.sender] -= amount;                 // effect first
    totalDeposits -= amount;
    (bool ok, ) = msg.sender.call{value: amount}("");
    require(ok, "send");
}
```

If the recipient must pull funds later (withdrawals mapping / ERC-20 transfer by the
user), reentrancy risk drops further. For ERC-777/677/1363 tokens, either reject them,
use a guard, or ensure all accounting is finalized before the transfer hook can run.

## Fix patterns

- Apply checks-effects-interactions: update balances, shares, totalSupply, debt, and
  processed flags before any external call/transfer/mint/burn.
- Add `nonReentrant` to **all** entrypoints that touch shared state, not just one
  function (cross-tag RE02); verify the guard storage slot/layout in proxies (RE05).
- Prefer pull-over-push for native token payments; if pushing, guard and update state
  first.
- Restrict or reject hook-capable tokens if the protocol cannot handle callbacks; call
  `transfer` with awareness that ERC-777/1363 hooks still run.
- Set processed/claimed flags before external calls and check them after; use
  balance-delta accounting for transfers.
- Add adversarial tests: a recipient contract that reenters every value function from
  `receive`/token hooks; verify no profit and correct final accounting.

## Common false positives

- State is updated before the external call (true CEI), and the callback cannot observe
  stale values; verify the exact order including `totalSupply`/totalAssets updates.
- `nonReentrant` covers all relevant entrypoints and works correctly; a reentry reverts.
- The token used is strictly non-hook (standard ERC-20 without callbacks) and the
  recipient is an EOA or non-code address; still check generic calls to attacker code.
- The function only transfers the caller's own previously-credited funds and updates
  state first; reentry cannot extract more than credited.
- The apparent external call is to an immutable trusted contract that cannot call back
  into the vulnerable contract (verify actual code and reachability).
