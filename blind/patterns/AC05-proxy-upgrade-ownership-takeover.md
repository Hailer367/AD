# AC05 — Proxy Upgrade / Ownership Takeover

**Core invariant:** Only the legitimate governance/admin authority can change the
implementation, proxy admin, beacon, ownership, or critical ownership-controlled state
of a live contract. The implementation cannot be initialized/upgraded by an attacker,
and ownership transfer cannot be captured or silently redirected.

**One-line test:** Can an unprivileged attacker call `upgradeTo` / `upgradeToAndCall`,
become the proxy admin/owner, take over the implementation/beacon, or trigger a
destructive self-destruct/delegatecall that changes the code executed by the proxy?

**Priority:** Highest. Code takeover typically gives complete control of all funds and
can be executed in one transaction.

**Flash-loan lens:** Usually **not needed** for uninitialized proxies, missing
`_authorizeUpgrade`, or ownership takeover. A loan is relevant only when upgrade
authority is token-voting based and the vote/snapshot can be acquired and executed in
the same transaction; check snapshots, voting delay, quorum, and timelock — most
governance systems block atomic flash governance.

---

## Mechanism

1. A proxy/upgradeable contract (transparent, UUPS, beacon, minimal proxy, diamond, or
   custom) exposes an upgrade or ownership function.
2. The guard is missing, applied to the wrong actor, or bypassable: UUPS
   `_authorizeUpgrade` has no check; proxy admin is an uninitialized or attacker-settable
   address; the implementation's initializer can be called and self-destructed; the
   beacon owner is unset; ownership transfer lacks acceptance or can be front-run.
3. Attacker takes ownership/admin or upgrades the implementation to a contract they
   control, then calls a drain function (or uses delegatecall to write arbitrary storage,
   including balances/allowances/implementation).
4. The proxy now executes attacker code or the attacker is the owner with sweep/mint
   powers; protocol funds and user approvals are compromised.

## Variants

| Variant | What to look for |
|---|---|
| Unprotected UUPS upgrade | `_authorizeUpgrade` missing check or only checks `msg.sender != address(0)`; `upgradeTo` public |
| Transparent proxy admin takeover | Admin slot unset or settable via uninitialized proxy; admin is a public contract/attacker-controlled |
| Implementation initialize + selfdestruct | Implementation contract can be initialized and `selfdestruct`/`delegatecall` abused; proxies pointing to destroyed implementation |
| Unprotected beacon | Beacon `upgradeTo`/ownership public; all proxies using beacon become attacker code |
| Ownership transfer front-run | `transferOwnership` without acceptance/timelock; owner set to a deployer EOA that can be replaced or is uninitialized |
| Storage collision | Upgradeable contract inserts variables/reorders inheritance causing implementation/admin slots to overlap with business storage |
| Setter of implementation | A public `setImplementation`/`setLogic`/`setModule` without auth or with weak auth |
| Diamond/facet cut | `diamondCut` lacks owner check or selector ownership validation; attacker adds/replaces facet |
| Uninitialized proxy owner | Inherited Ownable constructor sets owner only in implementation storage; proxy owner is zero/attacker |

## Where to look

```
rg -n "upgradeTo|upgradeToAndCall|_authorizeUpgrade|setImplementation|setLogic|setBeacon|upgradeBeacon|diamondCut" src
rg -n "proxy|Proxy|ERC1967|UUPS|Beacon|Ownable|owner|admin|pendingOwner|transferOwnership|acceptOwnership" src
rg -n "delegatecall|selfdestruct|assembly" src
```

Inspect deployed proxy admin/owner/implementation slots at the fork block. Check whether
the implementation is initialized and whether the proxy has any uninitialized state.

## Audit questions

1. **Who can upgrade?** Trace the modifier/check on every upgrade path (`_authorizeUpgrade`,
   proxy admin, beacon owner, diamond owner). Is the authorized address a live
   multisig/timelock or an EOA/uninitialized/attacker-reachable contract?
