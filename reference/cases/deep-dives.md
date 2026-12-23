# DeFi Audit — Worked Case Breakdowns

Twenty-two representative incidents, one for each pattern card. Each breakdown shows the
`source → manipulation → consumer → extraction` or `trust boundary → missing check →
value moved` chain and the question an auditor should have asked. Summaries are derived
from the DeFiLlama incident descriptions in `data/code_cases_tagged.json`; linked PoCs
are curated local copies from DeFiHackLabs under `benchmark/dfhl_pocs/`. Full
descriptions and counts for all 453 cases are in [`index.md`](index.md) and
[`pattern-case-evidence.md`](pattern-case-evidence.md).

> **Reference/evaluator only.** Do not copy this file, case IDs, protocol names, or loss
> figures into a blind audit workspace.

---

## 1. Poly Network — cross-chain authorization failure (C052, AC01)

**Date/chain:** 2021-08-10 · Ethereum, BSC, Polygon.

- **Trust boundary:** cross-chain bridge contracts accepted instructions/messages from a
  keeper/manager path and executed them against bridge custody on each chain.
- **Missing check:** the caller-to-target authorization binding failed, letting the
  attacker drive privileged cross-chain execution paths and release/mint bridged assets.
- **Consumer:** bridge custody contracts on Ethereum, BSC, and Polygon.
- **Why missed by a symbol scan:** the bridge had authorization code and access-control
  structure; the flaw was a mismatch between what the verification path authenticated and
  what the execution path actually trusted.
- **Questions:** Does each cross-chain message authenticate caller, target, function,
  chain, and payload together? Can an allowed bridge path call an arbitrary target or
  overlap with a privileged selector? Is the destination-chain proof bound to this
  deployment?
- **Fix:** bind chain ID, verifying contract, sender, target, selector, and nonce into
  the authenticated message; separate message-verification roles from execution targets;
  reject manager/self-calls outside an allowlist.

## 2. Parity Multisig — reinitialized wallet library (C002, AC02)

**Date/chain:** 2017-11-09 · Ethereum.

- **Trust boundary:** the shared multisig wallet library contract had an initialization
  function intended for proxy wallets.
- **Missing check:** `initWallet` remained callable on the library itself; the caller
  became its owner and then invoked `kill`, which destroyed the library and froze wallets
  depending on it.
- **Consumer:** every multisig proxy delegating to the shared library.
- **Why missed:** the initialization flow looks correct for a wallet proxy, but the
  implementation/library contract was never initialized or locked.
- **Questions:** Can `initialize` be called more than once? Is the implementation
  contract initialized in its own storage? Are clone/proxy variants initialized in their
  constructors? Does ownership transfer require a pending/accept two-step flow?
- **Reference PoC:** [`Parity_kill_exp.sol`](../benchmark/dfhl_pocs/2017-11/Parity_kill_exp.sol).
- **Fix:** initialize implementations in the constructor or disable initializers on the
  implementation, guard initializers with a versioned one-time flag, and remove
  self-destruct/ownership hazards from shared libraries.

## 3. Rari Capital — arbitrary call in ibETH integration (C035, AC03)

**Date/chain:** 2021-05-08 · Ethereum.

- **Source/trigger:** `ibETH.work` exposed an arbitrary external-call capability. Using a
  dYdX flash loan, the attacker invoked it to manipulate the integration's accounting.
- **Manipulation:** the call artificially inflated `ibETH.totalETH()`, making the
  integration's ETH-denominated asset value look much larger than deposits.
- **Consumer:** Rari's Ethereum pool priced ibETH collateral from that inflated
  `totalETH()` value.
- **Extraction:** the attacker borrowed/withdrew more ETH than deposited, draining funds.
- **Questions:** Does any strategy/integration let a user supply target and calldata? Can
  a user-triggered call change a value another contract treats as a price or balance? Is
  the upstream exchange rate read at execution time?
