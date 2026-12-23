# IV05 — Hash / Merkle / Proof Coverage

**Core invariant:** A verified hash, Merkle proof, inclusion proof, or commitment must
cryptographically bind **every field and context** the downstream action relies on
(recipient, asset, amount, chain id, contract, action type, nonce/epoch, pool/market) with
a collision-resistant encoding and domain separation, and must not be reusable (nullifier/
claimed flag) or forgeable via leaf/node confusion. A proof that verifies a leaf must not
let an attacker change any unbound field to extract value.

**One-line test:** Does the contract verify a hash/Merkle/storage proof whose leaf omits or
weakly-binds a field used for payout (recipient, amount, token, chain, action, epoch), or
can the attacker replay/forge/duplicate a proof, abuse leaf/internal-node confusion, or
exploit `abi.encodePacked` collisions to claim value they should not?

**Priority:** Medium-High in frequency, Critical in impact. Proof bugs can authorize
unbacked mints/withdrawals/claims directly; if claimable instantly, no flash loan is
needed.

**Flash-loan lens:** **Conditional.** If the claim/mint/withdraw is instant and the
protocol has liquid funds, no loan is needed; a proof forgery or replay can be executed
directly or looped. A flash loan may only matter if the claim requires a temporary deposit/
collateral/balance threshold or if the extracted units must be swapped to repay; check
caps, nullifiers, and available liquidity. Do not force a loan onto a direct proof bug.

---

## Mechanism

1. A contract verifies a Merkle proof, commitment hash, or storage/cross-chain proof:
   ```
   require(MerkleProof.verify(proof, root, leaf), "proof");
   // then pays/credits based on fields...
   ```
2. The leaf hashing or commitment construction is incomplete/weak:
   - **Unbound field:** leaf = `keccak256(abi.encodePacked(account, amount))` but payout uses
     a different `recipient`, `token`, `chainId`, or `rewardId` that is not in the leaf —
     attacker reuses a valid proof with a substituted field (e.g., changes recipient to
     themselves or claims a larger amount/token).
   - **Leaf/node confusion:** a 64-byte internal node can be passed as a leaf, or the
     verifier doesn't length/prefix-hash leaves vs nodes, allowing proof forgery or
     second-preimage-style attacks.
   - **Packed collision:** `abi.encodePacked` with adjacent variable-length fields (e.g.,
     `string`/`bytes`) or ambiguous concatenation permits two different field tuples with
     the same hash.
   - **Missing domain/context:** leaf lacks `address(this)`, chain id, action type, or
     epoch, so a proof from another contract/chain/epoch/pool is accepted (cross-tag
     IV04). Root collision across contexts.
   - **Replay/duplicate leaf:** no `claimed[leaf]`/nullifier marking (or marked after
     transfer), duplicate proofs in a batch/loop, or same proof reused across calls.
   - **Root/update trust:** root can be set by attacker/uninitialized owner, updated
     without validation, or old roots remain valid after revocation; storage-proof slot/
     value not bound to the target contract/chain.
   - **Inclusion/exclusion or index errors:** proof verifies membership of a different
     leaf/position than used, or sorted-pair logic accepts invalid ordering/duplicates.
3. Attacker constructs/alters a proof or reuses a valid leaf with modified unbound fields
   to claim/mint/withdraw repeatedly or to an attacker-chosen recipient.

## Variants

| Variant | What to look for |
|---|---|
| Leaf omits used field | Proof covers e.g. `(index, amount)` but payout uses `msg.sender`/`to`/`token`/`epoch` not in leaf |
| Leaf/node confusion | No `leafPrefix`/`nodePrefix`; internal node can be treated as leaf; depth/length checks missing |
| `abi.encodePacked` collision | Dynamic types (`string`/`bytes`) packed together; ambiguous concatenation; same hash for two tuples |
| Missing domain context | Leaf lacks chain id/contract/action/pool id; proof accepted on another chain/contract/pool |
| Replay / duplicate | No nullifier/claimed flag or set after transfer/callback; duplicate leaves in batch processed twice; proof reusable across calls |
| Root/admin trust | Root settable by unprivileged/uninitialized owner; stale/revoked root still accepted; update race |
| Storage/cross-chain proof | Slot/value/target contract/chain not bound; validator-set proof missing or weak; message proof replayable |
| Inclusion/exclusion error | Sparse Merkle proof handles zero/empty leaf incorrectly; non-membership proof accepted as membership |
| Value/amount bound outside leaf | Max claim/amount/recipient checked from calldata not leaf; merkle tree has multiple tiers with weak leaf encoding |
| Hash collision | Uses a short/unusual hash, `keccak256` with length-extension assumptions, or equality of `bytes32` from untrusted input |

## Where to look

```
rg -n "Merkle|merkle|verify\\(|leaf|root|proof|keccak256|sha256|abi\\.encodePacked|abi\\.encode\\(" src
rg -n "claim\\(|claimMany|batchClaim|airdrop|withdrawProof|isProven|verifyProof|storageProof" src
rg -n "claimed\\[|isClaimed|nullifier|processed|epoch|root\\b|setRoot|updateRoot" src
rg -n "chainid|block\\.chainid|address\\(this\\)|DOMAIN_SEPARATOR" src
```

For every proof check, write the leaf formula and compare it field-by-field with everything
the action uses. Test whether changing any unbound field still passes verification and
whether the same proof can be submitted twice or in a batch loop.

## Audit questions

1. **What is in the leaf/hash?** Write the exact encoding (types, ordering, prefixes,
   `abi.encode` vs `abi.encodePacked`). Does it include every field used downstream: user/
   recipient, asset/token, amount, chain id, contract, action/epoch/pool, nonce?
