# RE02 — Cross-Function / Cross-Contract Reentrancy

**Core invariant:** Reentrancy protection and state consistency must protect **all**
functions and contracts that read or write shared value state — not only the function
that makes the external call. During a callback, no other entrypoint (same contract or
another contract in the system) may consume transient/stale shared state to extract
value.

**One-line test:** If a callback reenters a **different** function in the same contract
or in a linked contract that reads the same balances/shares/allowances/reserves while
the first function is mid-update, can it extract value or bypass a check?

**Priority:** High. Guards placed only on the obvious withdraw/redeem function often
miss deposit/borrow/claim/liquidate or a companion contract reading the same state.

**Flash-loan lens:** **Strong.** Flash loans can fund the initial deposit/swap/exit that
triggers the callback, and the cross-function reentry can drain more than the attacker
brought; verify the callback path and that the borrowed capital is repaid inside the
same transaction. Sometimes no loan is needed if the attacker already has a position —
check both.

---

## Mechanism

1. Contract A (or a pair of contracts A and B) shares state: balances, shares, debt,
   reserves, allowances, or totalAssets. A function `F` makes an external call (token
   transfer/hook, ETH send, flash-loan callback, arbitrary call) before finishing its
   state update.
2. `F` may even have a `nonReentrant` guard. But another function `G` in A (or function
   `H` in contract B) touches the same state and is **not** covered by the same guard
   (or has its own independent guard/lock), or reads A's state without acquiring A's
   lock.
3. During the callback, the attacker calls `G`/`H`. It observes stale state from `F`
   (e.g., old balance/supply/reserve or an in-flight lock/flag), executes a value-moving
   operation under the wrong assumption, and updates state.
4. Control returns to `F`, which may overwrite or further act on the now-inconsistent
   state; the attacker extracts value across functions/contracts.

## Variants

| Variant | What to look for |
|---|---|
| Same-contract cross-function | Guard only on `withdraw`, but `claim`, `deposit`, `borrow`, `liquidate`, or `transfer` shares state and lacks the guard |
| Guard scope mismatch | Separate `nonReentrant` keys/locks per function; each function only blocks itself, not cross-entrypoints |
| Cross-contract shared state | Contract B reads A's balance/supply/price during A's callback; B's action is not guarded by A's lock |
| Cross-contract callback | A calls B; B's callback calls another function in A that assumes no in-flight operation |
| Read-only transient state | B uses a view from A mid-update to lend/liquidate (also cross-tag RE03) |
| Token hook reentry into different function | A transfers hook token to attacker during `deposit`; hook calls `withdraw` or `claim` on A |
| Multicall/batch reentry | A batch calls multiple functions; one external call's callback calls another function in the same batch without lock |
| Shared allowance/credit state | External call updates one side of allowance/debt while callback consumes pre-update side |

## Where to look

```
rg -n "nonReentrant|ReentrancyGuard|_status|locked|entered|modifier" src
rg -n "transfer\\(|call\\{|call\\(|safeTransfer|_mint|_burn|swap\\(|flash|callback" src
rg -n "balanceOf\\(|totalSupply|totalAssets|reserves|shares\\[|debt\\[|allowance" src
```

Build a state-dependency matrix: for each external call in function F, list every other
function/contract that reads or writes the same state, and check whether it shares the
same effective guard. (For view consumers, see **RE03**; for token hooks, **RE04**; for
compiler/guard flaws, **RE05**.)

## Audit questions

1. **What state is in-flight during the external call?** Which variables has F not yet
   updated, and which functions/contracts can read them during the callback?
2. **Guard coverage:** Does every entrypoint touching that state use the **same**
   reentrancy lock? Are locks per-function or shared? Does a proxy/external contract
   bypass the lock?
3. **Cross-contract reads:** Do other contracts (lending market, oracle, liquidator,
   router, reward distributor) read F's balances/supply/view getter during the callback?
   Do they have their own guard or commit/check mechanism?