- **Reference PoC:** [`RariCapital_exp.sol`](../benchmark/dfhl_pocs/2021-05/RariCapital_exp.sol).
- **Fix:** whitelist call targets and selectors, disallow calls to the protocol's own
  accounting contracts, and do not price collateral from a value an unprivileged user can
  trigger in the same transaction.

## 4. LaunchZone — public `transferFrom` pulls LP funds (C148, AC04)

**Date/chain:** 2023-02-27 · BSC.

- **Trust boundary:** the Bscex SwapX contract exposed `transferFrom()`-style movement
  without an effective caller/ownership check.
- **Trigger:** the attacker manipulated LZ token pricing and invoked the unrestricted
  transfer path.
- **Consumer:** liquidity-pool token balances held by the contract.
- **Why missed:** allowance checks on tokens were present, but the contract itself
  allowed an arbitrary caller to choose the source and move approved funds.
- **Questions:** In every `transferFrom(from, ...)`, is `from` bound to `msg.sender` or
  an authorized role? Can public swap/reward/zap functions pull tokens from arbitrary
  holders who approved the contract? Are approvals scoped to the exact spender and amount?
- **Reference PoC:** [`LaunchZone_exp.sol`](../benchmark/dfhl_pocs/2023-02/LaunchZone_exp.sol).
- **Fix:** derive `from` from authenticated context, never accept arbitrary `from` from
  calldata without checking `msg.sender == from` or an operator role; use EIP-2612/permit
  with bound spender and amount and minimize approvals.

## 5. Furucombo — unauthenticated delegatecall target (C025, AC05)

**Date/chain:** 2021-02-27 · Ethereum.

- **Trust boundary:** the Furucombo proxy executed user-composed actions via
  `delegatecall` into registered handler contracts.
- **Missing check:** the handler/target was not authenticated, so the attacker deployed a
  contract impersonating an Aave V2 implementation and routed delegatecall into it.
- **Consumer:** users' token approvals to the Furucombo proxy.
- **Extraction:** the malicious implementation used the proxy's context to call
  `transferFrom` on ~22 users' pre-approved tokens.
- **Questions:** Does every `delegatecall` target come from an immutable/allowlisted
  registry? Can users register handlers or pass arbitrary addresses? Which approvals does
  the proxy hold, and can a malicious implementation spend them?
- **Fix:** hard allowlist delegatecall targets and selectors; upgrade proxy logic only
  through an authenticated timelocked admin; avoid holding unlimited user approvals.

## 6. Gym Network — spoofed caller creates unbacked deposits (C108, AC06)

**Date/chain:** 2022-06-08 · BSC.

- **Trust boundary:** `depositFromOtherContract()` was a privileged-looking bookkeeping
  entrypoint intended to be called by another protocol contract.
- **Missing check:** the function did not verify the caller was the trusted contract.
- **Manipulation:** the attacker called it directly, creating deposit records without
  actually transferring tokens, which inflated the recorded balance.
- **Consumer/extraction:** the inflated balance was withdrawn as ~2,475.91 WBNB.
- **Questions:** For every function that assumes a trusted caller, is the caller checked
  by `msg.sender`/role or an authenticated callback? Does the function verify that the
  tokens actually arrived before crediting a balance? Can a user call it directly?
- **Reference PoC:** [`Gym_2_exp.sol`](../benchmark/dfhl_pocs/2022-06/Gym_2_exp.sol).
- **Fix:** gate trusted-caller entrypoints with explicit caller checks and validate the
  actual balance delta before crediting deposits; never trust a self-reported amount.

## 7. Euler Finance — donation to reserves inflated balances (C151, TA01)

**Date/chain:** 2023-03-13 · Ethereum.

- **Accounting invariant:** supply/borrow balances and collateral value must be backed by
  real assets and cannot be inflated by direct transfers to protocol reserves.
- **Trigger:** a flash-loan-funded position repeatedly donated assets to reserves and
  interacted with the lending accounting so that account balances/collateral appeared
  larger than the attacker's real capital.
- **Consumer:** the lending market's collateral/health checks and liquidation logic.
- **Extraction:** the inflated position allowed borrowing and self-liquidation/withdrawal
  of ~$197M in DAI, USDC, stETH, and WBTC.
