# IV04 — Signature Replay

**Core invariant:** A valid signature may authorize exactly one action, for one chain,
one verifying contract, one action type/parameters set, and one nonce/order id. The nonce,
order id, or nullifier must be consumed atomically before any external effect so the same
signature cannot be submitted again — in the same function, another function, another
contract, or another chain/fork.

**One-line test:** Can a valid signature be used more than once (or on another chain/
contract/function) because the nonce is missing, not incremented, incremented after the
external call, omitted from the digest, not bound to chain/contract, or because order
fulfillment/partial fills do not mark the order/nonce consumed?

**Priority:** High. Replay lets an attacker repeat a legitimate authorized action — drain
approvals/balances, claim/mint repeatedly, or replay a signature across forks/chains.

**Flash-loan lens:** **Conditional / strong.** If a signature can be replayed repeatedly,
the attacker may loop it in one transaction to drain balances/allowances up to caps; a
flash loan may supply an initial deposit/balance or amplify a per-call amount if the
signature is not bound to a unique nonce. Replay typically needs no loan. Check whether
the replay is atomic/loopable, per-tx caps, balance/allowance limits, and whether a loan
premium can be repaid from the repeated extraction.

---

## Mechanism

1. A contract accepts a signature authorizing an action (transfer, permit, withdraw,
   mint, order fill, meta-transaction, cross-chain message) and verifies it, but the
   digest omits or does not bind one of:
   - a per-user/signer **nonce** or order id that is marked used; or
   - **chain id** / verifying contract / fork context (cross-chain or cross-fork replay);
   - action type or function selector (cross-function replay with the same digest);
   - full parameters (amount, token, recipient) — attacker replays with different params
     (see IV03 field-binding).
2. Even if a nonce exists, the contract may:
   - increment/consume the nonce **after** an external call (reentrancy replays the same
     signature before it is marked used);
   - store `used[nonce] = true` after the action, allowing a callback to re-submit;
   - not mark partial fills / order ids as consumed, allowing multiple partial fills
     exceeding the signed total;
   - reset/allow nonce reuse on owner change, upgrade, or per-contract domain confusion;
   - verify the signature but forget to check/bind `msg.sender`/signer nonce state at all.
