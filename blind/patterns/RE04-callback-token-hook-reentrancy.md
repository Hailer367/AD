# RE04 — Callback / ERC777 / Token-Hook Reentrancy

**Core invariant:** When a contract transfers, mints, or burns a callback-capable token,
sends native ETH, or interacts with a callback-enabled receiver/lender, all accounting it
expects the callback recipient to observe must be finalized before the hook runs (and/or
protected by an effective reentrancy guard). Supporting arbitrary hook-capable tokens
must not create a reentrant path into value-moving functions.

**One-line test:** Does a token transfer/mint/burn or native ETH interaction invoke a
recipient/sender hook (ERC-777/677/1363, ERC-721/1155 receiver, lender callback, ETH
receive/fallback) before the contract updates balances/shares/supply/debt, letting the
hook reenter and extract value?

**Priority:** High. Hooks are easy to overlook because the code looks like ordinary
`transfer`/`safeTransfer` calls; any accepted hook-capable token turns them into
reentrancy entrypoints.

**Flash-loan lens:** **Strong.** The initial transfer/hook may require the attacker to
hold tokens or trigger a deposit/withdraw; flash capital can supply that and be repaid
from the reentrant drain. Verify the token is accepted on the target path, the hook fires
during the vulnerable call, and the loan can be repaid inside the same callback chain.
If the attacker can trigger the hook with own funds and no threshold, no loan is needed.

---

## Mechanism

1. A contract performs an operation involving a callback-capable token or native ETH:
   - `transfer`/`safeTransfer`/`transferFrom` on an ERC-777 token invokes
     `tokensToSend` (sender hook) and `tokensReceived` (recipient hook);
   - ERC-677 `transferAndCall`/`transferAndCall` invokes `onTokenTransfer` on the
     recipient;
   - ERC-1363 `transferAndCall`/`transferFromAndCall` invokes `onTransferReceived`;
   - ERC-721/1155 `safeTransferFrom` invokes `onERC721Received`/`onERC1155Received`;
   - native ETH `call{value:...}` invokes recipient `receive`/`fallback`;
   - a flash-lender/arbitrary callback invokes attacker code mid-operation.
2. The target contract's state (user balance, share supply, debt, processed flag,
   reserves) is not yet updated (or guard missing) when the hook runs.
3. Attacker's hook contract reenters a value-moving function (withdraw, redeem, borrow,
   claim, deposit, or even the same transfer path) while state is stale, extracting
   additional funds.
4. Control returns; outer function completes updates, potentially overwriting/compounding
   inconsistency; attacker keeps the extra value.

## Variants

| Variant | What to look for |
|---|---|
| ERC-777 sender/recipient hooks | `tokensToSend` runs before sender balance decrement; `tokensReceived` runs after recipient credit but before contract-level accounting |
| ERC-677 `onTokenTransfer` | Recipient contract hook called during `transferAndCall`; target state not updated |
| ERC-1363 `onTransferReceived` | Hook called during transfer/transferFromAndCall before accounting finalizes |
| ERC-721/1155 receiver hooks | `safeTransferFrom` calls recipient hook during NFT deposit/transfer; reenter claim/withdraw/mint |
| Native ETH receive/fallback | `call{value:...}` runs arbitrary recipient code before balance/owed update |
| Lender/flash callback | Lender calls `executeOperation`/`onFlashLoan` while protocol state is mid-operation; callback calls protocol |
| Hook token in reward/fee payout | Reward/fee transfer to user triggers hook before rewardDebt/processed update |
| Burn/mint hook ordering | Hook during mint/burn sees totalSupply/balance stale; reenter mint/redeem |
| Whitelist bypass | Contract assumes only standard ERC-20 tokens but accepts arbitrary user-listed token (hook-capable) |

## Where to look

```
rg -n "transfer\\(|safeTransfer\\(|transferFrom\\(|safeTransferFrom\\(|_mint\\(|_burn\\(" src
rg -n "call\\{value|\\.send\\(|\\.transfer\\(" src
rg -n "tokensReceived|tokensToSend|onTokenTransfer|onTransferReceived|onERC721Received|onERC1155Received|IERC777|IERC677|IERC1363|ERC777" src
rg -n "executeOperation|onFlashLoan|receiveFlashLoan|uniswapV2Call|uniswapV3FlashCallback|callback" src
```

Determine which tokens/recipients the protocol accepts and whether their transfer/mint/
burn invokes external code. Check any token allowlist/registration: if users can add an
arbitrary token, a hook-capable token can be used even if the protocol only intends
standard ERC-20s.

## Audit questions