- **Questions:** Does a direct token donation or `donateToReserves` change any balance
  used for borrow limits? Can an attacker create a levered position and self-liquidate
  to realize unbacked value? Are reserves/shares valued with a formula that ignores
  donation-based inflation?
- **Fix:** separate donated reserves from depositor accounting, use internal accounting
  updated only through authenticated entrypoints, and bound borrowing/liquidation to
  actual deposited funds.

## 8. Balancer — fee-on-transfer balance tracking mismatch (C013, TA02)

**Date/chain:** 2020-06-28 · Ethereum.

- **Accounting invariant:** pool balance tracking must match the tokens actually held
  after transfer fees/burns.
- **Trigger:** a dYdX flash loan funded repeated trades between STA (a 1%-burn token) and
  ETH.
- **Mismatch:** the pool tracked nominal input/output amounts while the actual token
  balance shrank from transfer burns; STA was driven down to 1 wei while accounting
  remained inconsistent.
- **Consumer/extraction:** the distorted pool ratios let the attacker extract ETH, WBTC,
  LINK, and SNX from the imbalanced pools.
- **Questions:** Which tokens are deflationary, rebasing, or fee-on-transfer? Does the
  pool measure actual received/held balances or trust nominal amounts? Can repeated
  small swaps drive a reserve to dust?
- **Fix:** use actual balance deltas for fee-on-transfer tokens, reject unsupported
  tokens, and enforce invariant/slippage checks on pool state after every transfer.

## 9. NowSwap — duplicated K-constant update (C064, TA03)

**Date/chain:** 2021-09-15 · Ethereum.

- **Accounting invariant:** the constant-product invariant and all copies of its cached
  value must stay synchronized across swaps.
- **Bug:** an upgrade updated the K/reserve constant in 2 of 3 code locations, leaving a
  stale value used by one branch.
- **Trigger/extraction:** the attacker swapped 1 wei through the inconsistent path and
  received about 98% of the pool's reserves.
- **Why missed:** each individual arithmetic expression looked plausible; the bug was
  the mismatch between duplicated accounting state and the path that consumed it.
- **Questions:** Is the same invariant computed or cached in multiple places? Does every
  branch that mutates reserves also update the derived constant? Can a tiny input pass a
  check against a stale value and produce a huge output?
- **Reference PoC:** [`NowSwap_exp.sol`](../benchmark/dfhl_pocs/2021-09/NowSwap_exp.sol).
- **Fix:** keep one source of truth for reserves/K, recompute instead of caching, and
  assert input/output bounds and invariant preservation after every swap branch.

## 10. KyberSwap Elastic — double rounding breaks tick liquidity accounting (C203, TA04)

**Date/chain:** 2023-11-22 · Ethereum, Base, Polygon, Optimism, Arbitrum.

- **Accounting invariant:** a swap must not cross a tick/target price without updating
  the corresponding active liquidity.
- **Bug:** two rounding steps in `computeSwapStep()` let the computed final price exceed
  the target threshold while the code skipped the liquidity-state update.
- **Trigger:** strategic swaps moved liquidity across ticks and corrupted `baseL` /
  active-liquidity accounting.
- **Extraction:** the attacker drained about $48M across multiple deployments.
- **Questions:** Do floor/ceil directions in `sqrtRatio`/amount math agree? Can a step
  report reaching a target while leaving a tiny discrepancy in the opposite direction?
  Does crossing a tick always update liquidity, even when the amount is dust? Are
  round-trip and boundary invariants fuzzed?
- **Fix:** use invariant-preserving directed rounding, update liquidity on every crossing,
  assert post-step price/tick consistency, and fuzz boundary conditions around exact
  target hits.

## 11. Paid Network — compromised deployment key upgrades token to mint (C026, TA05)

**Date/chain:** 2021-03-05 · Ethereum.

- **Trust boundary:** upgrade authority over the PAID token contract.
- **Compromise:** the attacker obtained the deployment wallet's private key and upgraded
  the contract to enable unlimited minting, creating 59.4M unauthorized tokens.
