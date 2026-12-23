# IV03 — Signature Verification Flaw

**Core invariant:** A signature must be verified with a trusted signer and a digest that
cryptographically binds every field and context of the authorized action (action type,
asset, amount, recipient, nonce, deadline, chain id, verifying contract, order/message
parameters), rejecting invalid/zero signers and malleable/ambiguous signatures. A forged or
altered signature must never authorize value movement.

**One-line test:** Can an attacker forge, alter, or bypass a signature check — through
`ecrecover` returning zero, missing signer comparison, a digest that omits/weakly-binds a
field (recipient, amount, token, chain, nonce, deadline, spender), wrong domain/typehash,
malleability, ERC-1271 mishandling, or threshold/duplicate signer logic — to perform a
privileged action?

**Priority:** Highest. Signature bugs often give direct drains of approvals/balances or
unbacked mints with no capital.

**Flash-loan lens:** Usually **not needed** — a forged/altered signature authorizes the
action directly. A loan only matters if the signed action has a balance/amount threshold
or if the exploit repeats on capital supplied temporarily; the verification flaw is the
root cause. Do not force a loan narrative.

---

## Mechanism

1. A contract authorizes an action by recovering/verifying a signature over a digest:
   - `ecrecover(digest, v, r, s)` returns `address(0)` for invalid signatures, and the
     code accepts `address(0)` as an authorized signer (e.g., an uninitialized/allowlisted
     zero signer, or `signer == recovered` with unset signer);
   - the digest does not include an important field (e.g., omits `to`/recipient, `amount`,
     `token`, `spender`, `nonce`, `chainid`, `verifyingContract`, or `deadline`), so an
     attacker substitutes their own value while keeping a valid signature from a user/
     signer;
   - the digest is built with wrong ABI packing/typehash (e.g., `abi.encodePacked`
     collision, missing EIP-712 domain, wrong field order/types), allowing collisions or
     cross-context reuse;
   - `ecrecover` accepts malleable signatures (`s` upper range) or the contract doesn't
     canonicalize, allowing duplicate/replay;
   - signature validation accepts a signature with `v`/`r`/`s` not checked, or checks
     `signer != address(0)` but not the expected signer/role;
   - ERC-1271 `isValidSignature` reverts/unexpected return treated as valid, or returns
     the magic value from a contract the attacker controls without verifying the signer;
   - threshold/multisig validates duplicate signatures from the same signer, or fails to
     sort/require distinct signers, or threshold check uses wrong comparison;
   - `permit` validates the recovered address but not that it equals `owner`/binds
     spender/value/deadline/nonce, or uses `tx.origin` instead of signer.
