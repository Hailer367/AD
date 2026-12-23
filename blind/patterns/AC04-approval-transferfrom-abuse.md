# AC04 — Token Approval / transferFrom Abuse

**Core invariant:** A contract may only pull tokens from `msg.sender` (or an explicitly
authorized address whose allowance and intent are verified), may only approve spenders
and amounts the user actually authorized, and must never let an attacker consume a
victim's or the protocol's existing allowance.

**One-line test:** Can an attacker make the contract call `transferFrom(victim, ...)`
using the victim's approval to the contract, or cause a victim to grant an allowance to
the attacker/wrong spender, by supplying the `from` address, spender, amount, or permit
data without proper binding?

**Priority:** Highest. Approvals are live spending authority; a single unvalidated
`from` parameter can drain every user who approved the protocol.

**Flash-loan lens:** Usually **not needed** — the attacker spends the victim's existing
allowance, which is already capital. A flash loan only matters if the function also
requires a separate balance/deposit or if the exploit path needs temporary capital to
trigger a swap/redeem before pulling the approved tokens. Report the approval abuse as
the root cause; do not force a loan.

---

## Mechanism

1. A protocol function accepts a `from`/`owner`/`user` parameter and calls
   `transferFrom(from, address(this), amount)` or `safeTransferFrom(from, ...)`.
2. The caller is not required to equal `from`, and the function does not verify that the
   caller is authorized by `from` (e.g., through `msg.sender == from`, an explicit
   signed permit, or an operator approval).
3. Any user who previously approved the protocol has a live allowance. The attacker calls
   the function with `from = victim` and `to = attacker` (or deposits victim's tokens
   into an account the attacker controls) and the contract pulls the victim's tokens.
4. Variants include: arbitrary `spender` in an approve helper, swallow-revert / arbitrary
   call to `approve`, `permit` that does not bind `spender`/`owner`/`value`/`nonce`, and
   leftover allowance in a shared router used by another path.

## Variants

| Variant | What to look for |
|---|---|
| Public pull from arbitrary `from` | `depositFor(from, amount)`, `stakeFor`, `transferFrom(from, ...)` with no `from == msg.sender` or allowance-to-caller check |
| Victim as `from` in swap/redeem | Router/helper takes `from` or `owner` from calldata; pulls approved tokens and credits attacker |
| Allowance leftover | Contract/helper holds an allowance from users; any caller can route a spend through it to themselves |
| Arbitrary spender | `approve(spender, amount)` or `permit` helper where caller chooses spender and tokens come from the contract/victim |
| Permit binding bug | `permit(owner, spender, value, deadline, sig)` digest omits/binds wrong field; relayer can alter spender/value/owner (cross-tag IV03) |
| `safeTransferFrom` misuse | Uses `operator`/`from` from calldata without checking caller; ERC-721/1155 approvals drained |
| Approval reset missing | Unlimited approval to a router/pool that can be repurposed by user-supplied target/calldata (cross-tag AC03) |
| `transferFrom` return not checked | Fake/fee-on-transfer token behavior causes accounting mismatch (cross-tag TA02/IV01) |

## Where to look

```
rg -n "transferFrom|safeTransferFrom|approve\\(|increaseAllowance|permit\\(|allowance\\(" src
rg -n "depositFor|stakeFor|withdrawFor|redeemFor|from\\b|owner\\b|spender\\b" src
rg -n "safeApprove|forceApprove|approveMax|type\\(uint256\\)\\.max" src
```

Trace every token-pulling function: who controls `from`, who gets the resulting shares/
assets, and what allowance the caller must hold. Also inspect front-end/router approval
flows and helper contracts that hold user allowances.

## Audit questions

1. **Who is the `from` address?** Is it always `msg.sender`, or can caller supply another
   address? If caller-supplied, is there an authorization check beyond the ERC-20
   allowance held by the contract?
