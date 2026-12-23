# TA01 — Share / LP Valuation & Donation

**Core invariant:** A share, LP token, receipt token, or vault position must be minted
and redeemed at an exchange rate that cannot be profitably distorted by an attacker's
direct token transfer, raw `balanceOf` donation, pool reserve imbalance, or deposit/
withdraw ordering. Each share must be backed by the assets accounted to it.

**One-line test:** Does any `mint`/`deposit`/`redeem`/`withdraw`/LP-valuation path use
`balanceOf(address(this))`, raw pool reserves, or an easily donated/spot quantity as
`totalAssets` or share price, such that a donation or imbalance makes shares mint too
many/few or lets the attacker redeem more than their share?

**Priority:** Highest. Share inflation/donation is a classic atomic drain across empty
vaults, newly created markets, and LP-collateralized lending.

**Flash-loan lens:** **Strong.** Flash loans can supply a large donation or pool
imbalance, which is then recovered on exit/withdraw while victims' deposits or the
protocol's collateral valuation bear the loss. Compute the donation vs. share supply and
victim deposits, account for virtual shares/dead shares, deposit/withdraw fees, minimum
amounts, lockups, and cap. Confirm the full donate → mint/redeem → recover sequence is
atomic and net-profitable after fees.

---

## Mechanism

1. A vault/pool values shares as `totalAssets / totalSupply`, where `totalAssets` is
   computed from `token.balanceOf(vault)` or an analogous raw balance.
2. **First-depositor / inflation path:** attacker deposits a tiny amount (or is first),
   donates a large amount directly to the vault (raising `totalAssets` while
   `totalSupply` stays tiny), so each share is worth a lot. A victim deposits and due to
   rounding receives zero or too few shares; the attacker redeems their shares and
   captures the victim's deposit.
3. **LP valuation path:** an external protocol values LP tokens or pool shares from raw
   reserves / spot balances; attacker flash-swaps or donates to skew reserves, borrows
   against inflated LP collateral or mints excess shares, then reverses the skew.
4. Variants include donation before first deposit, rebasing or fee-on-transfer tokens
   changing balances, `sync`/`skim` helpers, share price used as a collateral oracle, and
   totalAssets snapshots that count tokens sent after a deposit.

## Variants

| Variant | What to look for |
|---|---|
| Empty-vault inflation | `totalSupply == 0` or tiny; `totalAssets = balanceOf(vault)`; no virtual shares/dead shares/minimum mint |
| Direct donation | Plain `transfer`/`transferFrom` to vault increases `balanceOf` without minting shares |
| Raw balance `totalAssets` | Accounting reads token balance instead of internal tracked assets; sees donations, rebases, dust |
| LP reserve valuation | Protocol prices LP/share using `getReserves`, `balances()`, `get_virtual_price`, or `balanceOf(pair)` spot state |
| Deposit ordering | `mint` before `transferFrom`, or `transferFrom` before `totalAssets` snapshot with fee-on-transfer; shares computed on stale balance |
| Rounding to zero | Victim deposit mints 0 shares (or attacker gets excess) because of floor division at inflated price |
| Withdraw sequencing | Assets transferred before burning shares / before updating totalAssets; callback can redeem again (cross-tag RE01/RE03) |
| Share price oracle | Lending protocol uses vault share price / LP token price as collateral; donation inflates borrowing power |

## Where to look

```
rg -n "totalAssets|totalSupply|balanceOf\\(address\\(this\\)\\)|balanceOf\\(.*vault|getReserves|get_virtual_price|convertToShares|convertToAssets|pricePerShare|previewDeposit|previewRedeem" src
rg -n "deposit\\(|withdraw\\(|mint\\(|redeem\\(|depositFor|redeemFor" src
rg -n "sync\\(|skim\\(|donate|firstDeposit|MINIMUM_LIQUIDITY|virtual|_decimalsOffset" src
```

Also trace any external consumer that reads the vault/pool share price or LP reserve
value (lending collateral, liquidation, rewards). The bug may be in the consumer even if
the vault itself is standard.

## Audit questions

1. **What is the exact share price formula?** Write it in units: assets per share, LP
   reserves ratio, virtual price. Which external calls/balances feed it?
2. **Can `totalAssets` be changed without minting/burning shares?** Look for raw
   `balanceOf(this)`, direct donations, rebasing tokens, fee-on-transfer residuals, or
   unclaimed rewards mixed into assets.
3. **What protects the empty/tiny-supply state?** Is there a dead-share burn, virtual
   shares/assets offset (`_decimalsOffset`), minimum initial deposit, or lock of first
   shares? Test the smallest deposit and smallest donation.