- **Consumer:** token holders and liquidity pools accepting PAID as backing/price.
- **Why it is still an audit pattern:** unbacked minting is not only a code bug; excessive
  upgrade/mint authority or missing supply caps turn a key compromise into instant value
  creation.
- **Questions:** Who can mint or upgrade? Is there a timelock, multisig, and supply cap?
  Are mint/burn paths bounded by collateral or protocol revenue? Can an upgrade change
  token balances without a migration audit trail?
- **Fix:** put upgrade keys behind a timelocked multisig, separate minting rights from
  upgrade rights, enforce hard supply caps, and emit/verify supply accounting.

## 12. MooCAKECTX — double pledge without reward settlement (C125, TA06)

**Date/chain:** 2022-11-07 · BSC.

- **Accounting invariant:** rewards/balances must be settled before a position changes
  state, and the same tokens cannot be counted twice.
- **Bug:** the reward/staking logic failed to settle prior rewards before reinvesting;
  the attacker borrowed 50,000 CAKE, pledged twice in the same transaction, and withdrew.
- **Consumer/extraction:** duplicated pledge accounting produced an inflated reward
  claim, yielding about $143.9K profit.
- **Questions:** Does every deposit/withdraw/reinvest settle rewards and update balances
  before moving tokens? Can a flash loan loop repeat the same deposit? Are reward shares
  and staked principal accounted in separate variables?
- **Reference PoC:** [`MooCAKECTX_exp.sol`](../benchmark/dfhl_pocs/2022-11/MooCAKECTX_exp.sol).
- **Fix:** enforce checks-effects-interactions, call settlement before every state change,
  use per-user reward debt indexes updated atomically, and block same-transaction
  pledge/withdraw loops with cooldowns or invariants where appropriate.

## 13. The DAO — recursive `splitDAO` before balance update (C001, RE01)

**Date/chain:** 2016-06-17 · Ethereum.

- **Trust boundary:** DAO token holders could split into a child DAO and take their share
  of ETH.
- **Bug:** the contract sent ETH to the caller before zeroing/updating the attacker's
  token balance, and the fallback function could re-enter `splitDAO`.
- **Trigger/extraction:** recursive calls split the same balance repeatedly and extracted
  ~3.6M ETH before the exploit was contained.
- **Questions:** In every value-moving function, is the external call after all state
  updates? Can a receiver fallback re-enter the same or a related function? Does the
  contract use checks-effects-interactions and a reentrancy guard?
- **Fix:** update balances before sending value, use pull payments, add a reentrancy
  guard covering all related entrypoints, and test malicious fallback receivers.

## 14. Omni — cross-function reentrancy clears debt (C110, RE02)

**Date/chain:** 2022-07-10 · Ethereum.

- **Trust boundary:** an NFT money market with borrow and repay/clear paths sharing
  accounting state.
- **Bug:** two functions lacked reentrancy guards and violated checks-effects-
  interactions; during an external interaction the attacker re-entered the other function
  to clear their debt, then completed the borrow.
- **Consumer/extraction:** the borrower kept the borrowed ETH while the market recorded
  no debt, leaving bad debt (~$1.4M).
- **Questions:** Can a callback during one function re-enter a *different* function that
  reads/writes the same position? Are guards applied to every entrypoint that shares
  state, not only withdrawals?
- **Reference PoC:** [`Omni_exp.sol`](../benchmark/dfhl_pocs/2022-07/Omni_exp.sol).
- **Fix:** apply a protocol-wide reentrancy lock to all state-sharing entrypoints, update
  debt/collateral before external calls, and use explicit internal accounting.

## 15. Sturdy Finance — read-only reentrancy in Balancer oracle (C167, RE03)

**Date/chain:** 2023-06-12 · Ethereum.

- **Source/trigger:** while a Balancer pool was in a callback during a join/exit, its
  view functions returned transiently distorted values; the attacker used a flash loan
  and callback to trigger that state during Sturdy's oracle check.