4. **Callback trigger:** Can the external call invoke attacker code and reach G/H before F
   finishes? (Hook token, native receive, ERC-777/677, arbitrary call to attacker.)
5. **State overwrite/interleaving:** Does F write a value after the callback that
   overrides G's update (e.g., sets totalSupply to a stale cached value) or double-counts
   G's effect?
6. **What is the combined gain?** Does G let the attacker withdraw/borrow more, mint
   extra, skip a fee, or avoid updating debt, beyond what the initial call allowed?
7. **Can a guard on F be bypassed by calling G first, then triggering callback into F?**

## Feasibility checklist

```
gain = extra_value_from_G_or_H_during_F_callback
       + value_from_inconsistent_state_after_F_resumes
cost = gas + flash_fee (if flash-funded) + any deposit/position capital
net  = gain - cost
```

- Demonstrate the exact callback path into G/H and show the state read there is stale
  (write the before/callback/after values).
- Verify G/H succeeds in the callback (does not itself revert due to a guard/lock) and
  that the resulting value can leave the system (transfer/redeem/borrow).
- Check whether the attacker needs a prior position or flash deposit; include any loan
  premium and ensure repayment within the callback/transaction.
- Check caps/liquidity and whether the two-function interaction enables one large drain
  or only a bounded one.
- If the only issue is a view price read by a third party, classify as RE03 and check
  whether the consumer can actually borrow/liquidate against it.

## Vulnerable vs safe

```solidity
// VULNERABLE — guard only on withdraw; hook token lets deposit callback call claim
function withdraw(uint256 amount) external nonReentrant {
    require(balance[msg.sender] >= amount);
    token.transfer(msg.sender, amount);          // hook callback here
    balance[msg.sender] -= amount;
}
function claim() external {                      // no shared lock; reads in-flight balance
    uint256 reward = balance[msg.sender] * rewardRate / 1e18;
    rewardToken.transfer(msg.sender, reward);
}

// SAFE — shared guard and CEI across all functions touching the same state
function withdraw(uint256 amount) external nonReentrant {
    require(balance[msg.sender] >= amount);
    balance[msg.sender] -= amount;
    token.safeTransfer(msg.sender, amount);
}
function claim() external nonReentrant {
    uint256 reward = balance[msg.sender] * rewardRate / 1e18;
    balance[msg.sender] -= amount; // or update reward debt first
    rewardToken.safeTransfer(msg.sender, reward);
}
```

For cross-contract systems, a single global/shared lock controller or explicit
commit-then-read design is required; a guard limited to one contract does not protect a
second contract that reads its state.

## Fix patterns

- Use one **shared** reentrancy lock (same guard/keys) for every entrypoint and companion
  contract that touches the same value state; do not create independent per-function
  locks that only block self-reentry.
- Apply checks-effects-interactions: finalize all shared state before any external call,
  hook, transfer, or cross-contract callback.
- Keep locks active across the full operation, including any external call; avoid
  releasing a lock before a callback completes.
- For cross-contract reads, use committed snapshots/checkpoints or expose a "locked"
  view check and have consumers reject inconsistent states (cross-tag RE03).
- Avoid arbitrary callbacks or generic hooks into attacker code; validate/limit callbacks
  and use pull-payment patterns where possible.
- Add tests: hook-capable token/deposit that calls every other function during the
  callback; verify all revert or produce no profit and final state is consistent.

## Common false positives

- Every function/contract sharing the state uses the same effective lock, and the
  callback reverts on reentry.
- The second function reads only committed state updated before the external call, or
  has an explicit consistency check that rejects in-flight state.
- The external call cannot reach attacker code (non-hook token to EOA/trusted recipient,
  no attacker-controlled target), so no reentrant call is possible.
- Cross-contract consumer uses a manipulation-resistant view that is not affected by the
  in-flight state (e.g., stored price/snapshot rather than live balances).
- The function is view-only or affects only the caller's own already-credited balance
  with no shared-state interaction; verify no debt/supply/allowance side effect.
