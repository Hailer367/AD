# Vulnerability Prevalence & Protocol Targeting

> **Reference-only research note.** Snapshot: 2026-12-23. This memo collects external
> 2025–2026 prevalence and targeting research; it is not derived from the 453-case corpus
> and must not be copied into the sanitized `blind/` bundle. Vendors use different scopes
> and taxonomies — do not add figures across sources.

## Short answer

- **Access Control:** common in audit findings and a top OWASP priority. As a standalone
  on-chain root cause it is the #3 loss category in the 218-incident research dataset
  ($994M, 12.8%). If private-key compromise, phishing, and signer/operational access are
  grouped under the same umbrella, access failures dominate realized losses.
- **Token & Share Accounting:** not a single standard audit label, but common: accounting
  bugs sit inside the #1 Logic/Business Logic finding bucket, plus arithmetic and rounding
  categories. They are especially concentrated in lending/CDP, DEX/AMM, and yield vaults.
- **Input Validation:** consistently a top 2–3 audit finding category (10–11%), but
  undercounted as a standalone incident cause because it usually enables logic, signature,
  bridge, or authorization exploits.
- **Reentrancy:** now relatively uncommon in audit totals — 2.1% in a 22-firm dataset and
  44 of 10,279 findings (~0.4%) in Guardian's portfolio — and ranked #8 in OWASP 2026. It
  still appears in periodic high-impact incidents (14 of 218 incidents, 3.3% of losses).
  Keep it in the playbook; do not expect it to dominate audit output.

**Distinguish three questions:** how often a class appears as an **audit finding**, how
often it causes a **realized exploit or dollar loss**, and how likely a particular protocol
is to be exploited. They are different populations. The arXiv study explicitly separates
audit output from exploit output; one cited prior study found fewer than 2% of 23,327
tool-flagged contracts were ever exploited. Audit finding frequency is not per-protocol
exploit probability.

## 1. Frequency in audits vs. realized exploits

