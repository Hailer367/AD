# AC01 — Privileged Function Missing Authorization

**Core invariant:** Every function that moves user/protocol value, mints or burns value
tokens, changes critical configuration, or invokes external contracts must have an
effective caller check that an unprivileged attacker cannot satisfy or bypass.

**One-line test:** Is there any external/public function that transfers tokens, mints or
burns, sets fees/recipients/parameters, upgrades/initializes state, or calls arbitrary
targets without an effective `onlyOwner` / role / signature / caller check on every code
path?

**Priority:** Highest. Missing authorization is one of the most direct total-loss bugs:
the attacker often needs no capital, no callback, and no setup.

**Flash-loan lens:** Usually **not needed** — a missing caller check is free money for the
first caller. A flash loan may only help if the function has a balance/amount threshold,
a cap tied to caller liquidity, or multi-step accounting that needs temporary capital;
in that case verify the loan fee is smaller than the extraction and that the drain can
complete atomically. Do not invent a loan requirement for an open `sweep()`/`mint()`.

---

## Mechanism

1. A privileged operation is implemented as `public`/`external`: `withdrawERC20`,
   `rescueToken`, `sweep`, `setFee`, `setOracle`, `setTreasury`, `claim`, `mint`,
   `burn`, `pause`, `setOperator`, `execute`, `batch`, `setRewardRate`, etc.
2. The intended guard is absent, placed on the wrong function, checks the wrong role,
   is only applied to an overload, or returns early on a branch.
3. The attacker calls the function directly and moves the contract's holdings, grants
   themselves a role, mints value tokens, or changes parameters that unlock another drain.
4. Extraction ends at the attacker's balance; no further transaction is needed.

## Variants

| Variant | What to look for |
|---|---|
| No guard on value transfer | `withdraw`, `sweep`, `rescue`, `claim`, `collect`, `transferAnyERC20`, `removeLiquidity` |
| Unprotected state setter | `setFeeReceiver`, `setRewardRate`, `setMinAmount`, `setPool`, `setOracle`, `setPrice` |
| Unprotected mint/burn | Public `mint`, `burnFrom`, `issue`, `rebase`, `credit`, `airdrop` |
| Role bypass | Guard checks `tx.origin`, a public role constant, `msg.sender == owner()` where `owner` is unset/attacker-settable, or only checks an irrelevant address |
| Branch bypass | Guard is inside an `if` that attacker skips, or only on one overload/path |
| Delegatecall/forwarded call | A public helper executes a call with the helper's own privileges; target/calldata is user-controlled |
| Missing pause/status gate | Function is meant to be callable only while active/unpaused, but the check is absent or inverted |
| Unprotected callback/execute | Executor/keeper/receiver function trusts caller-supplied target or payload without authorization |

## Where to look

```
rg -n "external|public" src
rg -n "onlyOwner|onlyRole|hasRole|require\\(msg\\.sender|msg\\.sender ==|tx\\.origin|AccessControl|Ownable" src
rg -n "function (withdraw|sweep|rescue|claim|mint|burn|set|update|collect|execute|batch|transfer)" src
```

Check every modifier definition too: a modifier that is empty, checks the wrong variable,
or is missing on one overload is a finding. Inspect constructors and inherited contracts
for unset owner/admin values (cross-tag **AC02/AC05**).

## Audit questions

1. **Enumerate all privileged operations** and map each to the caller restriction in
   source and deployed bytecode. Does every path enforce the restriction?
2. **Who can become owner/admin?** Is the owner a deployer EOA, a timelock, a multisig,
   an uninitialized proxy, or an attacker-settable address?
3. **What does the function change?** Token balance, supply, approvals, external call
   target, fee recipient, oracle/price, pause state, role assignment, implementation.
4. **Can the attacker cause the guard to pass?** Spoofed caller (`tx.origin`, forwarder),
   role granted by an earlier public function, `msg.sender` equal to a public contract
   the attacker controls, or guard checked after an external call.
5. **What is the extraction ceiling?** Contract token balances, protocol-owned funds,
   mintable value, allowances, or downstream TVL unlocked by parameter change.
6. **Is it repeatable?** Can the attacker drain multiple tokens/loops or only a bounded
   residual? Does a cap or balance check limit the attacker?

## Feasibility checklist

```
gain = contract_balance + value_unlocked_by_parameter_change + minted_value
cost = gas (+ any temporary balance or flash-loan fee if a threshold requires it)
net  = gain - cost
```

- Confirm the function is reachable from an ordinary account with no special role.
- Confirm the target token/contract is live and holds enough value to matter.
- Check whether another guard outside the function (e.g., a global `whenNotPaused`, an
  executor contract, or a whitelist) blocks the call.
- If a parameter change is needed first, include both steps and verify the second step is
  authorized by the first.
- For mint/supply functions, check whether the minted token has a redeem market or
  protocol liquidity to extract real value.

## Vulnerable vs safe

```solidity
// VULNERABLE — any caller can drain or reconfigure
function rescue(address token, address to, uint256 amount) external {
    IERC20(token).transfer(to, amount);
}

function setFeeRecipient(address r) external {
    feeRecipient = r;
}

// SAFE — explicit role/owner check on every path
function rescue(address token, address to, uint256 amount)
    external onlyRole(RESCUE_ROLE)
{
    require(to != address(0), "recipient");
    IERC20(token).transfer(to, amount);
}

function setFeeRecipient(address r) external onlyRole(FEE_ADMIN_ROLE) {
    require(r != address(0), "recipient");
    feeRecipient = r;
}
```

For upgrade/initialization-adjacent bugs, see **AC02** and **AC05**. For authorization
bypassed via caller identity, see **AC06**. For user-controlled targets in a public
helper, see **AC03**.

## Fix patterns

- Apply a non-bypassable caller check (`onlyOwner`, `onlyRole`, explicit `require`) to
  every state-changing function, overload, and branch that needs it.
- Use a two-step ownership/role transfer (`transferOwnership` / `acceptOwnership`) with
  zero-address checks; prefer multisig/timelock for treasury and upgrade powers.
- Do not check `tx.origin`; authorize `msg.sender` or a verified role/signature.
- Separate user-facing permissionless functions from admin functions by contract or
  interface where practical; do not rely on an external wrapper alone.
- For public executors, enforce target allowlists and selector allowlists, and never let
  the caller receive the contract's own funds unless explicitly intended.
- Add invariant/unit tests that call every privileged function from an unprivileged
  account and assert revert.

## Common false positives

- Functions that only affect the caller's own balance/position (e.g., withdraw own
  deposit, claim own reward) — check whether the accounting must still be validated
  (cross-tag TA01/TA06/IV01).
- View/pure helpers that cannot change state or move value.
- Permissionless keeper functions whose effect is bounded, non-extractive, and cannot
  be redirected to an attacker (verify the parameters, caps, and recipient are fixed).
- Functions protected by an inherited modifier or an upstream executor/registry that
  actually enforces the gate; verify the whole call chain and deployed bytecode.
- A setter that is intentionally permissionless but only accepts values validated by an
  immutable configuration (still verify there is no value-moving downstream path).