2. Attacker constructs a signature (or reuses a victim's signature with altered fields)
   that passes verification and calls the action to move funds/mint/approve/config.

## Variants

| Variant | What to look for |
|---|---|
| `ecrecover` zero/identity | Recovered `address(0)` accepted as signer; signer config unset/zero; `require(signer == owner())` with owner zero |
| Field omitted from digest | Recipient, amount, token, spender, nonce, deadline, chainid, contract, order type, or pool not signed; attacker substitutes |
| Weak ABI encoding | `abi.encodePacked` of variable-length fields enables collisions; wrong typehash/field order vs EIP-712; unhashed arrays/structs |
| Missing domain separation | No `DOMAIN_SEPARATOR`, chainid, or verifying contract; signature valid across chains/forks/contracts |
| Malleability | No `s` range check / ECDSA library; high-s signature accepted, allows multiple encodings |
| ERC-1271 misuse | `isValidSignature` staticcall revert/unexpected return accepted; malicious contract signer accepted; magic value not checked |
| Threshold/multisig flaw | Duplicate signer entries counted twice; threshold=0 or `>=` vs `>` bug; signer set not checked for membership; owner/signer array attacker-influenced |
| Missing signer/role check | Signature verified against any signer instead of the required signer/role/action; recovered address not compared to expected |
| Expiry/deadline ignored | Valid signature accepted after deadline/expiry; deadline not signed or only checked in one path |
| `permit` binding error | `owner`/`spender`/`value`/`deadline`/`nonce` omitted or wrong; signature replayable (cross-tag IV04) |
| Signature reuse across functions | Same digest/signature accepted by multiple actions with different semantics |

## Where to look

```
rg -n "ecrecover|ECDSA|recover\\(|tryRecover|SignatureChecker|isValidSignature|ERC1271" src
rg -n "EIP712|DOMAIN_SEPARATOR|typehash|TYPEHASH|keccak256\\(abi\\.encode|abi\\.encodePacked|toEthSignedMessageHash" src
rg -n "permit\\(|nonce|deadline|signer|validator|threshold|multisig|signatures\\[" src
```

For each signature-authorized action, write down the exact digest construction and the
list of fields the action consumes. Diff the two lists. Check the signer configuration at
the fork block and whether any unset/zero/attacker-controlled signer can satisfy it.

## Audit questions

1. **What exact bytes are signed?** Reconstruct the digest (EIP-712 typehash/encoding or
   `toEthSignedMessageHash`); list every field. Does it include action type, asset, amount,
   recipient, spender, nonce, deadline, chain id, verifying contract, and all parameters
   the action uses?
2. **Who is the expected signer?** Is `ecrecover` compared against a stored signer/role/
   owner that is initialized and non-zero? Could an attacker become that signer/config?
3. **Can the attacker alter a field?** If any used field is omitted or weakly bound
   (e.g., packed collision, array not hashed per element), show an altered message with
   the same digest/signature.
4. **Zero/invalid signatures:** Does `ecrecover` returning `address(0)` pass? Does an
   invalid signature revert or return false, and does the caller check the boolean?
5. **Malleability:** Is `s` restricted to the lower half order and `v` valid? Does the code
   use a canonical ECDSA library?
6. **ERC-1271 / contract signers:** Does `isValidSignature` handle revert/false/empty
   return safely? Is the signer contract attacker-controlled? Is the returned magic value
   checked?
7. **Threshold/multisig:** Are duplicate signers rejected, distinct count correct, threshold
   > 0, and signer set membership verified? Can the signer list be changed by the
   attacker?
8. **Nonce/expiry:** Is a nonce consumed exactly once and included in the digest? Is
   `block.timestamp <= deadline` checked and the deadline signed? (cross-tag IV04)
9. **What can the action do?** Transfer tokens/approvals from a victim, withdraw, mint,
   change config/ownership, execute arbitrary order.

## Feasibility checklist

```
gain = value_authorized_by_forged_or_altered_signature (victim allowance/balance, mint, withdraw)
cost = gas (+ signature construction/setup; no flash loan usually)
net  = gain - cost
```

- Produce the concrete forged/altered signature and show the verification function
  accepts it on a fork (or with the exact contract code); demonstrate the resulting value
  movement.
- For omitted-field bugs, take a valid signature from a signer/victim (test fixture or
  on-chain signature) and alter the unsigned field to attacker's advantage; check the
  contract still accepts and acts on the altered field.
- For `address(0)`/unset signer, confirm the signer config is zero/attacker-set on-chain
  and that the action moves real funds.
- For threshold multisig, build the minimal signature array with duplicate/repeated
  signers and verify the threshold passes.
- Check any caps, paused state, or available funds; if a loan is needed for a threshold,
  show net profit and repayment.

## Vulnerable vs safe

```solidity
// VULNERABLE — digest omits recipient/amount; ecrecover zero accepted
function withdrawWithSig(address to, uint256 amount, bytes memory sig) external {
    bytes32 h = keccak256(abi.encodePacked("withdraw", msg.sender)); // omits to, amount, nonce, chain
    address signer = ECDSA.recover(h, sig);
    require(signer == owner || signer == address(0), "sig"); // zero accepted
    token.transfer(to, amount);
}

// SAFE — full EIP-712 struct binding all fields + nonce + deadline + verifying contract
bytes32 constant WITHDRAW_TYPEHASH = keccak256(
    "Withdraw(address owner,address to,uint256 amount,uint256 nonce,uint256 deadline)"
);
function withdrawWithSig(
    address to, uint256 amount, uint256 deadline, bytes calldata sig
) external {
    require(block.timestamp <= deadline, "expired");
    bytes32 digest = _hashTypedDataV4(keccak256(abi.encode(
        WITHDRAW_TYPEHASH, msg.sender, to, amount, nonces[msg.sender]++, deadline
    )));
    address signer = ECDSA.recover(digest, sig); // reverts on zero/malleable invalid sig
    require(signer == msg.sender, "sig");
    token.safeTransfer(to, amount);
}
```

Use OpenZeppelin `ECDSA`/`EIP712`/`SignatureChecker`; never accept `address(0)`; check
the recovered address equals the expected signer/role; bind every used field and consume
nonce before external calls.

## Fix patterns

- Use EIP-712 typed structured data with a unique typehash per action, including chain id
  and verifying contract; bind every parameter the action uses, plus nonce and deadline.
- Use an audited ECDSA library that rejects zero/invalid/malleable signatures; explicitly
  check recovered signer equals the expected non-zero signer/role.
- For ERC-1271, require the staticcall to succeed and return the exact magic value; verify
  the signer contract is trusted/expected, not attacker-supplied.
- For multisig/threshold, enforce distinct sorted signers, threshold > 0, signer membership,
  and bind the full action/params; consider replay protection (IV04).
- Consume nonces/order ids before external calls; include nonce and deadline in the digest;
  reject expired signatures; check `permit` binds owner/spender/value/deadline/nonce.
- Add tests: zero signer, altered unsigned field, wrong chainid/verifying contract, high-s
  signature, malformed `v`, ERC-1271 revert/true/malicious signer, duplicate signers,
  expired signature, replay cross-function.

## Common false positives

- The digest binds all used fields, chain id, verifying contract, nonce, and deadline;
  recovered signer is checked against a non-zero expected signer/role with a canonical
  ECDSA library.
- The signer/owner is properly initialized and not attacker-settable; an omitted field
  is not actually used by the action (e.g., metadata only).
- ERC-1271 validates a trusted/expected signer contract and checks the exact magic value
  and staticcall success; attacker cannot register a malicious signer.
- Multisig logic rejects duplicates, checks membership, and uses a correct threshold;
  verify with actual signature arrays rather than assuming.
- The signature only authorizes the signer's own funds/position, and the signer is the
  caller (`msg.sender`) whose approval is already bound; no third-party value at risk.