4. **Rounding direction:** When shares are minted on deposit, does division round down
   (favor vault) or up? When assets are returned on redeem, does it round down (favor
   vault)? Can a victim get zero shares?
5. **Deposit/withdraw ordering:** Are assets transferred before or after share
   calculation and state update? Does fee-on-transfer mean the accounted assets are less
   than transferred?
6. **External LP valuation:** Does a lender value LP tokens using spot reserves or
   `get_virtual_price` while a pool can be imbalanced or is mid-withdrawal (cross-tag
   RE03)? Is there a manipulation-resistant oracle or committed price?
7. **Caps and lockups:** Is there a per-user/total cap, deposit fee, withdrawal
   cooldown, or minimum amount that changes the economics? Can the attacker use multiple
   accounts/loops?

## Feasibility checklist

```
first-depositor gain ≈ victim_deposit_or_protocol_extraction
                      - donation_locked_or_recovered
                      - deposit/withdraw_fees - gas
LP-valuation gain     = extra_borrow_or_mint_from_inflated_collateral
                      - swap_fees_round_trip - slippage - flash_fee - gas
```

- Compute the share supply and asset balance at the fork block; simulate the attacker's
  deposit/donation in exact integer units (including decimals).
- Check whether a donation can be recovered: in an ERC-4626-style vault the attacker
  redeems their shares to recover most of the donation, leaving the victim's deposit
  captured by the share price.
- For an LP-collateral path, compute how much collateral value changes per unit of
  imbalance and how much the protocol will lend against it; compare to round-trip cost.
- Account for virtual shares/assets, dead shares, deposit fees, withdrawal fees, caps,
  and minimum liquidity; these often kill the small-supply attack.
- Verify the victim deposit/lending borrow is actually callable in the same transaction
  or in a realistic follow-up; if multi-block, label capital-locked.

## Vulnerable vs safe

```solidity
// VULNERABLE — raw balance as totalAssets, no virtual offset/minimum
function totalAssets() public view returns (uint256) {
    return asset.balanceOf(address(this));
}
function deposit(uint256 assets) external returns (uint256 shares) {
    shares = assets * totalSupply() / totalAssets(); // first deposit / donation breaks this
    asset.transferFrom(msg.sender, address(this), assets);
    _mint(msg.sender, shares);
}

// SAFE — tracked internal assets + virtual shares and minimum initial liquidity
function totalAssets() public view returns (uint256) {
    return _totalManagedAssets; // updated only on deposit/withdraw, not raw balance
}
function _convertToShares(uint256 assets, bool roundUp) internal view returns (uint256) {
    // OpenZeppelin-style virtual offset defeats empty-vault inflation
    return assets.mulDiv(totalSupply() + 10**_decimalsOffset(), totalAssets() + 1,
                         roundUp ? Math.Rounding.Ceil : Math.Rounding.Floor);
}
```

For LP-token collateral, do not value the LP from spot reserves inside the same
transaction; use a manipulation-resistant oracle or commit the valuation before
callback/withdrawal, and verify the collateral's true redeemable backing.

## Fix patterns

- Track managed assets internally (`totalAssets` state variable) rather than reading raw
  `balanceOf`; do not count direct donations, rebases, or stray transfers as depositor
  assets.
- Use OpenZeppelin ERC-4626 `_decimalsOffset` / virtual shares and assets, or burn a
  minimum initial share amount to a dead address, and enforce a minimum deposit/mint.
- Mint shares only after accounting for the actual received amount (measure balance
  delta for fee-on-transfer tokens) and round share minting down, asset payout down.
- Update state before external transfers/callbacks; use a reentrancy guard where needed
  (cross-tag RE01/RE04).
- For LP/share collateral, use a resistant oracle or verify reserves/backing directly and
  protect against read-only reentrancy (cross-tag RE03).
- Add tests: first depositor + donation + victim deposit; zero-share victim; fee-on-
  transfer deposit; direct donation then redeem; LP reserve skew then borrow.

## Common false positives

- `_decimalsOffset` / virtual shares make the donation attack unprofitable; verify the
  offset and test exact numbers rather than dismissing by name.
- `totalAssets` uses internal accounting and ignores direct transfers/rebases.
- A minimum initial deposit/dead shares prevents the attacker from owning ~100% of a tiny
  supply.
- The share price is only displayed in a view helper and is never used for minting,
  redeeming, collateral valuation, or rewards.
- The pool is deep and the manipulation cost exceeds the extractable value; show the
  numbers and fees rather than assuming safety.
