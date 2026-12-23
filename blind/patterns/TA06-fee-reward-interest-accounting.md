# TA06 — Fee / Reward / Interest Accounting

**Core invariant:** Fees, rewards, rebases, and interest must be computed from the
correct principal over the correct elapsed period exactly once, with fee-on-transfer/
rebasing tokens accounted for, and must not be claimable/accruable by capital that was
not present when the obligation was earned. Updating one accounting variable must keep
related totals (totalAssets, totalShares, reward debt, debt index) consistent.

**One-line test:** Does any fee, reward, interest, dividend, or rebase path double-count
or undercount principal/time, use stale reward debt or index, allow flash-deposit right
before a snapshot/accrual, or mis-account fee-on-transfer/rebasing tokens so a caller can
claim or retain more value than earned?

**Priority:** High. Reward/interest accounting bugs can be repeated or flash-amplified
and directly dilute other users or drain protocol reserves.

**Flash-loan lens:** **Core / strong** when a reward, interest, or fee snapshot/accrual
happens after capital enters and can be captured before exit. Flash deposit/stake →
trigger accrual/distribution → claim → withdraw → repay is a classic atomic pattern if
the protocol uses current balances/spot state instead of a prior snapshot, has no minimum
staking time/cooldown, and the reward/interest asset is liquid. Verify snapshot timing,
cooldowns, and that net profit exceeds premium + gas. If accrual is blocked by a
previous-block snapshot or long cooldown, label it multi-block.

---

## Mechanism

1. **Reward index mismatch:** `rewardPerShare` uses current staked balance after a user
   deposits, or `userRewardDebt` is not updated on stake/withdraw, so the new depositor
   captures rewards accrued before they deposited (or claims twice).
2. **Flash snapshot capture:** rewards/interest are distributed proportionally to current
   balance at claim/harvest time, so attacker flash-deposits a huge amount, triggers
   accrual/claim, withdraws, and repays, diluting long-term users.
3. **Interest accrual error:** interest is computed from stale principal, updated twice
   on borrow/repay, not compounded over the correct interval, or the debt index is
   applied asymmetrically between borrowers and suppliers.
4. **Fee accounting error:** fee-on-transfer tokens cause the protocol to credit the
   requested amount while receiving less; fee shares are minted at the wrong exchange
   rate; fees are charged on gross vs net or double-counted on withdraw+claim; rebase
   changes balances without updating accounted totals.
5. **Double claim / stale epoch:** a user claims the same epoch twice, or an epoch's
   reward is computed with a balance read after the claim.

## Variants

| Variant | What to look for |
|---|---|
| Reward debt not updated | `rewardDebt`/`userRewardPerTokenPaid` set before/after transfer incorrectly, or missing on deposit/withdraw |
| Flash stake for rewards | Reward eligibility based on current balance/time of claim, not a prior snapshot or minimum stake duration |
| Accrual order | `updatePool`/`accrueInterest` called after user balance change, letting new capital share old rewards |
| Double interest | Accrue on both borrow and repay without resetting lastAccrual; apply index twice |
| Fee-on-transfer mismatch | Credits `amount` not actual received; fee shares minted on nominal assets; withdrawal pays nominal but reserves are lower |
| Rebase accounting | Rebasing token balance changes but `totalAssets`/reward principal unchanged; positive rebase captured by one user |
| Fee share dilution | Performance/management fee shares minted at stale price or to wrong recipient; fee-on-transfer on fee payout |
| Claim replay/epoch | Same epoch/order claimed twice; epoch pointer updated after transfer/callback |
| Referral/performance fee manipulation | Fee computed on manipulated NAV/spot price, or fee recipient settable in same tx (cross-tag AC01/TA01) |

## Where to look

```
rg -n "rewardPerShare|rewardPerToken|accReward|rewardDebt|userReward|pendingReward|claim|harvest|epoch" src
rg -n "accrue|interest|borrowIndex|debtIndex|lastAccrual|ratePerSecond|utilization" src
rg -n "fee|feeOnTransfer|performanceFee|managementFee|feeShares|feeRecipient|protocolFee" src
rg -n "updatePool|_update|beforeTokenTransfer|balanceOf\\(|totalSupply\\(" src
```

Trace the reward/interest/fee lifecycle: when is the index/accrual updated, what balance
is used, what time delta is used, and what ordering guarantees new capital cannot claim
old accrual. Check rebasing and fee-on-transfer token support explicitly.

## Audit questions

1. **When is accrual/index updated relative to balance changes?** Deposit/withdraw/stake
   must update reward debt/index before or in the same operation as the balance change;
   if accrual uses post-deposit balance, flash capture may work.
2. **What principal and time period?** Does interest/reward use the correct principal,
   elapsed seconds, compounding convention, and index? Is it applied exactly once per
   operation?
3. **Flash capture:** If attacker deposits/borrows, triggers claim/accrual/epoch, and
   withdraws in one transaction, what do they receive? Is there a prior-block snapshot,
   minimum duration, cooldown, unbonding, or lock that prevents it?
