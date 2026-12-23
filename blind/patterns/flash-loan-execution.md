# Flash-Loan Execution Lens

**This is an execution lens, not an extra attack pattern.** A flash loan does not create
a vulnerability; it temporarily supplies capital inside one transaction, repaid before
the transaction ends. Use this file alongside `AGENTS.md` and the pattern cards when the
goal is to find **flash-loan-funded exploits** or to decide whether a candidate is
atomic.

**Relevance varies by mechanism.** Reentrancy, share/LP valuation, reward/interest
accounting, rounding loops, and some input/path bugs can be atomic when state changes
synchronously. Missing authorization, uninitialized proxies, arithmetic/decimal errors,
signature flaws, and proof bugs usually work without borrowed capital — do not force a
flash-loan narrative onto them. Judge each candidate by actual atomicity and economics.

---

## What makes a finding a flash-loan exploit

All five must hold:

1. **A vulnerable sink** is reachable by an unprivileged attacker (missing check,
   accounting distortion, callback, bad input, or signature/proof flaw).
2. **Temporary capital helps or is required**, and the needed asset/amount is actually
   available from a lender at the fork block.
3. **The whole sequence is atomic** — borrow, precondition/state distortion, vulnerable
   call, extraction, unwind, and repayment fit in one transaction or callback.
4. **The attacker can repay principal + premium** from extracted value or recovered
   capital, without relying on a later transaction.
5. **Net profit > 0** after loan premium, swap fees round-trip, slippage, donation or
   collateral cost, gas, and any lockup.

If value must persist across blocks, or a cooldown/timelock/multi-block snapshot blocks
the sequence, label the attack **capital-locked / multi-block** — not an atomic flash-loan
exploit.

---

## Flash-loan providers and callbacks

Fees change by governance; verify on-chain before hardcoding. The important audit point
is matching the **callback and repayment style** of the real provider.

| Provider style | Borrow entrypoint | Repay callback | Typical fee | How to repay |
|---|---|---|---|---|
| Pool-style flash lender | `flashLoanSimple` / `flashLoan` | `executeOperation(...)` | default ~0.05% (older pools ~0.09%) | approve lender for `amount + premium` |
| Vault-style flash lender | `flashLoan` | `receiveFlashLoan(...)` | often 0% | **transfer** `amount + fee` to the lender (it checks balance; approval alone is not enough) |
| Constant-product pair (V2-style) | `pair.swap(...)` with non-empty `data` | `uniswapV2Call` (or fork callback) | ~0.3% (forks vary) | pay the pair inside the callback in the required token before returning |
| Concentrated-liquidity pool (V3-style) | `pool.flash(...)` | `uniswapV3FlashCallback` (or fork callback) | pool fee tier (e.g., 0.01%–1%) | **transfer** `amount + fee` to the pool |
| Unlock-style pool (V4-style) | `unlock` + `take`/`settle` | `unlockCallback` | pool fee tier | settle the currency owed before the unlock ends |
| ERC-3156 / flash-mint lender | `flashLoan` / `flashMint` | `onFlashLoan(...)` | lender-set / mint fee | approve lender for `amount + fee`; return the required callback hash |
| DODO-style pool | `flashLoan` | `DVMFlashLoanCall` / `DPPFlashLoanCall` | configurable | transfer borrowed amount + fee back to `msg.sender` (verify variant) |
| Callback-variant vault | `flashLoan` | provider-specific callback | often 0; verify | approve or transfer per the provider's check — test it |

When auditing a protocol, also check whether it **implements ERC-3156** or exposes a
permissionless callback that bypasses its own checks.

**Callback access control:** require `msg.sender == expectedProvider` (and the expected
pair/pool for flash swaps) in every callback, and validate the initiator. Without it,
anyone can call the callback and move tokens or use approvals set up for the loan.

## Callback/interface signals

```
flashLoan(            flashLoanSimple(      flash(              flashMint(
executeOperation(     onFlashLoan(          receiveFlashLoan(   providerCallback(
uniswapV2Call(        forkV2Callback(       forkV3Callback(     unlockCallback(
IERC3156FlashBorrower  IFlashLoanReceiver  IFlashLoanRecipient
```

Also look for: a contract that holds borrowed tokens only transiently; approvals set for
a lending pool before/after a state transition; assertions that balance increased inside
the same transaction; helper contracts that receive tokens and call back into the
protocol; and callbacks that update accounting after transferring or minting.

---

## Step-by-step flash-loan audit pass

1. **Find the vulnerable sink first** (AGENTS.md Steps 0–2). Do not start from a
   flash-loan template and hunt for a place to use it.