2. **Leaf vs node domain separation:** Does the verifier use a leaf prefix/different hash
   for internal nodes, or check lengths, so a 64-byte internal node cannot be passed as a
   leaf (and vice versa)?
3. **Packed collisions:** Are there adjacent variable-length types or ambiguous
   concatenations? Could two different tuples produce the same `abi.encodePacked` hash?
   Prefer `abi.encode` or hashed structs with type separators.
4. **Replay/nullifier:** Is there a `claimed[leaf]`/nullifier marked before any external
   call/transfer? Can the same proof be submitted in a loop or batch duplicates? Is the
   proof valid across calls/epochs/pools/contracts/chains?
5. **Root provenance:** Who can set/update/revoke the root? Is it initialized? Can an
   attacker set it via uninitialized ownership/public setter (cross-tag AC01/AC02/AC05)?
   Are old roots accepted after revocation?
6. **Storage/cross-chain proofs:** Does the proof bind the target contract address, chain
   id, storage slot, block/root, and value? Are validator signatures/thresholds verified?
7. **Downstream usage:** Does the payout happen to the proven recipient/amount/token, or
   does it read any of those from calldata/`msg.sender` instead of the proven leaf?
8. **Exploit value and liquidity:** What can a valid/changed proof claim? How much
   liquidity/cap is available? Is the claim repeatable?

## Feasibility checklist

```
gain = value_claimed_per_proof * valid_replays_or_forged_claims
cost = gas + proof/leaf construction (+ flash_fee only if a deposit/balance threshold)
net  = gain - cost
```

- Build the real leaf/proof (using the published tree or a mock root for a test) and show
  the altered/unbound field or duplicate submission passes verification on a fork.
- For leaf/node confusion or packed collision, construct the concrete colliding/second-
  preimage input (or internal-node-as-leaf proof) and show it verifies.
- For replay, submit the same proof twice (and in a batch with duplicate entries) and
  observe double payout; check whether the claimed flag is set before the transfer.
- Confirm the payout sink has liquid assets/caps; quantify maximum extractable.
- If cross-chain/storage, verify the target contract/chain/slot binding gap and whether
  another deployment/root accepts the proof.
- Check access/root setup on-chain; if root is attacker-settable via uninitialized proxy,
  combine with AC02/AC05 and show the full chain.

## Vulnerable vs safe

```solidity
// VULNERABLE — leaf omits recipient/token; proof can claim to any address with same amount
function claim(uint256 index, uint256 amount, address to, bytes32[] calldata proof) external {
    bytes32 leaf = keccak256(abi.encodePacked(index, amount)); // recipient/token missing
    require(MerkleProof.verify(proof, root, leaf), "proof");
    token.transfer(to, amount); // attacker substitutes to/amount-type mismatch
}

// SAFE — leaf binds all fields + context; leaf/node separated; nullifier marked before transfer
bytes32 constant LEAF_TAG = keccak256("CLAIM_V1");
function claim(
    uint256 index, address recipient, address token, uint256 amount,
    bytes32[] calldata proof
) external nonReentrant {
    bytes32 leaf = keccak256(abi.encode(
        LEAF_TAG, block.chainid, address(this), index, recipient, token, amount
    ));
    require(!claimed[leaf], "claimed");
    require(MerkleProof.verify(proof, root, leaf), "proof");
    require(msg.sender == recipient, "recipient"); // or credit to proven recipient only
    claimed[leaf] = true;                          // consume before transfer
    IERC20(token).safeTransfer(recipient, amount);
}
```

For sorted-pair Merkle trees, use OpenZeppelin-style `keccak256(abi.encodePacked(leaf))`
for leaves and a distinct node hash, validate proof length, and bind a domain/typehash to
the tree. For cross-chain/storage proofs, verify the full commitment (chain id, contract,
root/validator set, slot/value) and prevent replay with unique message ids/nullifiers.

## Fix patterns

- Put every used field and context into the leaf/commitment using `abi.encode` with a
  unique type/domain tag (chain id, verifying contract, action, epoch/pool, recipient,
  token, amount, nonce); never use ambiguous `abi.encodePacked` for adjacent dynamic types.
- Separate leaf and internal-node hashing (prefix/type tag), verify proof length and
  bounds, and use a well-tested Merkle library; reject malformed/duplicate paths.
- Mark claimed/nullifier **before** any external call/transfer; prevent duplicate batch
  entries; bind the payout to the proven recipient/token/amount, not calldata.
- Restrict root updates to authorized governance/timelock, initialize root/owner
  atomically, revoke old roots after updates, and prevent uninitialized/public setters
  (cross-tag AC01/AC02/AC05).
- For storage/cross-chain proofs, bind target contract/chain/slot/value and verify
  validator signatures/thresholds with domain separation and replay protection.
- Add tests: alter every leaf field (recipient, amount, token, chain/contract/epoch),
  duplicate proof in a batch, replay after claim, leaf/node substitution, packed
  collision, root update/revocation, uninitialized root setter.

## Common false positives

- The leaf commits to all fields and context (including recipient, asset, amount, chain,
  contract, action/epoch), separate leaf/node prefixes are used, and the nullifier/claimed
  flag is set before external effects; duplicate/replay reverts.
- The proof only authorizes the caller's own claim to the proven recipient, and no third-
  party/protocol value can be redirected by changing calldata fields.
- Root provenance is securely controlled/initialized, old roots are revoked, and proof
  verification binds the target chain/contract/slot.
- Replay is bounded by a claimed flag/cap and the payout has no liquid value or is
  non-transferable, or the second claim reverts; verify actual state order on-chain.
- A packed encoding looks risky but all fields are fixed-size and domain-separated with
  a type tag, so no collision/replay vector exists; test with concrete altered inputs.
