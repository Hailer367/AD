# AC06 — Caller Impersonation / Spoofing

**Core invariant:** An authorization decision based on caller identity must use a value
the attacker cannot influence — normally `msg.sender` on the current call, possibly a
cryptographically verified meta-transaction sender. `tx.origin`, unvalidated forwarder
suffixes, `extcodesize`/constructor assumptions, and caller-supplied addresses must not
be trusted as identity.

**One-line test:** Can an attacker make a privileged branch believe it is being called by
a trusted EOA/contract/forwarder/operator when the real caller is the attacker, via
`tx.origin`, `_msgSender()`/EIP-2771 suffix, meta-transaction relay, constructor-time
code checks, or caller-supplied `sender` fields?

**Priority:** High. Spoofing bypasses otherwise-present access control and can give
direct access to withdraw/mint/config functions.

**Flash-loan lens:** Usually **not needed** — identity spoofing is a direct authorization
bypass. A loan only matters if the spoofed role can additionally pull approved funds or
borrow against a flash-supplied balance; the root cause remains caller impersonation. Do
not label it a flash-loan bug.

---

## Mechanism

1. A contract authenticates callers with a flawed signal:
   - `require(tx.origin == owner)` / `tx.origin` used as the caller;
   - a meta-transaction forwarder pattern appends the supposed sender to calldata and
     `_msgSender()` decodes it without checking that the call came from the trusted
     forwarder;
   - the contract trusts a caller-supplied `sender`/`user`/`operator` argument;
   - `extcodesize(caller) == 0` is used to allow "EOA-only" actions, which is true while
     a contract is still in its constructor;
   - a callback trusts `msg.sender` to be a known pool/router but the attacker can call
     the callback directly or deploy a contract at the expected address;
   - `isContract` or `address(this)` assumptions break under delegatecall/proxy context.
2. Attacker triggers the spoofed path, optionally through an intermediate contract so
   `tx.origin` is the victim/owner, or by deploying/calling during construction to pass
   an EOA check.
3. The privileged action executes (transfer, mint, config, role grant) for the attacker.

## Variants

| Variant | What to look for |
|---|---|
| `tx.origin` authorization | `require(tx.origin == owner)`, `tx.origin` used as `msg.sender` equivalent; phishing an owner through any contract call |
| Unvalidated EIP-2771 forwarder | `_msgSender()` reads last 20 bytes of calldata without `require(msg.sender == trustedForwarder)` |
| Meta-tx relay spoof | Relayer/executor accepts caller-supplied `from`/`sender` without signature or with signature over wrong fields |
| Caller-supplied identity argument | `withdrawFor(address user)`, `onlyOperator(operator)` where `operator` is external input not bound to `msg.sender` |
| Constructor/code-size bypass | `require(msg.sender.code.length == 0)` or `isContract` gate; attacker calls from a constructor before code is deployed |
| Callback caller spoof | Public callback trusts `msg.sender == pool` but attacker can invoke it or impersonate through a router |
| Delegatecall context | `address(this)` / `msg.sender` assumptions inside a module executed via delegatecall; `msg.sender` is the outer caller of the proxy |
| Signature-derived caller | `ecrecover` result used without zero check or with wrong digest (cross-tag IV03), or a signed message not bound to `msg.sender`/nonce |

## Where to look

```
rg -n "tx\\.origin|_msgSender|isTrustedForwarder|trustedForwarder|forwarder|meta.?tx|ERC2771" src
rg -n "msg\\.sender|extcodesize|code\\.length|isContract|sender\\b|operator\\b|caller\\b" src
rg -n "function .*For\\(|onlyOperator|require\\(.*==.*\\)" src
```

Check every authorization branch that does not directly compare `msg.sender` to a role
or owner. Inspect inherited meta-transaction base classes and whether a forwarder is
actually configured/used on the deployed contract.

## Audit questions

1. **What exactly is authenticated?** Map each guard to `msg.sender`, role, signature, or
   a derived `_msgSender()`. Could an attacker control any input to that derivation?
2. **Is `tx.origin` used?** Even if the check is `tx.origin == owner`, can the owner be
   induced to call an attacker contract (phishing/approval flow)? Prefer direct
   `msg.sender` role checks.
3. **Meta-transaction trust:** does the contract verify `msg.sender == trustedForwarder`
   before decoding appended sender? Is the forwarder address initialized and correct?
   Does the signature/nonce bind the real sender, target, value, and chain?
