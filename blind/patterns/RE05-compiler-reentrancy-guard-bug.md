# RE05 — Compiler / Reentrancy-Guard Bug

**Core invariant:** A declared reentrancy guard or language-level safety feature must be
effective in the **deployed bytecode** for every protected path. Compiler bugs, optimizer/
codegen issues, guard-key collisions, storage-slot overlap, inheritance overrides, or
proxy storage layout mistakes must not silently remove or weaken the lock.

**One-line test:** Does the target compile with a known-buggy compiler version or settings,
or does its `nonReentrant`/lock implementation have a key collision, storage-slot
collision, missing modifier application, or reset-before-call flaw that lets a callback
reenter a supposedly guarded function?

**Priority:** Medium-High in frequency, Critical in impact. Most protocols with guards are
safe; this card is for verifying the guard is real when source alone looks protected.

**Flash-loan lens:** **Conditional.** The root cause is the guard/compiler failure, not
the loan. If bypassing the guard enables an atomic callback drain (same as RE01/RE02/RE04),
flash capital may fund the required deposit/swap and be repaid from the drain. Verify the
guard bypass is actually reachable and that the resulting reentry extracts value after
fees; no loan is needed if attacker-owned funds suffice.

---

## Mechanism

1. **Guard implementation flaw:**
   - `nonReentrant` uses a per-function key in a mapping; two functions share the same
     key or a function is missing the modifier, so reentry into a different key succeeds
     (cross-tag RE02);
   - the lock is set and reset around the wrong scope (reset before the external call, or
     set only in one branch/overload);
   - the lock storage slot collides with another variable in a proxy or inherited
     contract (e.g., implementation/owner slot), so the lock reads/writes wrong storage;
   - `ReentrancyGuard` state is not initialized correctly for a clone/proxy or a custom
     assembly constant slot overlaps another slot;
   - modifier is overridden in a derived contract, or an override omits the guard;
   - a guard checks `tx.origin`/caller instead of global state, allowing a different
     caller contract to reenter.
2. **Compiler/language bug:**
   - known language compiler bugs affecting storage layout, optimizer, or modifiers
     (e.g., early versions with documented nonreentrant/storage bugs, optimizer
     miscompilation around storage writes/immutables, ABI/storage collisions);
   - codegen removes/reorders a state write or guard due to an optimizer/IR bug or
     invalid assembly;
   - the deployed bytecode differs from the audited source (different compiler settings,
     implementation/source mismatch, patched bytecode).
3. During a callback, the attacker enters a function the source claims is guarded (or
   the guard state is corrupt), observes stale state, and extracts value as in RE01/RE02/
   RE04. The guard failure is the root cause; the extraction is the exploit.

## Variants

| Variant | What to look for |
|---|---|
| Guard key collision | Multiple functions share one `nonReentrant` key; reentry through another function with the same/different key not blocked |
| Missing modifier on overload/branch | Guard on one implementation/overload but not the other or on an inherited function calling internal unguarded logic |
| Lock reset too early | Lock cleared before external call/transfer; or function returns/assembles past reset |
| Storage slot collision in proxy | Guard slot overlaps proxy admin/implementation/owner or business variable; lock writes corrupt state or is always false |
| Clone/proxy guard uninitialized | Guard state at zero/collision means first call / reentry passes; delegatecall uses proxy storage |
| Inheritance override | Derived contract overrides a guarded virtual function without the modifier or with a no-op modifier |
| Compiler/optimizer bug | Old compiler version with known codegen/storage/optimizer bug; via-IR vs legacy difference; bytecode not matching source |
| Assembly guard flaw | Custom assembly lock uses wrong slot, overwrites memory/storage, or is bypassable |
| Transcendental/transient lock | Transient storage guard not cleared on revert/callback path or behaves differently across frames; verify EVM version support |

## Where to look

```
rg -n "nonReentrant|ReentrancyGuard|_status|_locked|entered|inCall|modifier" src
rg -n "pragma solidity|vyper|solc|via_ir|viaIR|optimizer|optimizer_runs|evm_version" foundry.toml hardhat.config.* src
rg -n "assembly|sstore|sload|tstore|tload|keccak256\\(.*nonReentrant|overlap|storage" src
rg -n "override|virtual|super\\." src
```

Inspect compiler/version configs, build artifacts, deployed bytecode vs source, storage
layout, and every guard definition. For proxy systems, compute storage slots of the guard
and inherited contracts and check for collisions. Check whether the deployed
implementation bytecode matches the verified source/settings.

## Audit questions

1. **What compiler/language version and settings?** Are they affected by any known
   storage, optimizer, codegen, or modifier bugs? Does the deployed bytecode match the
   source and settings?
