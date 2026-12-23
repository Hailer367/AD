# IV02 — User-Supplied Path / Route Validation

**Core invariant:** A user-supplied swap path, route, pool list, bridge route, or
recipient must be validated so the operation spends only the intended input token,
receives at least the intended output, interacts only with trusted pools/tokens, and
delivers output to the intended recipient. A caller must not be able to route value
through an attacker-controlled pool/token or redirect output.

**One-line test:** Can an attacker control a path/route/token list/recipient so the
contract swaps through an attacker-created pool/token, mints/sends output to the
attacker, bypasses per-hop min-out/slippage checks, or spends more than intended?

**Priority:** High. Router/aggregator path validation bugs can drain user approvals,
send output to the wrong recipient, or execute arbitrary token transfers through
attacker-controlled pools.

**Flash-loan lens:** **Conditional.** If the exploit uses an attacker pool/token to
capture fees/slippage or manipulate a price, a flash loan may fund trade size and amplify
the extraction within one transaction. If the bug merely redirects output/recipient or
tricks a swap through a malicious token, no loan is needed. Check min-out/recipient
binding, pool allowlist, per-hop validation, and loan repayment from extracted value.

---

## Mechanism

1. A router/aggregator/vault accepts a path or route from the caller:
   ```
   swap(address[] path, uint256 amountIn, uint256 minOut, address to)
   ```
   or a struct with multiple hops/pools/adapters.
2. Validation is incomplete:
   - `path[0]`/`path[last]` not checked to match intended input/output tokens, or `to`
     is caller-supplied without binding to the actual user;
   - path length/continuity not checked (a hop can be an arbitrary token/pool);
   - intermediate pools/tokens are not allowlisted, so the attacker creates a pool with
     a malicious/valuable token and routes through it, taking the input token with a
     fake rate or minting an attacker token;
   - per-hop min-out is missing or only checked on the final amount using a stale/
     manipulable rate; a malicious intermediate token/pool can return fabricated
     balances/amounts;
   - the router calls arbitrary calldata/target from the route struct, allowing
     `transferFrom`/`approve`/`transfer` on tokens the router has approvals for;
   - output is sent to `to` from calldata, which is attacker-controlled even though the
     user initiated the swap via a relayer/meta-tx (the user's input tokens are spent and
     the output goes to the attacker).
   - cross-chain route/bridge destination address/chain not bound to the user's request.
3. Attacker submits a crafted route; the router executes swaps through the attacker's
   pool/token or forwards output/approvals to the attacker; user/protocol funds are lost
   or the router's approvals are drained.

## Variants

| Variant | What to look for |
|---|---|
| Path endpoints unchecked | `path[0]`/`path[last]` not validated vs requested tokenIn/tokenOut |
| Arbitrary intermediate pool/token | No allowlist for tokens/pools/adapters; attacker creates pool/token and routes through it |
| Recipient not bound | `to` comes from calldata or relayer; output sent to attacker while user pays input |
| Missing min-out/slippage | `minOut == 0`, no per-hop min-out, output checked against manipulable quote |
| Arbitrary route calldata | Route struct includes `target`/`callData`/`module` with no allowlist/selector check (cross-tag AC03) |
| Split/multi-hop accounting | Amounts distributed across hops without verifying each hop output; attacker takes input on a hop |
| Token ordering/malformed path | Sorting/address assumptions (`token0 < token1`) not enforced; path mistake spends wrong token |
| Multi-step/permit route | Route includes permit/approve calls to arbitrary spender or token |
| Cross-chain route | Destination chain/address not bound to user's signed request; message can be redirected |

## Where to look

```
rg -n "path\\b|route\\b|routes\\b|swapPath|tokenPath|poolPath|recipient|to\\b|receiver" src
rg -n "exactInput|exactOutput|multiHop|swapExact|aggregate|multicall|adapter|module|target|callData" src
rg -n "minAmountOut|amountOutMin|minOut|slippage|deadline|allowlist|whitelist|isPool|isToken" src
```

Read every function taking `address[]` path, route structs, swap adapters, or user-supplied
`to`. Trace each element: is it validated against an immutable/registered set, and does
it bind to the caller/user authorization (including relayed calls)?

## Audit questions

1. **Are path endpoints validated?** Does the contract verify `path[0] == tokenIn` and
   `path[last] == tokenOut` against the asset the user/contract actually intends to
   spend/redeive?
2. **Can intermediate tokens/pools be attacker-controlled?** Is there an allowlist of
   pool/token/adapter addresses? Could the attacker deploy a pool for the input token and
   a fake token that returns arbitrary amounts, or use an existing pool without verification?
3. **Is the recipient bound to the payer?** If `to`/recipient is caller-supplied, can a
   user be tricked/relayed into sending output to the attacker? Is `msg.sender` bound
   when the contract pulls from a user?
4. **Slippage/min-out:** Is there a per-hop and final min-out? Is the quote used to check
   output from the actual swap or from a manipulable/attacker-influenced source? Is
   deadline enforced?