2. **Decide whether capital changes the attack**:
   - Direct drain, missing auth, uninitialized proxy, forged signature: **no loan needed**.
   - Share/LP donation, reward/interest snapshot, balance-threshold check, collateralized
     borrow against inflated accounting, or callback reentrancy funded by borrowed
     tokens: **loan likely needed**.
3. **Estimate the required size and distortion**:
   - Donation/share inflation: compare donation to share supply and victim deposit, and
     account for deposit/withdraw fees, virtual shares/dead shares, and lockups.
   - Reentrancy: ensure the borrowed amount is available and the pool can transfer it
     before the callback; account for the reentrancy guard of the lender and target.
   - Reward/interest: compute accrual per unit of capital and whether a snapshot,
     cooldown, or minimum staking period blocks same-transaction capture.
   - Rounding: determine dust per iteration and whether capital lets the attacker cross
     a threshold or loop profitably.
4. **Choose a provider and verify availability** at the fork block: token balance,
   liquidity, fee, callback variant, and whether the target's guard blocks reentrancy
   from that provider during the callback.
5. **Order the transaction**:
   ```
   flash borrow → manipulate/seed/enter → call vulnerable sink
                → extract or unwind → reverse temporary state → repay amount + premium
   ```
   Check whether the target updates state before or after its external call, whether the
   lender is ERC-3156 vs vault vs pair style, and whether you can receive and repay the
   asset in the same callback.
6. **Compute economics**:
   ```
   gain  = extracted value + recovered unwind value (count once)
   cost  = loan premium + swap fee entry + swap fee exit + slippage
           + donation/collateral cost + gas + locked capital opportunity cost
   net   = gain - cost
   ```
   Include each leg. For nested loans, add every premium. If borrowed tokens are part of
   a swap, track that the pool must also pay out the counterpart token.
7. **Check atomicity blockers**: multi-block TWAP/snapshot, keeper-only update, timelock,
   withdrawal/deposit cooldown, per-block or per-account caps, borrow/supply caps, pause,
   minimum staking duration, non-reentrant guard that blocks the required call, or
   signature/nonce consumed in a previous block.
8. **Write the PoC** with the real lender interface, repay in the callback, and assert
   net profit after repayment. If RPC/Foundry is unavailable, mark it **pending fork verification**.

---

## Minimal flash-loan PoC skeleton (pool-style lender)

```solidity
address constant LENDER = address(0); // real pool-style lender at fork block
address constant ASSET  = address(0); // borrowed asset and repayment asset

contract FlashLoanPoC is Test {
    function setUp() public {
        vm.createSelectFork(vm.envString("RPC_URL"), FORK_BLOCK);
    }

    function testExploit() public {
        uint256 before = IERC20(ASSET).balanceOf(address(this));
        uint256 amount = 1_000_000e6; // size allowed by available liquidity
        ILender(LENDER).flashLoanSimple(address(this), ASSET, amount, "", 0);
        assertGt(IERC20(ASSET).balanceOf(address(this)), before, "no net profit");
    }

    function executeOperation(
        address asset,
        uint256 amount,
        uint256 premium,
        address initiator,
        bytes calldata
    ) external returns (bool) {
        require(msg.sender == LENDER && initiator == address(this), "callback");
        // 1. state distortion / deposit / swap / seed
        // 2. call the vulnerable sink
        // 3. withdraw / unwind / reverse temporary state
        // 4. approve the lender for amount + premium
        IERC20(asset).approve(LENDER, amount + premium);
        return true;
    }
}
```

## Minimal V2-style flash-swap skeleton

```solidity
function testExploit() public {
    uint256 before = IERC20(WETH).balanceOf(address(this));
    IPair(PAIR).swap(AMOUNT0_OUT, 0, address(this), hex"01");
    assertGt(IERC20(WETH).balanceOf(address(this)), before, "no net profit");
}

function uniswapV2Call(address sender, uint256 amount0, uint256, bytes calldata) external {
    require(msg.sender == PAIR && sender == address(this), "callback");
    // distort state, call vulnerable sink, unwind
    uint256 repay = amount0 * 1000 / 997 + 1; // verify the pool's actual fee
    IERC20(TOKEN0).transfer(PAIR, repay);
}
```

Repayment style matters: vault-style lenders check their token balance, so **transfer**
`amount + fee`; V3-style pools likewise require a transfer; ERC-3156 lenders pull via
allowance; DODO-style pools expect the borrowed amount + fee returned by transfer to
`msg.sender` (verify the exact variant). A PoC that approves the wrong lender or sends
repayment to the wrong address will revert — that is a PoC bug, not proof the exploit is
impossible.

---

## Pattern-by-pattern flash-loan relevance