4. **EOA/code-size checks:** can the caller be a contract under construction? Does the
   check protect a value-moving action? Would a minimal proxy or constructor bypass it?
5. **Caller-supplied identity args:** are `from`/`onBehalfOf`/`owner` parameters checked
   against `msg.sender` or a valid approval/signature (cross-tag AC04)?
6. **Callback sender assumptions:** can an attacker deploy/call a contract that matches
   the expected callback address, or trigger the callback through a legitimate router
   while supplying arbitrary parameters?
7. **Delegatecall context:** when a module is called via delegatecall, `msg.sender` is
   preserved from the outer call; does the module assume it is the proxy/admin?

## Feasibility checklist

```
gain = value_unlocked_by_spoofed_role (withdraw, mint, config, upgrade, allowance pull)
cost = gas + any phishing/setup cost (+ flash-loan fee only if a balance threshold)
net  = gain - cost
```

- Verify the spoofed path is reachable by an attacker contract/account at the fork block.
- For `tx.origin`, assess realistically whether a privileged account/contract can be
  induced to make the call (e.g., via a user-facing function that calls attacker input).
  If no realistic caller exists, label as a hypothesis/lower confidence.
- For meta-tx spoofing, confirm the deployed contract uses the vulnerable `_msgSender()`
  and that the attacker can call `execute`/`forward` directly.
- For code-size bypass, verify the target action can be completed during construction
  (constructor execution) and that balances/state are already available.

## Vulnerable vs safe

```solidity
// VULNERABLE — tx.origin auth; attacker contract can be the immediate caller
function sweep(address token) external {
    require(tx.origin == owner, "not owner");
    IERC20(token).transfer(msg.sender, IERC20(token).balanceOf(address(this)));
}

// VULNERABLE — _msgSender trusts appended suffix without forwarder check
function _msgSender() internal view returns (address) {
    address sender;
    bytes calldata data = msg.data;
    if (data.length >= 20) {
        assembly { sender := shr(96, calldataload(sub(calldatasize(), 20))) }
        return sender;
    }
    return msg.sender;
}

// SAFE — explicit role check and validated trusted forwarder
function sweep(address token) external onlyRole(RESCUE_ROLE) {
    IERC20(token).safeTransfer(treasury, IERC20(token).balanceOf(address(this)));
}

function _msgSender() internal view returns (address) {
    if (msg.sender == trustedForwarder && msg.data.length >= 20) {
        return address(bytes20(msg.data[msg.data.length - 20:]));
    }
    return msg.sender;
}
```

Use OpenZeppelin `ERC2771Context` / `AccessControl` with a trusted forwarder initialized
at deployment, or explicit EIP-712 meta-transaction verification.

## Fix patterns

- Authorize with `msg.sender` + `AccessControl` roles/ownership; never use `tx.origin`
  for auth.
- For meta-transactions, require `msg.sender == trustedForwarder` (immutable or
  initialized once) and bind the sender into a signed EIP-712 struct with nonce,
  deadline, chain id, target, value, and calldata; consume the nonce before executing.
- Remove `from`/`onBehalfOf` arguments or require they equal `msg.sender` or carry a
  valid permit/approval (cross-tag AC04/IV03).
- Do not use `extcodesize`/`isContract` as an authorization primitive; if an EOA-only
  intent is required, verify via signature or explicitly document the limitation.
- Guard every callback with an immutable provider address and bind callback parameters to
  an in-flight request id; never trust `msg.sender` alone when the call can be public.
- Add tests: call privileged functions from an attacker contract that makes the victim
  the `tx.origin`; call a forwarder function with a forged suffix; call "EOA-only"
  functions from a constructor.

## Common false positives

- `tx.origin` appears only in logs/events or a non-security comparison, not in an
  authorization branch controlling value.
- `_msgSender()` is from a standard library and the contract sets a real immutable
  trusted forwarder, verifying `msg.sender` before decoding.
- Caller-supplied `user`/`from` arguments are always checked against `msg.sender` or a
  valid signature/allowance before value moves.
- Code-size checks are used only for non-security behavior (e.g., preventing certain
  contract callers in a hook) and cannot bypass a value-moving guard.
- The callback is only callable by an immutable deployed pool and the attacker cannot
  control parameters or create a matching caller.