- **Consumer:** Sturdy's lending market valued B-stETH-STABLE collateral from the
  manipulable Balancer price/oracle view.
- **Extraction:** inflated collateral value let the attacker borrow/drain about $775K.
- **Questions:** Does any oracle/price consumer read a view function that can be
  transient during a callback or pool reentrancy? Does the oracle check whether the pool
  is locked/in a callback? Are prices read from a TWAP or committed state instead of
  spot view output?
- **Reference PoC:** [`Sturdy_exp.sol`](../benchmark/dfhl_pocs/2023-06/Sturdy_exp.sol).
- **Fix:** query pool-lock/reentrancy status, use TWAP/committed prices, restrict
  collateral valuation during callbacks, and add a read-only reentrancy guard to oracle
  adapters.

## 16. dForce Lending — ERC-777 callback re-enters supply/withdraw (C011, RE04)

**Date/chain:** 2020-04-19 · Ethereum.

- **Trust boundary:** lending market accounting for supplied balances.
- **Bug:** an ERC-777 token invoked recipient/sender hooks during `transferFrom`; the
  market updated internal balances after the token transfer, allowing the hook to
  re-enter supply/withdraw.
- **Extraction:** repeated supply/withdraw cycles credited the same tokens multiple times
  and drained about $25M.
- **Questions:** Which listed tokens have callbacks/hooks (ERC-777, ERC-677, ERC-1363,
  ERC-721/1155 receiver hooks)? Does the protocol update state before calling token
  transfer? Does it support arbitrary tokens without a guard?
- **Fix:** apply nonReentrant to all affected entrypoints, update balances before
  external token calls, and restrict or explicitly handle callback-capable tokens.

## 17. Curve DEX — compiler bug in reentrancy guard (C185, RE05)

**Date/chain:** 2023-07-30 · Ethereum.

- **Trust boundary:** Vyper pools' `@nonreentrant` locks intended to protect pool
  functions.
- **Bug:** a Vyper compiler issue in certain versions (0.2.15/0.2.16/0.3.0) generated
  faulty reentrancy guard storage handling, so the expected lock did not protect some
  functions in the compiled bytecode.
- **Trigger/extraction:** attackers re-entered pool functions across multiple pools and
  extracted ~$61.7M (partially recovered).
- **Questions:** Which compiler versions built the deployed bytecode? Was the source
  compiled and tested at the bytecode level? Do lock slot/storage layouts vary across
  pools with different storage prefixes? For audited code, verify the deployed artifact
  matches and check compiler bug advisories.
- **Reference PoC:** [`Curve_exp02.sol`](../benchmark/dfhl_pocs/2023-07/Curve_exp02.sol).
- **Fix:** upgrade compiler to a patched version, add storage-layout tests for guard
  slots, and consider an explicit lock slot/check independent of compiler codegen.

## 18. Qubit Finance — zero-address deposit bypasses token transfer (C077, IV01)

**Date/chain:** 2022-01-28 · BSC.

- **Trust boundary:** QBridge deposit accepted a token address and amount and credited the
  caller's collateral.
- **Missing validation:** the deposit function did not reject the zero address token
  and used a low-level `call` without verifying token transfer success; with no ETH and
  a zero-address token, the transfer "succeeded" without moving real value, yet the
  bridge credited the deposit.
- **Extraction:** the attacker minted 77,162 qXETH and borrowed ~$80M in assets.
- **Questions:** Are token/asset addresses checked for zero, allowlisted, and verified
  after transfer? Is return data from `transfer`/`transferFrom` checked? Can zero-value
  or zero-address inputs bypass accounting?
- **Reference PoC:** [`Qubit_exp.sol`](../benchmark/dfhl_pocs/2022-01/Qubit_exp.sol).
- **Fix:** reject zero address and unsupported assets, use SafeERC20 and check actual
  balance deltas, and validate all deposit inputs before crediting.

## 19. Prisma Finance — unvalidated flash-loan callback origin (C233, IV02)

**Date/chain:** 2024-03-28 · Ethereum.