| Pattern | Flash-loan relevance | Check first |
|---|---|---|
| **AC01 Missing auth** | Usually none; may amplify a drain or threshold check | Whether the entrypoint is directly reachable; cap on extracted balance |
| **AC02 Initialization** | Usually none; loan could satisfy an init balance/amount check if any | Whether initializer is already called; can attacker front-run |
| **AC03 Arbitrary call** | Usually none; loan may fund the calldata's token amount | Target/calldata control, accessible balance/approvals |
| **AC04 Approval abuse** | Usually none; loan can supply a threshold/from balance | Victim allowance, public `from`, permit binding |
| **AC05 Proxy/ownership takeover** | Usually none; governance flash loan only if voting/snapshot is same-tx and unprotected | Initializer, upgrade auth, admin slot, timelock |
| **AC06 Caller spoofing** | Usually none; contract-based caller tricks may need deployment only | Trusted forwarder, `tx.origin`, constructor/reentrancy caller state |
| **TA01 Share/LP valuation** | **Core.** Donation or reserve imbalance can be flash-funded | Share supply, virtual shares/dead shares, deposit/withdraw fees, lockups |
| **TA02 Exchange-rate mismatch** | **Conditional/strong** if mismatch is per-trade or manipulable in one tx | Rate source, update timing, unit direction, caps |
| **TA03 Arithmetic/decimal** | Usually none; may be looped/amplified if payout scales with input | Formula, repeatability, fee base, balance cap |
| **TA04 Rounding/precision** | **Conditional.** Capital can cross thresholds or loop dust | Dust per call vs gas, round direction, minimums, caps |
| **TA05 Unbacked mint** | **Strong** if mint requires temporary collateral/balance or can be looped | Mint condition, supply cap, backing, redeem liquidity |
| **TA06 Fee/reward/interest** | **Core/strong** when reward or interest snapshots occur after capital enters | Snapshot timing, cooldown, accrual order, reward asset liquidity |
| **RE01 Classic reentrancy** | **Strong.** Often atomic by itself; loan supplies capital for deposit/borrow leg | State ordering, guard coverage, reentrant call reachability, repayment asset |
| **RE02 Cross-function/contract** | **Strong.** Flash loan triggers callback and reenters alternate path | Shared state, guard on every entrypoint, cross-contract reads |
| **RE03 Read-only reentrancy** | **Core.** Flash-funded pool exit/removal triggers callback, view is read by lender | View formula, transient state ordering, consumer guard/commit check |
| **RE04 Callback/token hook** | **Strong.** Hook fires synchronously; loan may fund deposit/transfer | Token hook support, state order, guard, hook allowlist |
| **RE05 Compiler/guard bug** | **Conditional.** Only matters if guard bypass enables atomic callback extraction | Compiler version, guard key/slot, actual bytecode coverage |
| **IV01 Missing input validation** | Usually none; may need loan if a threshold/balance check is bypassed | Which bad value is attacker-controlled, payload/value sink |
| **IV02 Path/route validation** | **Conditional.** Attacker pool/route can be traded atomically; loan may fund size | Path endpoints, pool/token allowlist, min-out, recipient, calldata target |
| **IV03 Signature verification** | Usually none; a forged signature is direct, loan may fund amount check | Digest fields, signer/zero check, domain, nonce, field binding |
| **IV04 Signature replay** | **Conditional/strong** if replay can repeat immediately or in loop | Nonce/order consumption, per-tx cap, balance/allowance limit |
| **IV05 Hash/Merkle/proof** | **Conditional** if claim mints/withdraws instantly; loan usually unnecessary | Proof field coverage, nullifier, root update, payout liquidity |

---

## Flash-loan-specific false positives / kill criteria

- **`flash loan` in a comment or test helper does not prove the attack was atomic.**
  Confirm the real transaction sequence or reproduction.
- **A protocol borrow is not a flash loan.** Distinguish collateralized borrowing from an
  uncollateralized same-transaction loan.
- **Borrowed principal is not profit.** Assert net balance after repayment or account for
  it explicitly.
- **Repayment must match the provider's style.** Approving a vault/V3 pool that expects a
  transfer will revert; transferring to a lender that expects an allowance may not repay.
  Verify before claiming the attack works.
- **A multi-block snapshot or cooldown kills the loan path.** If rewards/interest use a
  previous block's balance, same-tx deposit + claim cannot capture them.
- **The target's reentrancy guard may block the callback.** Check the guard on the called
  function and whether the borrowed token/pair calls back before state finalizes.
- **Fees compound.** Nested loans, two-leg swaps, and donation costs can exceed the
  extraction. Show the net numbers.
- **If a direct attack works without a loan, report it as a direct bug first.** A loan
  story is not required to make a finding valid.