1. **Which token standards/callbacks are accepted?** Does the protocol allow arbitrary
   user-supplied tokens, or an allowlist that includes ERC-777/677/1363/721/1155-capable
   assets? Can an attacker deploy a malicious token that calls back during transfer?
2. **Order of accounting vs transfer/hook:** Are balances, shares, totalSupply, debt,
   and processed flags updated before or after the transfer/mint/burn? Does any callback
   happen between asset movement and state finalize?
3. **Reentrancy guard:** Is there a shared `nonReentrant` / lock on all functions the
   hook could call? Does the guard work in proxy/clone contexts (cross-tag RE05)?
4. **Native ETH send:** Does the contract send ETH via `call` before state updates? Can
   the recipient fallback reenter? Is a pull-payment pattern possible?
5. **Callback verification:** For lender/arbitrary callbacks, does the contract verify
   the caller is the expected provider and bind the request/state? Or can an attacker
   call the callback directly?
6. **Post-callback consistency:** After the hook returns, does the outer function
   overwrite balances/state computed before the hook, double-count transferred amounts, or
   assume no state changed during the hook?
7. **Can the hook call a second function** (cross-tag RE02) not covered by the guard?

## Feasibility checklist

```
gain = extra_value_extracted_via_hook_reentry
cost = gas + flash_fee (if flash-funded) + token transfer/hook gas + any deposit cost
net  = gain - cost
```

- Build a minimal attacker token/receiver implementing the relevant hook(s) and verify
  the target path invokes it before the state update.
- Trace the reentrant call and show it succeeds (no guard/lock) and extracts value; count
  what state is stale at that moment.
- Verify the target accepts the hook token (or the hook-triggering path is reachable with
  a supported token/NFT/ETH send).
- If a flash loan is needed, ensure the borrowed capital can be repaid from the drained
  assets inside the same callback/transaction and check lender callback compatibility.
- Test on a fork at the pre-exploit block with the actual token behavior; do not assume
  `transfer` is callback-free.

## Vulnerable vs safe

```solidity
// VULNERABLE — accepts arbitrary tokens; sends before updating balance; ERC-777 hook reenters
function withdraw(uint256 amount) external {
    require(balance[msg.sender] >= amount, "balance");
    IERC20(token).transfer(msg.sender, amount); // ERC-777 tokensReceived hook here
    balance[msg.sender] -= amount;
}

// SAFE — accounting first, shared guard, and reject/measure hook tokens if unsupported
function withdraw(uint256 amount) external nonReentrant {
    require(balance[msg.sender] >= amount, "balance");
    balance[msg.sender] -= amount;
    balanceDeltaSafeTransfer(token, msg.sender, amount);
}

// For native ETH:
function withdrawETH(uint256 amount) external nonReentrant {
    require(balance[msg.sender] >= amount, "balance");
    balance[msg.sender] -= amount;
    (bool ok, ) = msg.sender.call{value: amount}("");
    require(ok, "send");
}
```

If the protocol cannot support hook-capable tokens, enforce a strict token allowlist or
explicitly reject known hook interfaces (and still update state before transfers). For
ERC-721/1155, use safe transfer carefully or update accounting before calling the
receiver hook.

## Fix patterns

- Finalize all accounting before any transfer/mint/burn/hook; apply checks-effects-
  interactions uniformly even when using standard ERC-20 functions.
- Use a shared `nonReentrant` guard covering every entrypoint that moves value; verify
  guard behavior under proxies/clones (cross-tag RE05).
- Restrict accepted assets to a curated allowlist that excludes hook-capable tokens if
  the protocol cannot handle reentry; if supporting them, test with a real ERC-777/677/
  1363 mock and use guards/balance-delta accounting.
- For native ETH, update state first and prefer pull payments; verify the send's gas
  cannot be used to reenter before accounting.
- For lender/arbitrary callbacks, require `msg.sender == expectedProvider`, validate the
  initiator/request id, and guard callback bodies; do not let external callbacks call
  arbitrary protocol functions while state is in flight.
- Add tests with malicious hook tokens and receiver contracts that reenter every value
  function from the hook; assert reentry reverts or yields no profit.

## Common false positives

- The contract strictly allowlists only non-hook standard ERC-20 tokens, rejects user-
  supplied tokens, and never sends native ETH to attacker contracts; verify the allowlist
  and path.
- Accounting is updated before the transfer/hook, and the hook sees consistent state;
  verify the exact order including mint/burn and totalSupply/totalAssets updates.
- A shared reentrancy guard covers all functions the hook can call, and reentry reverts.
- The hook-capable token/NFT is not usable on the vulnerable path (e.g., only a trusted
  non-hook asset is transferred to the user), so the callback cannot reach attacker code.
- The hook runs only after the operation is fully complete and cannot extract more than
  the caller's own entitled balance.