- **Trust boundary:** `onFlashLoan` callback on MigrateTroveZap, intended to process
  migration logic only for loans initiated by the zap.
- **Missing check:** the callback did not validate the initiator/origin of the flash
  loan (and the user-supplied data path), so an attacker could call it with crafted
  parameters and run privileged migration actions.
- **Consumer/extraction:** attacker hijacked troves and extracted 3,257.69 ETH (~$11.6M)
  in collateral.
- **Questions:** Does every callback verify `msg.sender` is the expected lender,
  `initiator == address(this)`, the loan token/amount, and callback data created by the
  protocol? Can a user-supplied path/route select arbitrary troves or targets?
- **Reference PoC:** [`Prisma_exp.sol`](../benchmark/dfhl_pocs/2024-03/Prisma_exp.sol).
- **Fix:** authenticate lender and initiator, bind callback data with a hash/nonce, and
  restrict user-supplied parameters to a tight allowlist.

## 20. Mure — caller-controlled signer falls through ERC-1271 (C384, IV03)

**Date/chain:** 2026-05-23 · Ethereum.

- **Trust boundary:** signature authorization in `MureDistribution`, intended to verify
  an authorized signer before allowing `transferFrom` of tokens approved to the proxy.
- **Missing check:** a caller-controlled signer address was passed to
  `SignatureChecker`, which fell through to the ERC-1271 contract-signature path; a
  crafted signer/contract made `isValidSignature` return true for a forged signature.
- **Extraction:** attacker authorized `transferFrom` of 4.85M QUEST tokens and sold them
  for ~5.45 ETH.
- **Questions:** Is the signer address fixed/immutable or caller-supplied? Does
  SignatureChecker accept ERC-1271 contracts where an EOA is expected? Are signer,
  digest, nonce, chain, and verifying contract all bound? Can a malicious contract
  satisfy the signature check?
- **Fix:** hardcode/allowlist the expected signer, require EOA signature or verify the
  ERC-1271 implementation explicitly, bind all fields into the digest, and consume
  nonces.

## 21. AzukiDAO — signature replay because claim flag is never set (C175, IV04)

**Date/chain:** 2023-07-03 · Ethereum.

- **Trust boundary:** governance token claim authorized by an off-chain signature.
- **Missing check:** the `signatureClaimed` mapping was read/never set (or never verified
  before use), so a single valid signature could be replayed across multiple
  transactions.
- **Extraction:** the attacker replayed one signature repeatedly and took ~1.79M BEAN
  tokens (~$68K).
- **Questions:** Is every signature bound to a unique nonce/order ID and marked consumed
  before payout? Does the digest include chain ID, contract address, recipient, amount,
  and claim type? Can a second claim reuse the same signature after state changes?
- **Reference PoC:** [`AzukiDAO_exp.sol`](../benchmark/dfhl_pocs/2023-07/AzukiDAO_exp.sol).
- **Fix:** mark nonces/order IDs consumed before external calls, include all claim
  fields in the signed digest, and verify chain/contract binding.

## 22. Panoptic V1.1 — XOR fingerprint hash collisions (C323, IV05)

**Date/chain:** 2025-08-25 · Base, Unichain, Ethereum (disclosed before exploitation).

- **Trust boundary:** position fingerprinting/hash checks used to validate positions and
  collateral requirements.
- **Missing property:** the position fingerprint used non-collision-resistant XOR
  hashing, so two distinct position combinations could collide.
- **Consumer risk:** an attacker could construct a colliding position fingerprint to
  bypass collateral checks and drain liquidity pools.
- **Questions:** Are position/order/proof hashes built with a collision-resistant hash
  over every economically meaningful field? Can XOR or additive combinations cancel
  fields? Does the contract re-verify the underlying position after a hash match? Are
  proof leaves bound to all parameters and the root?
- **Fix:** use keccak256 over length-prefixed canonical encodings of all fields, avoid
  XOR/commutative aggregation for security-sensitive identities, and validate the full
  position state rather than a compressed fingerprint.