2. **Is the implementation protected?** Can the implementation contract be initialized?
   Does its initialization grant upgrade/owner powers on itself; could it self-destruct
   or delegatecall in a way that affects proxies?
3. **Is the proxy initialized?** Are owner/admin slots set? Is there an initialization
   race (cross-tag AC02)?
4. **Storage layout:** Does the proxy's declared layout match the implementation and
   inherited contracts? Are there storage gaps where a new variable could collide with
   admin/implementation slots?
5. **Upgrade callbacks:** Can `upgradeToAndCall` invoke an attacker-controlled
   initializer or callback? Is the call atomic and guarded?
6. **Ownership transfer:** Is it two-step (`transferOwnership` + `acceptOwnership`)?
   Can an attacker become `pendingOwner` or call `acceptOwnership` after a zero/attacker
   transfer?
7. **Blast radius:** All protocol balances, user approvals, mint authority, oracle
   configuration, pause, and arbitrary delegatecalls through the proxy.

## Feasibility checklist

```
gain = all_proxy_balances + user_approvals + mintable_value + config_unlocked
cost = gas (+ governance acquisition/flash-loan fee if voting-based; usually none)
net  = gain - cost
```

- Confirm the attacker can actually invoke the upgrade/ownership function on the live
  proxy/beacon/implementation at the fork block.
- Check for `onlyOwner`/role checks on the *proxy* (not only the implementation), and
  verify who currently holds the role on-chain.
- For governance-based takeover, verify snapshot timing, voting power source, quorum,
  delay, and execution path; if it requires multi-block voting, label it multi-block.
- For implementation takeover, verify the proxy still points at that implementation and
  that no `_disableInitializers()` or initialized state blocks the path.

## Vulnerable vs safe

```solidity
// VULNERABLE — anyone can upgrade the UUPS implementation
function _authorizeUpgrade(address newImpl) internal override {}

// SAFE — explicit admin role + non-zero implementation + event
function _authorizeUpgrade(address newImpl) internal override onlyRole(UPGRADER_ROLE) {
    require(newImpl != address(0) && newImpl.code.length > 0, "impl");
    emit Upgraded(newImpl);
}
```

```solidity
// SAFE ownership handover — two-step with acceptance
function transferOwnership(address newOwner) external onlyOwner {
    require(newOwner != address(0), "owner");
    pendingOwner = newOwner;
}
function acceptOwnership() external {
    require(msg.sender == pendingOwner, "not pending");
    owner = pendingOwner;
    pendingOwner = address(0);
}
```

Use OpenZeppelin Transparent/UUPS/Beacon patterns with a multisig/timelock as admin;
initialize proxies atomically and lock implementations; avoid `selfdestruct` in
upgradeable logic.

## Fix patterns

- Protect all upgrade/admin functions with an explicit role held by a multisig/timelock;
  never leave `_authorizeUpgrade` empty.
- Initialize proxies in the deployment transaction; call `_disableInitializers()` in the
  implementation constructor; verify admin/owner slots after deployment.
- Use two-step ownership transfers; emit and monitor ownership/upgrade events.
- Keep storage layout append-only and reserve gaps; run storage-layout diff checks before
  upgrades; test upgrades on a fork from the current live implementation.
- Avoid `selfdestruct` and arbitrary `delegatecall` in upgradeable implementation code;
  if a diamond/facet pattern is used, validate owner and selector replacement carefully.
- Add tests: call upgrade from an unprivileged account, initialize the implementation,
  attempt `acceptOwnership` without being pending owner, verify beacon/diamond access.

## Common false positives

- The upgrade function is guarded by a multisig/timelock with a real delay and cannot be
  reached by an unprivileged account.
- Implementation is initialized/locked, and the proxy has no attacker-callable
  initialize/upgrade path.
- The owner EOA is known and secure and ownership transfer is two-step; no takeover
  vector exists in the code.
- Admin slot matches the documented proxy admin and no public setter exists.
- An apparent unprotected `setImplementation` is only callable by the proxy itself or a
  non-upgradeable peripheral with no value/control.
