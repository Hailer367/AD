# AC03 — Unvalidated / Arbitrary External Call

**Core invariant:** Calls that use a user-controlled target, calldata, selector, or
delegatecall destination must be constrained to an allowlisted target/selector and must
never let the caller direct the contract to move its own funds, set its own approvals,
or overwrite its own storage outside the intended action.

**One-line test:** Can an attacker supply a call target, calldata, swap target,
delegatecall module, or multicall destination that makes the contract transfer its
holdings, approve the attacker, call a privileged function on itself, or alter its own
storage?

**Priority:** Highest. Arbitrary calls combine with token balances and approvals the
contract already holds; one unvalidated target can drain everything.

**Flash-loan lens:** Usually **not needed** — the contract's own balances/approvals are
the target. A loan only matters if the arbitrary call must carry a token amount the
contract does not currently hold, or if a swap/route must trade borrowed capital to
create the funds being drained. Direct calls to `transfer`/`approve`/privileged
self-calls are atomic anyway; report the root cause without forcing a loan.

---

## Mechanism

1. A contract exposes a generic call helper: `execute(target, data)`, `multicall`,
   `swap`, `route`, `bridge`, `relay`, `batch`, `proxy`, `callContract`, or a
   router/adapter that forwards user-supplied calldata.
2. The target/calldata/selector is not restricted to an allowlist, or the check is
   incomplete (checks target but not selector/arguments, checks `to` but not `data`,
   allows calling `self`, allows `delegatecall` to an arbitrary address).
3. Attacker passes the contract itself (or a token the contract holds) as target and
   encodes `transfer(attacker, balance)`, `approve(attacker, max)`, `withdraw(attacker)`,
   or a function that writes a privileged storage slot. For delegatecall, attacker points
   to their own library/contract that writes owner/admin/implementation storage.
4. If the contract is msg.sender to the target, the target sees the contract's
   authority and balances; value leaves immediately.

## Variants

| Variant | What to look for |
|---|---|
| Arbitrary call target | `target.call(data)` / `functionCall` where both target and data come from caller |
| Arbitrary delegatecall | `target.delegatecall(data)` — target not immutable, not allowlisted, or calldata selector not constrained |
| Swap/route target injection | Router or swap `target`/`pool` parameter controlled by user; approval goes to arbitrary spender |
| Multicall self-call | Multicall lets the caller encode a call to the same contract, bypassing per-function access control or `msg.sender` assumptions |
| Batch executor | `executeBatch` calls arbitrary targets while holding approvals/roles; caller not restricted or target not allowlisted |
| Adapter/module call | User selects implementation/adapter contract or module address; adapter runs with the core contract's storage/balance |
| Callback/forwarder | `callExternal` preserves original sender or calls back into privileged functions |
| Unchecked return / low-level call | `.call` return ignored, allowing partial execution or silent failure combined with state updates |
| Arbitrary token call | Calls `token.call(data)` with attacker-supplied token address/calldata (e.g., fake token returning manipulated values) |

## Where to look

```
rg -n "\\.call\\{|\\.call\\(|delegatecall|staticcall|functionCall|functionCallWithValue" src
rg -n "multicall|execute|batch|target|calldata|selector|adapter|module|router|swap" src
rg -n "abi\\.encode|abi\\.encodeWithSelector|abi\\.encodeWithSignature" src
rg -n "safeApprove|approve\\(|transfer\\(" src
```

Read every place where a contract invokes an external address that came from a user
parameter, event, registry, or callback. Check the target's position: if the contract
holds tokens/roles/approvals, an arbitrary call is critical.

## Audit questions

1. **Can the caller choose the target?** Is it validated against an immutable/owner
   allowlist or derived deterministically from validated inputs?
2. **Can the caller choose the calldata or selector?** If target is allowlisted, can the
   caller still invoke an unintended function on that target (e.g., `transfer` vs
   `balanceOf`)? Are all arguments constrained?
3. **Can the target be the contract itself or a token it holds?** Does the call happen
   with the contract as `msg.sender`? Can it move the contract's own tokens or approvals?
4. **Is `delegatecall` reachable?** If so, can the implementation write owner/admin/
   implementation slots or self-destruct? Is the target immutable and trusted?
5. **Is there reentrancy?** An arbitrary call can call back into the contract before
   state updates (cross-tag RE01/RE02).
6. **Does the helper preserve authorization correctly?** A `multicall` that executes
   calls on `address(this)` changes `msg.sender` to self; functions protected only by
   `msg.sender == owner` might be bypassed or behave differently when called by self.
7. **What value can be extracted?** Native token, ERC-20 balances, allowances, minted
   positions, roles/storage, or funds unlocked by changing config.

## Feasibility checklist

```
gain = contract_balances + value_of_approvals + value_unlocked_by_storage_write
cost = gas (+ flash-loan fee only if a token balance/amount must be topped up)
net  = gain - cost
```

- Verify the contract holds tokens or has approvals/roles worth stealing at the fork
  block.
- Confirm the attacker can supply the malicious target/calldata through an unprivileged
  entrypoint (not only an admin/test function).
- For multicall self-call, verify whether the outer guard resets `msg.sender` to self and
  whether inner functions accept self.
- For arbitrary target requiring token value, determine whether borrowed funds can be
  repaid from the target's existing balance in the same transaction.
- Check for allowlist/modifier gates that actually bind target and selector.

## Vulnerable vs safe

```solidity
// VULNERABLE — user chooses target and calldata; contract may hold approvals/funds
function execute(address target, bytes calldata data) external {
    (bool ok, ) = target.call(data);
    require(ok, "call failed");
}

// SAFE — immutable allowlisted target + constrained selector/arguments, no self-call
function execute(bytes calldata data) external onlyRole(EXECUTOR_ROLE) {
    address target = immutableAdapter; // not user-controlled
    bytes4 sel = bytes4(data[:4]);
    require(sel == IAdapter.forward.selector, "selector");
    (bool ok, ) = target.call(data);
    require(ok, "call failed");
}
```

For an adapter/swap router, require both the router/target and the token/pool to match
immutable configuration or a governance allowlist, and restrict the calldata selector to
the intended operation. Never allow `delegatecall` to a caller-supplied address.

## Fix patterns

- Remove caller-controlled target/calldata where possible; expose typed, purpose-built
  functions instead of a generic call helper.
- If a generic executor is required, enforce an allowlist of targets **and** selectors,
  validate arguments (token, recipient, amount), and prevent `target == address(this)`
  unless explicitly safe.
- Never use `delegatecall` with a user-controlled target; use immutable libraries or
  audited module addresses registered by governance, and protect storage layout.
- Ensure approvals are granted per exact amount to the expected spender and reset after
  use; never leave unlimited approvals to arbitrary call targets.
- Do not combine an unchecked low-level call with state changes that assume success;
  check both the return flag and return data.
- Add tests that attempt to call `transfer`/`approve` on the contract itself, call a
  malicious implementation, and invoke privileged self-functions through multicall.

## Common false positives

- Target and selector are both hardcoded or immutable, and the user only supplies a
  bounded argument that cannot redirect funds.
- Allowlisted router calldata is validated against exact desired token/recipient/min-out
  (still check for arbitrary `to`/`path` issues, cross-tag IV02).
- The contract holds no tokens, approvals, or privileged state reachable by the call,
  and the call cannot affect other users' accounting.
- `delegatecall` target is immutable, audited, and storage layout is verified; the caller
  can only choose an allowed operation.
- A restricted admin-only executor with a timelock/multisig is the intended trusted
  caller (still verify the admin cannot be taken over via AC01/AC02/AC05).