2. **Who receives the benefit?** If attacker calls `depositFor(victim, amount)`, do the
   shares/minted assets go to `msg.sender` or to `victim`? If to attacker, it is a drain.
3. **What allowance is used?** Does the victim approve this exact contract? Is the
   allowance still live? Could any caller trigger the pull?
4. **Can the attacker choose the spender/amount?** In approve/permit helpers, is
   `spender` fixed to the intended router and `amount` bounded by the caller's intent?
5. **Does `permit` bind all fields?** Owner, spender, value, nonce, deadline, chain id,
   verifying contract; is the signature consumed once? (cross-tag IV03/IV04)
6. **Are approvals left behind?** Does a route leave residual allowance to an arbitrary
   or attacker-influenced spender? Can a subsequent call use that allowance?
7. **Is there a callback/reentrancy during `transferFrom`?** Hook tokens can reenter
   before accounting updates (cross-tag RE04).

## Feasibility checklist

```
gain = min(victim_allowance, victim_balance, attacker_limit)
cost = gas (+ any setup/flash-loan fee only if an extra balance is required)
net  = gain - cost
```

- Confirm at least one victim has granted a non-zero allowance to the vulnerable
  contract at the fork block; estimate total spendable across holders.
- Check whether the function credits the attacker or only the victim. If it credits the
  victim, the attack may still work via share/price manipulation or by redirecting the
  output recipient.
- Verify any cap, per-user limit, pause, or allowlist; check if it can be bypassed by
  splitting addresses or looping.
- If a flash loan is needed to satisfy a minimum deposit, confirm the pulled approval
  can repay it in the same transaction.

## Vulnerable vs safe

```solidity
// VULNERABLE — pulls from arbitrary `from` and credits msg.sender
function depositFor(address from, uint256 amount) external returns (uint256 shares) {
    IERC20(token).transferFrom(from, address(this), amount);
    shares = amount * totalShares / totalAssets();
    _mint(msg.sender, shares);
}

// SAFE — pull only from caller, or verify explicit authorization
function deposit(uint256 amount) external returns (uint256 shares) {
    IERC20(token).safeTransferFrom(msg.sender, address(this), amount);
    shares = _previewDeposit(amount);
    _mint(msg.sender, shares);
}
```

If a relayer/operator flow is intended, require an EIP-712 permit signed by `from` that
binds spender, amount, nonce, deadline, chain id, and verifying contract, and consume
the nonce before the transfer. For ERC-721/1155 use `safeTransferFrom(msg.sender, ...)`
or verify `isApprovedForAll(from, msg.sender)`/token approval explicitly.

## Fix patterns

- Enforce `from == msg.sender` for user deposit/stake/swap pulls; avoid arbitrary `from`
  parameters entirely.
- If third-party pulling is required, require a signed permit bound to the exact
  spender/amount/nonce/deadline/domain and consume the nonce first.
- Fix approvals to exact amounts and reset to zero after use; never approve an
  attacker-influenced spender.
- Check `transferFrom` return values and measure balance deltas for fee-on-transfer
  tokens; use `SafeERC20`.
- Distinguish ERC-721/1155 owner/operator checks; never use a bare `from` parameter
  without verifying caller authority.
- Add tests: approve from victim, call `depositFor(victim, ...)` from attacker, assert
  attacker cannot receive shares/value; test permit replay and field tampering.

## Common false positives

- Function pulls only from `msg.sender`, and shares/recipient are bound to `msg.sender`.
- `from` is caller-supplied but the function only credits `from` (self-deposit on behalf
  of another); still verify no third party loses funds.
- The protocol contract has no live victim allowances at the fork block and cannot
  acquire them through a public approve/permit path.
- `safeTransferFrom` is called on the caller's own token/NFT with the caller as `from`.
- A permit flow correctly binds all fields, validates the signer, consumes the nonce, and
  cannot be replayed or altered (cross-check IV03/IV04).