| Class | Audit findings | Realized exploits / losses | Assessment |
|---|---|---|---|
| **Access Control** | **9.8%** of 23,818 findings (2,339; #4 category) across 22 firms, 2022–Q1 2026. Guardian's classic label is 153 of 10,279 findings (~1.5%), with many authorization issues absorbed into Logical Error (22.3%). **OWASP 2026: #1.** | **30 of 218 incidents, $994M, 12.8%** of cumulative losses (#3 root cause). Private-key compromise (45 incidents, $1,894M, 24.4%) and phishing/social engineering (12, $1,511M, 19.5%) are tracked separately; together with access-control failures they are **56.7%** of losses. | **Common and top-tier.** Horizontal across protocol types. Loss comparisons depend heavily on whether off-chain keys/operational access are included. |
| **Token & Share Accounting** | No single label. The relevant buckets are **Logic/Business Logic 14.6%** (#1), **Integer Overflow/Arithmetic 5.4%**, and **Precision/Rounding 2.4%** in the 22-firm dataset. Guardian's **Logical Error is 22.3%** (2,289 findings, #1) and 51.6% of its Critical/High findings. | Logic/Business Logic: **37 incidents, $298M, 3.8%**; Integer Overflow/Arithmetic: **7, $288M, 3.7%**. These buckets include non-accounting bugs and miss accounting bugs classified elsewhere. | **Common in audits, especially DeFi-specific accounting.** Not every logic finding is accounting, but logic/accounting is the largest audit bucket. |
| **Input Validation** | **10.0%** (2,372; #3) in the 22-firm dataset; **11.0%** (1,129; #2) in Guardian's portfolio. **OWASP 2026: #5** (“Lack of Input Validation”). | Rarely a standalone incident label; manifests inside bridge/message, signature, accounting, and authorization exploit paths. Signature/Replay alone: **2 of 218 incidents, $516M, 6.6%** of losses (~$258M mean). | **Common in audits, undercounted as a root-cause label.** Can produce extreme tail losses when validation binds signatures, proofs, or value-bearing parameters. |
| **Reentrancy** | **2.1%** (491 findings) in the 22-firm dataset; **44 of 10,279 (~0.4%)** in Guardian's portfolio. **OWASP 2026: #8** (down from #5 in 2025). | **14 of 218 incidents, $256M, 3.3%** of losses (~$18.3M mean). Hacken Q1 2026 counted 2 incidents / $2.77M. | **Uncommon in audit counts, not extinct.** Low-frequency, high-tail risk; modern variants are more often cross-function, callback/token-hook, or read-only than simple single-function reentrancy. |

Quarterly cross-checks show the same split: Hacken's Q1 2026 report ($482.6M across 44
incidents) attributes $71.9M across 6 access-control incidents — mostly key/cloud/
operational compromise — versus $2.77M across 2 reentrancy incidents, $18.75M across 7
business-logic/validation incidents, $26.4M for one integer-overflow incident, and $3.96M
across 2 donation/deposit-inflation incidents. Its 28 smart-contract-vulnerability
incidents totaled $86.2M. Only 6 of those 28 projects had a prior public audit.

Guardian's 2026 annual crypto-hack review adds a scope warning: across all crypto targets,
contract/protocol bugs caused **62% of smaller hacks** with known losses but only **25% of
hacks ≥$10M**, where keys, infrastructure, and access dominated. That review mixes DeFi,
exchanges, and custodial targets; use it for the split between code risk and operational
risk, not as a DeFi-only vertical ranking.

## 2. Which protocol types are targeted

Frequency and loss value point to slightly different target sets. **Lending, DEX/AMM, and
yield vaults dominate incident counts and audit-finding density; bridges, perpetuals, and
stablecoin/treasury systems produce larger individual losses and concentrate access-control
and validation risk.**

| Protocol type | Why it is targeted | Classes that concentrate here | Evidence |
|---|---|---|---|
| **Lending / money markets / CDPs** | Pooled collateral/debt accounting, health-factor math, liquidations, oracle inputs, composability. | **Token & Share Accounting** (debt/collateral/exchange-rate math), Reentrancy, Access Control, Input Validation. | Immunefi: at least **33 lending/CDP protocols hacked in 2026** for **$192M**, median loss $756K; 22 of 31 with known listing dates were live for over a year. Guardian audit portfolio: 28 lending reports, median 18.5 findings and 3.46 Critical/High per report. |
| **DEXs / AMMs / aggregators / routers** | LP share/reserve valuation, swap math, arbitrary routing/calldata, user approvals, hooks/callbacks. | **Token & Share Accounting**, Access Control, Input Validation, Reentrancy. | Guardian: 34 DEX/AMM reports, median **42.5 findings**, **7.94 Critical/High per report**, and 82.4% of reports had at least one Critical/High. Router/aggregator attacks often exploit unvalidated external calls or lingering approvals. |
| **Yield vaults / aggregators / staking** | ERC-4626-style shares, donation/inflation, strategy accounting, reward/fee accrual, withdrawal and claim ordering. | **Token & Share Accounting**, Reentrancy, Access Control, Input Validation. | Guardian: 25 yield/vault reports, median **34 findings** and 6.08 Critical/High per report; 80.0% had at least one Critical/High. Donation/inflation and withdrawal-order bugs remain recurring themes. |
| **Perps / derivatives / options** | Funding, margin, liquidation and PnL accounting; signed orders; price infrastructure; signer approvals. | Token & Share Accounting, Access Control, Input Validation, Reentrancy. | Guardian: 92 perpetuals reports, median 24 findings, 4.76 Critical/High per report. In Guardian's 2026 DeFi ≥$10M cohort, 3 perp incidents accounted for **$329.14M**. |
| **Bridges / cross-chain** | Message/proof validation, verifier/signer sets, mint/burn custody accounting, high value locked per deployment. | **Input Validation**, Access Control, Token & Share Accounting. | arXiv: 4 bridge exploits in 218 incidents cost **$593M (7.6% of losses)** — the highest mean per incident in its bridge bucket (~$148M). Guardian's 2026 DeFi ≥$10M cohort has **6 bridge/cross-chain incidents for $364.76M**. |
| **Stablecoins / token issuers / treasuries** | Mint/burn authority, owner/admin keys, upgradeability, reserve backing, signatures. | Access Control, Token & Share Accounting (unbacked mint), Input Validation. | Guardian's 2026 DeFi ≥$10M cohort: 1 stablecoin-issuance incident for $24.5M. Guarding mint/admin keys matters more than finding-count density: most stablecoin audit reports are deployment/configuration work. |

### Corpus cross-check (descriptive only)

The 453-case corpus is **filtered to these four vulnerability classes**, so its class
shares are not prevalence estimates. Of 453 cases, **239** match a current DefiLlama
protocol category by protocol ID or lowercase name; the other 214 are older, renamed,
deprecated, or otherwise unmatched. Among the 239 matched cases:

| Product group | Matched | Access Control | Token & Share Accounting | Reentrancy | Input Validation |
|---|---:|---:|---:|---:|---:|
| Lending / CDP / stablecoin | 65 | 17 | 29 | 13 | 6 |
| DEX / AMM / aggregator | 58 | 22 | 22 | 7 | 7 |
| Yield vaults / aggregators | 55 | 20 | 15 | 13 | 7 |
| Other services / infrastructure | 31 | 21 | 2 | 0 | 8 |
| Derivatives / options | 16 | 5 | 5 | 2 | 4 |
| Bridge / cross-chain | 10 | 3 | 3 | 0 | 4 |
| Liquid staking / restaking | 4 | 3 | 1 | 0 | 0 |
| **Total** | **239** | **91** | **77** | **35** | **36** |

Concentration within the matched cases:

- **Token & Share Accounting:** 66 of 77 matched cases (85.7%) are in lending/CDP,
  DEX/AMM, or yield vaults.
- **Reentrancy:** 33 of 35 (94.3%) are in lending/CDP, yield vaults, or DEX/AMM.
- **Access Control:** spread across every group — DEX/AMM 22, yield 20, lending 17, and
  other services/infrastructure 21 — consistent with access control being horizontal.
- **Input Validation:** broad, with 4 of 10 matched bridge cases and 8 of 31 other
  services/infrastructure cases, plus vaults, DEX/AMM, derivatives, and lending.

Treat these counts as a descriptive cross-check, not a base rate: matching is incomplete
and the corpus excludes every other vulnerability class (oracle manipulation, frontend
compromise, many key compromises, etc.).

## 3. Audit-prioritization implications

1. **Start with lending, DEX/AMM, and yield vaults** for combined incident frequency,
   finding density, and coverage of all four classes. Check share/LP/exchange-rate
   accounting, withdrawal/redeem ordering, callback exposure, and privileged setters first.
2. **Give bridges, perps, and stablecoin/treasury systems extra weight on access control
   and input validation** — signer/verifier assumptions, message/proof binding, signed
   orders, mint/burn authority, and upgrade permissions. Fewer incidents, larger tails.
3. **Treat access control as horizontal** across any deployed contract holding funds,
   approvals, mint rights, or upgrade rights — including routers, adapters, keepers,
   multisigs, and off-chain signer infrastructure.
4. **Watch old and forked deployments.** Year-old live code is still hit; retired
   contracts and lingering approvals remain targets. Both Immunefi's 2026 lending data and
   Guardian's 2026 annual review flag old/legacy deployments.
5. **Do not equate common audit findings with likely exploitability.** Reported losses are
   extremely concentrated (the 8 largest incidents account for 50.6% of cumulative losses
   in the arXiv dataset), and human/operational failures outside normal code scope dominate
   the largest incidents. For the playbook's scope, still prioritize code-visible
   authorization, validation, accounting, and reentrancy paths — that is where a source
   audit can change the outcome.

## 4. Scope caveats

- **Taxonomies differ.** “Access Control” in a source-code audit (missing modifier, role
  check, initialization) is narrower than an incident bucket that includes stolen keys,
  phishing, and infrastructure compromise. Guardian's 2026 DeFi ≥$10M cohort attributes 10
  of 17 incidents and $768.9M (about 78% of reported cohort value) to keys, signer approvals,
  or off-chain infrastructure, including external keys.
- **Token & Share Accounting has no standard label.** It spans logic, arithmetic, decimal,
  rounding, mint/burn, and reward-accounting categories; “Logical Error” also includes many
  non-accounting bugs.
- **Handling of Input Validation is inconsistent.** Audit datasets report it directly;
  incident databases often label the resulting exploit as authorization, logic, bridge, or
  signature/replay.
- **Different windows and targets.** arXiv: 23,818 findings from 22 firms plus 218
  rekt.news incidents, 2022–Q1 2026. Guardian audits: 360 reports / 10,279 findings,
  March 2022–November 2026. Guardian 2026 DeFi vertical snapshot: 289 deduplicated DeFi
  entries / ~$1.29B reported across all sizes, with 17 entries ≥$10M totaling $984.07M
  (dated through 2026-12-07). Immunefi 2026 lending: at least 33 protocols through
  November 2. OWASP 2026 Top 10: 122 deduplicated 2025 smart-contract incidents.
- **Per-protocol probability is not observed here.** The datasets count findings,
  incidents, or losses — not the number of protocols exposed to each class. Do not read a
  share of findings as “probability this protocol is vulnerable.”

## 5. Sources

- [The Audit Gap in Blockchain Security](https://arxiv.org/html/2606.15465v1) — 23,818
  audit findings from 22 firms and 218 exploit incidents (2022–Q1 2026).
- [Guardian: Smart Contract Audit Statistics 2026](https://guardian.security/blog/state-of-smart-contract-audits-2026)
  — 360 public reports / 10,279 findings (March 2022–November 2026), category and sector breakdowns.
- [Guardian: 2026 DeFi Hacks by Product and Root Cause](https://guardian.security/blog/defi-hacks-2026-by-vertical)
  — 2026 DeFi protocol filter, 17 entries ≥$10M totaling $984.07M.
- [Guardian: Crypto Hacks 2026 — The Annual Report](https://guardian.security/blog/crypto-hacks-2026)
  — all-crypto annual review; code bugs vs. keys/infrastructure split by incident size.
- [Guardian: Critical Bugs by Protocol Type](https://guardian.security/blog/critical-bugs-by-protocol-type)
  — sector-level audit finding density.
- [OWASP Smart Contract Top 10 — 2026](https://scs.owasp.org/sctop10/)
  — 2026 ranking of smart-contract vulnerability categories.
- [Immunefi: 2026 Lending Hacks](https://immunefi.com/blog/research/2026-lending-hacks/)
  — 33 lending/CDP protocols, $192M, median loss, protocol age.
- [Immunefi: The Ecosystem Vulnerability Scoreboard](https://immunefi.com/blog/research/the-ecosystem-vulnerability-scoreboard-6-years-of-defi-loss-data/)
  — 2020–2025 loss trends; 2025 protocol-logic share and flash-loan decline.
- [Hacken: Q1 2026 Security Report](https://hacken.io/insights/q1-2026-security-report/)
  — quarterly smart-contract, access-control, and reentrancy breakdown.
- [De.Fi: Q3 2025 Rekt Report](https://de.fi/blog/defi-rekt-report-q3-2025-434m-lost-across-40-exploits)
  — quarterly incident split across access control, phishing, logic, oracle, and flash loans.
- [Cointelegraph / Hacken: 2025 H1 losses and access control](https://cointelegraph.com/news/crypto-losses-hit-3-1b-in-2025-as-access-control-fails)
  — H1 2025 loss share attributed to access-control issues.