5. **Route calldata:** Does the route include arbitrary target/selector/calldata for
   approvals/transfers/swaps? Is it allowlisted and validated (cross-tag AC03)?
6. **Accounting across hops:** Does the contract track input/output per hop or trust
   returned values? Could an intermediate token/pool report inflated balances/amounts?
7. **Direct vs router path:** Does the target contract assume only the trusted router can
   call it? Can an attacker bypass router validation by calling the pool/swap target
   directly with their own path?
8. **What does the attacker gain?** User input tokens, router approvals, fee/slippage
   capture, arbitrary token mint/swap, or redirection of protocol funds.

## Feasibility checklist

```
gain = user_or_router_value_captured (input spent, approvals drained, fees/slippage captured)
cost = gas + token/pool deployment + flash_fee (if funding trade size) + swap fees
net  = gain - cost
```

- Show the exact crafted path/route and each hop's token/pool; verify the contract
  accepts it without reverting.
- For an attacker-controlled pool/token, deploy a minimal mock token/pool on the fork
  that returns an attacker-favorable rate or transfers input to the attacker; confirm
  the router uses it.
- For recipient redirection, show a victim/relayer flow where the user's input is spent
  but output goes to the attacker; verify the output `to` is not bound.
- Check whether the router/pool holds approvals or funds that the crafted route can pull.
- If flash capital is needed, show the leveraged capture exceeds premium + fees and can
  repay in the same tx.
- Verify no allowlist, endpoint check, or min-out gate blocks the crafted route.

## Vulnerable vs safe

```solidity
// VULNERABLE — caller controls path and recipient; accepts arbitrary intermediate token
function swap(address[] calldata path, uint256 amountIn, uint256 minOut) external {
    IERC20(path[0]).transferFrom(msg.sender, address(this), amountIn);
    uint256 out = amountIn;
    for (uint256 i; i < path.length - 1; i++) {
        out = _swapOnPool(path[i], path[i + 1], out); // arbitrary pool/token
    }
    require(out >= minOut, "slippage");
    IERC20(path[path.length - 1]).transfer(msg.sender, out);
}

// SAFE — validate endpoints, allowlisted intermediate tokens/pools, per-hop output, bound recipient
function swap(
    address tokenIn,
    address tokenOut,
    address[] calldata intermediate,
    uint256 amountIn,
    uint256 minOut,
    address to
) external {
    require(to == msg.sender, "recipient");
    require(tokenIn != tokenOut, "same");
    require(isSupported[tokenIn] && isSupported[tokenOut], "token");
    require(intermediate.length <= MAX_HOPS, "hops");
    _validateRoute(tokenIn, tokenOut, intermediate); // endpoints + allowlist + continuity
    IERC20(tokenIn).safeTransferFrom(msg.sender, address(this), amountIn);
    uint256 out = _executeValidatedRoute(tokenIn, tokenOut, intermediate, amountIn);
    require(out >= minOut, "slippage");
    IERC20(tokenOut).safeTransfer(to, out);
}
```

If the protocol integrates arbitrary DEX routers or bridge adapters, restrict target and
selector via allowlist, bind recipient to `msg.sender` (or a signed request), validate
path endpoints, and compute/check min-out independently.

## Fix patterns

- Validate path endpoints (`path[0]` == input token, last == output token) and continuity;
  never accept arbitrary intermediate tokens/pools. Use a governance allowlist for
  tokens, pools, adapters, and routers; reject duplicates/malformed paths and cap hops.
- Bind the output recipient to the payer/user (or a signed request binding recipient,
  amount, token, and chain); do not trust arbitrary `to` from calldata in relayed/user
  flows.
- Enforce per-hop and final minimum output/slippage and deadline; derive min-out from the
  user's request, not a manipulable/attacker quote. Validate returned amounts against
  actual balance deltas.
- Never let route structs contain arbitrary `target`/`callData`/approve operations unless
  strictly allowlisted and validated (cross-tag AC03).
- Protect the target pool/contract so it cannot be called directly with an unvalidated
  path, or enforce validation in the lowest-level swap function itself.
- Add tests with attacker-created malicious token/pool, wrong endpoints, redirected
  recipient, zero min-out, malformed path, and direct-target bypass; assert validation
  rejects them.

## Common false positives

- Path endpoints and intermediate tokens/pools are validated against immutable/registered
  allowlists, and output recipient is fixed or bound to `msg.sender`.
- `minOut`/deadline and actual balance-delta checks prevent unfavorable swaps; an attacker
  pool/token is not allowlisted or cannot return manipulated amounts.
- The user-supplied path only spends the caller's own tokens and delivers to the caller
  (no shared router approvals/funds at risk), and the contract checks output against
  trusted quotes.
- A trusted aggregator with arbitrary calldata is used only by the caller's own account
  with recipient bound, slippage enforced, and no protocol approvals at risk; verify
  there is no protocol-owned balance/allowance reachable.
- The route is cross-chain but destination chain/address is cryptographically bound to
  the user's signed request and verified on the destination; no redirection is possible.
