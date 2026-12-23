# AC02 — Initialization / Reinitialization

**Core invariant:** A proxy, implementation, clone, market, vault, or upgradeable
component must be initialized exactly once by the legitimate deployer, with ownership
and critical parameters set before any attacker can call the initializer; the
implementation must also be initialized/locked so it cannot be taken over.

**One-line test:** Can an unprivileged caller call `initialize` / `init` / `setup` /
`__init` on a live proxy, implementation, clone, or child component and set the owner,
admin, implementation, oracle, fee recipient, or other critical state?

**Priority:** High. Initialization bugs often give immediate ownership or upgrade
control and require no capital.

**Flash-loan lens:** Usually **not needed**. The attack is a front-run or direct call to
an uninitialized contract. A loan only matters if the initializer checks a token balance
or amount threshold; in that case verify it can be flash-funded and repaid in the same
transaction. Otherwise report it as a direct takeover.

---

## Mechanism

1. A contract inherits an upgradeable base or uses a proxy/clone pattern.
2. Its `constructor` sets state only in the implementation's own storage, or is skipped
   for proxies/clones. Initialization is meant to be done by a separate `initialize()`
   call.
3. The initializer either lacks an `initialized` flag / `initializer` modifier, can be
   called again after an upgrade/reinitializer mismatch, or is never called on the
   proxy/implementation/clone.
4. Attacker calls the initializer, becomes owner/admin, and drains funds, upgrades the
   proxy, sets a malicious implementation/oracle, or mints tokens. On an implementation
   contract, the attacker may initialize it and self-destruct or delegatecall through it
   to alter proxy behavior.

## Variants

| Variant | What to look for |
|---|---|
| Uninitialized proxy | Proxy deployed without a follow-up `initialize` transaction; attacker front-runs |
| Uninitialized implementation | Implementation contract itself has an unprotected `initialize` and is not disabled; attacker initializes and destroys/upgrades it |
| Reinitialization | `initialize` callable again because the guard is missing, reset on upgrade, or wrong version/flag |
| Initializer front-run | Deploy script deploys then initializes in a separate transaction; attacker sees deployment and initializes first |
| Clone initialization | Minimal-proxy clone's initializer can be called on the clone or implementation multiple times, or `init` has no caller binding |
| Child/pool/market init | Factory creates markets/vaults; anyone can initialize a market with attacker-controlled token/oracle/params |
| Unset ownership | `owner` defaults to zero or to `msg.sender` in a factory context; public `initialize` assigns it to attacker |
| Reinitializer version bug | `reinitializer(n)` called with attacker-controlled/incorrect version, or version checked after state writes |
| Upgrade reset | Upgrade introduces a new initializer without protecting already-initialized state |

## Where to look

```
rg -n "initialize|initializer|reinitializer|__init|setup\\(|init\\(|initialized" src
rg -n "constructor\\(|owner\\s*=|_owner|admin|pendingOwner|_disableInitializers|_authorizeUpgrade" src
rg -n "clone|Clones|createProxy|ERC1967|UUPS|TransparentUpgradeable|Beacon" src
```

Also inspect deployment scripts, factories, and proxy admin contracts to see whether
initialization happens atomically in the same transaction as deployment.

## Audit questions

1. **Is the live instance initialized?** Check the proxy/clone storage, owner/admin
   slots, implementation version, and whether the initializer can still be called.
2. **Is the initializer protected?** Does it have an `initializer` modifier / boolean /
   version check, and does it set that flag before any external call or state mutation?
   Can it be called on the implementation too?
3. **Who is the intended initializer?** Should it be deployer-only, factory-only, or
   restricted to the deploy transaction? Is there a race between deploy and init?
4. **What can the initializer set?** Ownership, admin roles, implementation address,
   oracle/price feed, fee recipient, token addresses, caps, whitelist, pause state.
5. **Can a child component be initialized separately?** Markets/vaults/tokens created
   by a factory may be initialized by whoever calls first; check caller binding.
6. **What happens on upgrade?** Are new initializers versioned and only callable once?
   Could an attacker reinitialize a newly upgraded implementation?
7. **What is the blast radius?** Upgrade control, arbitrary calls via implementation,
   fund sweep, minting, or parameter change to a malicious target.

## Feasibility checklist

```
gain = contract_balance + value_unlocked_by_owner/upgrade + mintable_value
cost = gas (+ deployment/front-run cost; no flash loan usually)
net  = gain - cost
```

- Verify the target proxy/implementation is deployed and uninitialized at the fork
  block; check initialization state on-chain.
- Check whether the attacker can front-run deployment in a realistic mempool setting,
  or whether a deployment script initializes atomically (then it is not exploitable).
- If the initializer requires a balance/amount, determine whether a flash loan can
  satisfy it and still complete initialization atomically.
- Confirm ownership/upgrade authority actually controls funds or implementation.

## Vulnerable vs safe

```solidity
// VULNERABLE — no guard; attacker calls initialize on proxy/implementation
contract Vault is Initializable {
    address public owner;
    function initialize(address _owner) external {
        owner = _owner;
    }
}

// SAFE — one-time initializer disabled on implementation; versioned reinit
contract Vault is Initializable, UUPSUpgradeable {
    address public owner;
    /// @custom:oz-upgrades-unsafe-allow constructor
    constructor() { _disableInitializers(); }

    function initialize(address _owner) external initializer {
        require(_owner != address(0), "owner");
        __UUPSUpgradeable_init();
        owner = _owner;
    }

    function _authorizeUpgrade(address) internal override onlyOwner {}
}
```

Deployment scripts should call `initialize` in the same transaction as proxy creation
(or use a factory that does both atomically).

## Fix patterns

- Use OpenZeppelin-style `initializer` / `reinitializer` guards and set the version
  before any external call or reentrant path.
- Call `_disableInitializers()` in the implementation constructor to lock the
  implementation contract.
- Initialize in the same transaction as deployment (factory or multicall); if a
  two-step deploy is unavoidable, initialize with a one-time deployer-only authorization
  or precomputed admin so front-running fails.
- Bind child-component initializers to the factory (`msg.sender == factory`) or pass
  initialization data during creation.
- Restrict `_authorizeUpgrade` to a multisig/timelock; protect new initializers across
  upgrades with versioned `reinitializer` calls.
- Add tests: call `initialize` twice from different accounts, initialize the
  implementation, initialize a clone from a non-factory account, and assert revert.

## Common false positives

- Proxy initialized atomically at creation (constructor or factory call in same tx) with
  a state check proving it cannot be called again.
- Implementation has `_disableInitializers()` or an initialized state on-chain.
- The initializer is intentionally permissionless but only sets non-critical defaults
  that cannot move value or grant authority (verify every field and downstream effect).
- A reinitializer is version-gated and the version has already been consumed on-chain.
- Clone factory initializes the clone in the same transaction as `create`/`clone`.