2. **How is the guard implemented?** Per-contract shared boolean, per-function key,
   transient storage, or custom assembly? Does it protect the *global* set of functions
   sharing state, or only self-reentry?
3. **Are all paths guarded?** Overloads, virtual overrides, inherited functions, fallback/
   receive, and any function that can be reentered through another guarded function.
4. **Storage layout:** In proxies/clones/derived contracts, does the guard slot overlap
   any admin/implementation/business variable? Is the guard state initialized correctly
   in proxy/clone storage?
5. **Modifier semantics:** Does the modifier set the lock before the body, check it on
   entry, and reset only after successful completion? Does a revert or nested call leave
   it in a safe state? Does an early return skip reset or bypass the body lock?
6. **Bytecode verification:** Can you test the deployed bytecode on a fork with a
   reentrant attacker contract and observe whether the guard actually blocks the call?
   Compare source-compiled bytecode with deployed bytecode if source/build settings are
   available.
7. **Does the guard failure actually enable extraction?** A guard bug only matters if
   there is a reachable external call/hook and a stale-state value path behind it
   (validate with RE01/RE02/RE04).

## Feasibility checklist

```
gain = value_extractable_by_reentry_enabled_by_guard_failure
cost = gas + flash_fee (if flash-funded) + reentry setup
net  = gain - cost
```

- Demonstrate the guard is ineffective on the actual compiled/deployed artifact (fork
  bytecode or exact compiler output), not just a theoretical source reading.
- Identify the callback/reentry trigger and the value path that becomes reachable only
  because the guard fails.
- Confirm no other guard/check blocks the reentrant path (e.g., CEI still holds even if
  the lock fails).
- Compute the drain and include any flash loan or setup cost; ensure repayment atomicity.
- If a known compiler bug is suspected, match the exact compiler version, optimizer/IR
  settings, and affected language construct; don't cite a bug that does not apply.

## Vulnerable vs safe

```solidity
// VULNERABLE — per-function key: reentering a different function with another key is allowed
modifier nonReentrantKey(bytes32 key) {
    require(!locked[key], "reentrant");
    locked[key] = true;
    _;
    locked[key] = false;
}
function withdraw() external nonReentrantKey("withdraw") {
    token.transfer(msg.sender, balances[msg.sender]); // hook reenters claim() with key "claim"
    balances[msg.sender] = 0;
}
function claim() external nonReentrantKey("claim") {
    uint256 r = reward[msg.sender];
    reward[msg.sender] = 0;
    token.transfer(msg.sender, r); // reads stale state / interacts with withdraw
}

// SAFE — one global lock shared by every entrypoint that touches the same state
modifier nonReentrant() {
    require(!_entered, "reentrant");
    _entered = true;
    _;
    _entered = false;
}
```

In upgradeable systems, use a storage layout verified by the toolchain (e.g., reserved
gaps or namespaced storage) so the reentrancy guard cannot collide with proxy admin/
implementation slots; test on the actual deployed proxy.

## Fix patterns

- Use a single proven reentrancy guard (OpenZeppelin `ReentrancyGuard`) shared by all
  state-sharing entrypoints; do not create per-function keys unless the state is truly
  disjoint.
- Verify all overloads, overrides, and inherited functions retain the guard; avoid
  overriding guarded virtual functions without re-applying the modifier.
- Use storage-layout validation (OpenZeppelin Upgrades plugins, storage gaps, namespaced
  storage) so guard variables cannot collide with proxy/admin/business slots; test on a
  fork of the live proxy.
- Pin and verify compiler versions/settings; avoid known-buggy releases and compare
  deployed bytecode with source-built bytecode; use via-IR only after testing guard logic.
- Avoid hand-written assembly locks unless audited and tested; ensure locks set before
  body and reset after, and that early returns/reverts cannot leave stale state.
- Add tests that compile against the exact deployed bytecode/settings and attempt
  reentry from hooks/callbacks into every guarded and unguarded function; assert all
  value-extracting reentries revert.

## Common false positives

- The compiler version/settings are not affected by a relevant bug; the deployed
  bytecode matches the source and the guard works on a fork test.
- The guard is global and covers all functions sharing state; apparent different keys
  protect disjoint state that cannot interact.
- A proxy guard slot does not collide with admin/implementation/business storage, and
  the lock initializes/resets correctly in proxy context.
- The code is guarded by CEI independently of the lock; even if the lock fails, no stale
  state is observable or no callback is reachable.
- A suspected compiler bug applies only to constructs not present in the compiled code
  path or was fixed in the actual deployed version/settings.