4. **Reward asset funding and liquidity:** Where do rewards/interest come from? Is there
   enough liquid balance to pay an inflated claim, or does it mint unbacked tokens
   (cross-tag TA05)?
5. **Fee-on-transfer/rebasing:** Does the contract measure actual received balance delta?
   Does `totalAssets` track rebases/fees? Are transfers of fee-on-transfer tokens handled
   on deposit, withdraw, fee payout, and reward claim?
6. **Fee shares/NAV:** Are performance/management fee shares calculated on a committed
   NAV and minted to a fixed recipient? Can the fee recipient or fee rate be changed by
   an unprivileged caller or in the same tx as a fee event?
7. **Claim replay:** Are epoch/order ids marked processed before transfer/callback? Can a
   reentrant claim or duplicate array entry pay twice?
8. **What is the net gain and who bears the loss?** Compare attacker gain to other
   users'/protocol's loss and confirm it is withdrawable.

## Feasibility checklist

```
attacker_reward = balance_or_shares * reward_per_unit_or_rate (over the captured period)
cost = flash_fee + deposit/withdraw fees + swap/slippage + gas + any forfeited rewards
net  = attacker_reward - cost
```

- Simulate the full flash-deposit → trigger → claim → withdraw → repay sequence in exact
  units; check whether reward/interest is capped by protocol reserves or emissions.
- Check snapshot timing on-chain/fork: if rewards use `balanceOf` at claim time or an
  index that updates after the deposit, capture is likely; if a previous-block snapshot
  or minimum duration is enforced, show whether it blocks the same-tx path.
- For fee-on-transfer tokens, compare actual received vs credited amounts and compute
  the cumulative shortfall; ensure the attacker can extract the difference.
- For double-accrual, compute debt/interest before and after two operations and verify
  the attacker can borrow/redeem the excess.
- Include every premium/fee; if the reward asset is illiquid or the claim is denominated in
  shares of a manipulated vault, check whether it can be redeemed for real value.

## Vulnerable vs safe

```solidity
// VULNERABLE — rewards use post-deposit balance; flash deposit captures existing rewards
function stake(uint256 amount) external {
    token.transferFrom(msg.sender, address(this), amount);
    balances[msg.sender] += amount;
    _updateRewards(); // uses current balances, including the just-deposited amount
}
function claim() external {
    _updateRewards();
    uint256 reward = balances[msg.sender] * rewardPerShare - userDebt[msg.sender];
    userDebt[msg.sender] = balances[msg.sender] * rewardPerShare;
    rewardToken.transfer(msg.sender, reward);
}

// SAFE — update index before balance changes, account actual received, epoch processed
function stake(uint256 amount) external nonReentrant {
    _updateRewards(msg.sender);              // settle prior rewards/debt first
    uint256 before = token.balanceOf(address(this));
    token.safeTransferFrom(msg.sender, address(this), amount);
    uint256 received = token.balanceOf(address(this)) - before;
    balances[msg.sender] += received;
    userDebt[msg.sender] = balances[msg.sender] * rewardPerShare;
}
```

Use a prior-block/period snapshot or minimum staking time if reward distribution can be
captured within one transaction; never credit nominal amount for fee-on-transfer tokens.

## Fix patterns

- Update reward/interest indices and user debt **before** changing balances; use
  checks-effects-interactions and `nonReentrant` around claims/stakes.
- Measure actual received tokens (`balanceBefore/After`) for fee-on-transfer assets and
  account for rebases by tracking internal principal or excluding unexpected balance
  changes.
- Use committed snapshots/epochs or minimum staking/withdrawal delay for reward
  distribution; ensure an attacker cannot claim rewards for capital deposited after the
  accrual period.
- Track fees in the correct unit, mint fee shares on a committed NAV, and keep fee
  recipient/rate permissioned; never double-accrue on repay/withdraw.
- Mark epoch/order ids processed before transfer/callback; check duplicate arrays; use
  reentrancy guards.
- Add invariant tests: sum of user claims ≤ funded rewards; interest owed ≈ sum of
  borrower interest; totalAssets accounts for fee-on-transfer loss; flash deposit/claim
  yields no profit.

## Common false positives

- Accrual/index uses a previous-block or previous-period snapshot with no same-tx capture
  path; verify the exact snapshot timestamp/block, not just function names.
- A minimum stake duration, cooldown, or unbonding period prevents atomic flash capture;
  quantify the cost and label the attack multi-block if it still works.
- The "extra" reward is capped by an emission/funding bucket and cannot exceed normal
  owed rewards; show value extraction above fair share.
- Fee-on-transfer tokens are explicitly unsupported/blocked; verify the token allowlist
  or transfer check actually rejects them.
- The apparent double accrual is guarded by a last-updated timestamp/epoch check; trace
  the actual call order to confirm.