3. Attacker submits the signature once (legitimately or from a victim's tx) and then:
   - resubmits it in the same transaction via a callback/loop;
   - resubmits it in a later transaction (same chain);
   - submits it on another contract/chain/fork with the same signer/domain (e.g., after
     a chain split or deployment of an identical contract);
   - uses the same signature in a different function that shares the digest/verifier.
4. Each submission moves value/authorizes the action again until balances/allowances/caps
   are exhausted.

## Variants

| Variant | What to look for |
|---|---|
| Missing nonce | Signature digest omits nonce and contract never tracks used signatures |
| Nonce not marked / marked late | Nonce checked but not incremented/flagged, or flagged after transfer/external call, allowing reentrancy replay |
| Cross-chain/fork replay | No chain id in domain separator; same contract address/signature on fork or another chain |
| Cross-contract replay | Same domain separator/verifier used by multiple contracts or the implementation vs proxy; signature accepted by another contract |
| Cross-function replay | Same digest accepted by multiple functions/actions with different semantics or selectors |
| Partial-fill overfill | Order signature allows multiple fills but filled amount not tracked; total filled exceeds signed amount |
| Meta-tx replay | Relayer can resubmit signed meta-transaction because nonce not consumed or only checked against current nonce without incrementing |
| Permit nonce reuse | `permit` does not increment/use nonce, or nonce reset/overflow, allowing repeated approvals |
| Epoch/phase reset | Nonce/signature valid across epochs/phases or after admin reset; old signatures replay |
| Replay via reentrancy | Callback reenters function before used flag/nonce update |

## Where to look

```
rg -n "nonce|nonces\\[|used\\[|executed\\[|processed\\[|filled|orderId|orderHash|salt|epoch" src
rg -n "permit\\(|executeMeta|metaTx|relay|withSig|validSignature|invalidate|DOMAIN_SEPARATOR|chainid" src
rg -n "used = true|nonce\\+\\+|nonce \\+=|filled \\+=" src
```

Trace the order of operations for every signature-authorized action: when is the signature
verified, when is the nonce/order marked used, and when do external transfers/calls happen?
Check domain separator construction for chain id and verifying contract (proxy vs
implementation).

## Audit questions

1. **Is there a nonce/order id in the digest?** Is it unique per signer/action and
   tracked on-chain? Is it consumed before external calls/transfers?
2. **What prevents same-tx replay?** If the action makes a callback/transfer, can the
   callback or a loop submit the same signature again before the nonce/used flag is set?
   Mark used before effects or use a reentrancy guard.
3. **Chain/contract binding:** Does the EIP-712 domain include `block.chainid` and
   `address(this)` (or the proxy)? Is the domain separator computed dynamically across
   upgrades/forks? Could the signature be replayed on another deployment with same
   signer/domain?
4. **Cross-function binding:** Does the digest include an action type/function selector
   or per-action typehash so a signature for one action cannot authorize another?
5. **Partial fills:** Is `filled[orderHash]` incremented and checked against the signed
   total before every fill? Can concurrent/reentrant fills overfill? Is the order marked
   cancelled/expired?
6. **Permit/approval:** For `permit`, is `nonces[owner]` incremented before use, and does
   the EIP-2612 domain bind chain id/verifying token? Can a permit be replayed after
   nonce reset/upgrade?
7. **Meta-transactions:** Is the nonce checked against the signer's current nonce,
   incremented atomically before executing the call, and bound to target/value/calldata/
   gas/deadline?
8. **What is the total extractable value?** Victim approvals/balances, token supply,
   claimable rewards, or protocol funds; caps/per-tx limits/allowance reduce the replay
   impact.

## Feasibility checklist

```
gain_per_replay = value_moved_per_successful_submission
total_gain      = gain_per_replay * successful_replays (bounded by balance/allowance/cap)
cost            = gas * replays + flash_fee (if required) + setup
net             = total_gain - cost
```

- Construct a valid signature (test key or fixture matching the fork signer) and submit it
  twice through the real entrypoint on a fork; observe whether the second call succeeds
  and moves value again.
- For same-tx reentrancy replay, demonstrate the callback reentering before the nonce/
  used flag is set and note the state order.
- For cross-chain/contract replay, show the domain separator lacks chain id/contract or
  another deployment accepts the same signature; verify a fork or second contract exists
  with the same verifier/signer.
- For partial fills, show cumulative filled > signed total across multiple fills/
  callbacks; verify order book/balance allows the overfill.
- For a flash-funded scenario, verify the repeated extraction repays any loan within the
  transaction; often no loan is needed.

## Vulnerable vs safe

```solidity
// VULNERABLE — nonce checked but consumed after external call; reentrancy/loop replays
function executeWithSig(address to, uint256 amount, uint256 nonce, bytes calldata sig) external {
    require(nonce == nonces[msg.sender], "nonce");
    bytes32 h = keccak256(abi.encodePacked(to, amount, nonce, address(this)));
    require(ECDSA.recover(h, sig) == msg.sender, "sig");
    token.transfer(to, amount);       // reenter / resubmit before nonce update
    nonces[msg.sender] = nonce + 1;
}

// SAFE — EIP-712 domain, nonce consumed before effects, reentrancy guard
function executeWithSig(
    address to, uint256 amount, uint256 deadline, uint256 nonce, bytes calldata sig
) external nonReentrant {
    require(block.timestamp <= deadline, "expired");
    require(nonce == nonces[msg.sender], "nonce");
    bytes32 digest = _hashTypedDataV4(keccak256(abi.encode(
        EXECUTE_TYPEHASH, to, amount, deadline, nonce
    )));
    require(ECDSA.recover(digest, sig) == msg.sender, "sig");
    nonces[msg.sender] = nonce + 1;   // consume before external effect
    token.safeTransfer(to, amount);
}
```

Use OpenZeppelin `EIP712`, `ECDSA`, `Nonces`; consume nonce/order/used flag before any
external call or transfer; include action typehash, chain id, verifying contract, and
deadline in the digest.

## Fix patterns

- Include a per-signer monotonic nonce and action typehash in the EIP-712/EIP-2612 digest;
  include chain id and verifying contract in the domain separator (compute dynamically for
  forks/upgrades; verify proxy address).
- Consume/increment nonce or mark order/used id **before** any external call, transfer, or
  reentrant path; use a shared reentrancy guard on the whole flow.
- For orders/partial fills, track cumulative filled amount per order hash and enforce
  `filled + newFill <= signedTotal`; mark cancelled/expired; prevent concurrent overfill.
- Include every semantic parameter and action selector/typehash in the digest so a
  signature cannot be replayed across functions or with altered parameters (cross-tag
  IV03).
- Reject expired deadlines; prevent nonce reset/reuse on owner change/upgrade; ensure old
  signatures cannot replay after upgrade.
- Add tests: submit same signature twice sequentially, reentrantly via callback, cross-
  function, cross-contract/deployment, after fork/chain change, and partial fills
  summing beyond the signed amount.

## Common false positives

- The digest includes nonce, action type, chain id, verifying contract, deadline, and all
  parameters; the nonce/used flag is consumed before effects; second submission reverts.
- Replay is only possible by the signer themselves (e.g., self-authorized signature where
  the signer is also the sole victim) and no third-party/protocol value is at risk.
- Signature reuse is explicitly intended for a bounded action (e.g., a one-time permit
  that expires/consumed atomically and cannot move more value); verify actual caps and
  consumption on-chain.
- The same signature hash is accepted only once because `used[hash]` is set before
  external calls and the action reverts on duplicate; cross-contract/chain replay is
  blocked by domain separator/address binding.
- Partial-fill overfill is checked against filled amount and a cap that cannot be
  exceeded even across callbacks; verify with concurrent/reentrant tests.
