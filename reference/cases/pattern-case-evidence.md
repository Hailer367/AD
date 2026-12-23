# Pattern Case Evidence (Reference Only)

> **Not part of the blind audit package.** The blind playbook (`../blind/AGENTS.md` +
> `../blind/patterns/`) deliberately contains no historical incident names, case IDs,
> transaction hashes, or named loss figures. This appendix preserves the original
> pattern-by-pattern evidence for evaluator/reference use; it must not be copied into a
> blind workspace.

Each table lists the **primary-tag** cases for a pattern, with the case's
mechanism note and direct flash-loan evidence. Cases that carry the pattern as a
cross-tag appear in [`index.md`](index.md) and `data/code_cases_tagged.json`. Full
incident descriptions, dates, chains, and loss figures are in `data/code_cases_tagged.json`;
a curated, locally runnable subset is in `benchmark/manifest.json` and
[`deep-dives.md`](deep-dives.md).

## AC01 — Privileged Function Missing Authorization

Card: [`AC01-privileged-function-missing-auth.md`](../../blind/patterns/AC01-privileged-function-missing-auth.md) · primary cases: 74 · direct flash-loan evidence: 13

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C014 | 2020-07-01 | Vether | Access Control | An attacker paid a 128 Vether exclusion fee and exploited an access control flaw in the V3 contract to gain control of all remaining Vether. They claimed 900,000 Vether and liquidated… | unconfirmed |
| C022 | 2020-11-30 | SushiSwap | Access Control | SushiMaker malicious-pool fee capture attack where an attacker created a malicious pool and redirected SushiSwap fees to it. The attacker captured approximately 15,000 USD in… | unconfirmed |
| C030 | 2021-04-12 | PancakeSwap | Access Control | An insider with admin lottery access exploited a predictable block-hash-based RNG by orchestrating multiple transactions in the same block with varied gas prices. This allowed… | unconfirmed |
| C043 | 2021-06-19 | Visor Finance | Access Control | An attacker compromised a single admin account managing Hypervisor emergency withdraw functions, enabling extraction of 504,845 USD from unpositioned assets awaiting LP placement. The… | unconfirmed |
| C045 | 2021-06-24 | SharedStake | Access Control | An insider with access to a disclosed timelock vulnerability exploited it to bypass vesting contract protections and withdraw 500K SGT governance tokens. The vulnerability had been… | unconfirmed |
| C052 | 2021-08-10 | Poly Network | Access Control | Poly Network was exploited for $611M on August 10, 2021 across Ethereum ($273M), BSC ($253M) and Polygon ($85M) via an access control and cryptography vulnerability in cross-chain… | unconfirmed |
| C056 | 2021-08-13 | NEKO | Access Control | Neko Network's MainPool smart contract was exploited via an improper access control vulnerability. The attacker exploited a mismatch between the account being mortgaged for a loan… | unconfirmed |
| C060 | 2021-08-19 | Solend | Access Control | at 12:40 GMT, Solend's UpdateReserveConfig() admin function was exploited when an attacker bypassed authorization checks by invoking the function with the admin's public key without… | unconfirmed |
| C066 | 2021-10-08 | Mirror | Access Control | Mirror Protocol was exploited from October 8, 2021 through May 17, 2022 (discovered) via duplicate ID vulnerability in collateral unlock logic, allowing excessive unlocks without… | unconfirmed |
| C086 | 2022-03-09 | Pirate X | Access Control | Pirate X gaming platform staking wallet was compromised. An attacker sold 9.6M PXP tokens from the protocol, profiting approximately 212 BNB. The team acknowledged bypassing security… | unconfirmed |
| C090 | 2022-03-20 | Umbrella Network | Access Control | Umbrella Network's Polar Stream staking contracts on Ethereum and BSC suffered an unchecked underflow in the withdrawal function. The attacker drained LP tokens and used them to… | unconfirmed |
| C092 | 2022-03-21 | One Ring Finance | Access Control | One Ring Finance was exploited via flash loan price manipulation when the protocol's LP token price calculation lacked time-weighted averaging. The attacker pre-positioned assets… | explicit |
| C098 | 2022-04-15 | Rikkei Finance | Access Control | Rikkei Finance lending protocol lacked permission controls in the setOracleDate function, allowing an attacker to manipulate oracle prices. With only 0.0001 BNB as collateral, the… | unconfirmed |
| C102 | 2022-05-18 | Feminist Metaverse | Access Control | Attackers exploited the FM token's skim() mechanism via flashloan, redirecting 75.15M FM tokens to SakeSwapPair and then to their own address for sale. 1838 BNB (~$540K) was extracted… | explicit |
| C103 | 2022-05-24 | HackDao | Access Control | Attackers exploited HackDao's token fee mechanism and skim() function via flashloan, borrowing and liquidating themselves repeatedly without repaying. The contract's flawed accounting… | explicit |
| C104 | 2022-05-30 | Mirror | Access Control | Mirror Protocol was exploited starting October 8, 2021, via inadequate access control on collateral unlock functions, allowing attackers to withdraw ~$90M over 7 months before… | unconfirmed |
| C109 | 2022-07-02 | Crema Finance | Access Control | Crema Finance's Solana protocol was exploited when an attacker bypassed owner verification on tick accounts used for fee calculations. The attacker created a fraudulent tick account… | explicit |
| C112 | 2022-08-01 | Reaper Farm | Access Control | ReaperVaultV2 contract's withdraw function failed to validate vault share ownership. Attackers exploited this access control flaw to destroy other users' vault shares and withdraw… | unconfirmed |
| C114 | 2022-09-02 | ShadowFi | Access Control | ShadowFi's SDF token contract had flaws allowing unauthorized token burning. Attackers exploited the access control vulnerability in a two-phase attack to burn all SDF tokens in the… | unconfirmed |
| C115 | 2022-09-05 | DAO Swap | Access Control | DaoSwap's reward system had a flaw allowing users to set themselves as their own inviter. Attackers exploited this access control vulnerability to gain unauthorized mining rewards by… | unconfirmed |
| C118 | 2022-10-11 | TempleDAO | Access Control | TempleDAO's staking contract lacked access control on the migrateStake function. An attacker exploited this vulnerability to withdraw 321,154 xLP tokens from the staking contract and… | unconfirmed |
| C120 | 2022-10-25 | ULME | Access Control | ULME on BSC was exploited via a parameter validation flaw that lacked access control, allowing an attacker to use a flashloan, iterate through authorized spenders, drain their BUSD… | explicit |
| C130 | 2022-12-02 | Ankr | Access Control | a former Ankr employee exploited an access control flaw in the aBNBc staking token contract, minting 10 trillion tokens and converting ~$5M to USDC. Binance froze $3M; Ankr reimbursed… | unconfirmed |
| C132 | 2022-12-14 | FPR | Access Control | FPR protocol on BSC suffered an access control vulnerability allowing unauthorized calls to privileged functions. The exploit drained $29K in protocol assets through improper… | unconfirmed |
| C134 | 2022-12-26 | Amun | Access Control | An attacker gained control of Amun's unprotected rebalance manager, rebalanced PECO and DFI indices into a worthless token it controlled, and minted roughly 80 billion tokens to dump… | unconfirmed |
| C157 | 2023-04-10 | Terraport | Access Control | Terraport, a Terra Classic DeFi platform, was drained of liquidity barely 10 days after launch through an access control vulnerability. An attacker with excessive permissions… | unconfirmed |
| C162 | 2023-05-06 | Melo | Access Control | The Melo protocol on BSC was exploited via an access control vulnerability. An attacker gained unauthorized access to critical protocol functions, draining approximately $90,000 from… | unconfirmed |
| C163 | 2023-05-10 | SNK (Snooker) | Access Control | The SNK token on BSC suffered an exploit of its referral reward mechanism. The attacker exploited the bindParent function of the SNKMiner contract to establish relationships between… | unconfirmed |
| C174 | 2023-06-30 | Biswap | Access Control | Biswap's V3 Migrator contract lacked proper access control and parameter validation when migrating liquidity from V2 to V3. An attacker exploited this to call the migrator contract and… | unconfirmed |
| C176 | 2023-07-08 | CIVNFT | Access Control | CIVNFT smart contract shipped fund-transfer functions with zero access control. An attacker exploited this to initiate callback functions that transferred CIV and USDT funds to Uniswap… | unconfirmed |
| C180 | 2023-07-18 | BNO | Access Control | BNO's emergencyWithdraw function on BNB Chain lacked access controls and didn't check for NFT rights records. An attacker exploited this to deposit both NFT and ERC20 tokens, then… | unconfirmed |
| C184 | 2023-07-25 | MetaLabz | Access Control | MetaLabz token locker contract had an unprotected emergencyWithdraw() function that bypassed NFT stake records and reward calculations. Users could deposit both NFTs and ERC20 tokens… | unconfirmed |
| C186 | 2023-07-31 | GYM Network | Access Control | GYM Network's _autoDeposit function had no transfer check, allowing users to call deposit() and create_deposit_record() without actually transferring tokens. An attacker repeatedly… | unconfirmed |
| C187 | 2023-08-01 | LeetSwap | Access Control | LeetSwap on Base lost ~$624K (~342 ETH) on August 1, 2023 when an attacker exploited the _transferFeesSupportingTaxTokens function lacking access controls to move LP fees and… | unconfirmed |
| C191 | 2023-09-02 | DAppSocial | Access Control | DAppSocial's lockTokens() function lacked validation that tokens were actually transferred, allowing an attacker to call deposit and create_deposit_record without sending funds. The… | unconfirmed |
| C200 | 2023-11-06 | TrustPad | Access Control | TrustPad's receiveUpPool() function on BNB Chain failed to verify msg.sender, allowing an attacker to repeatedly call the function and harvest pending rewards by manipulating lock… | unconfirmed |
| C201 | 2023-11-07 | Curve Finance MEV Bot | Access Control | An MEV arbitrage bot on Ethereum was exploited when an attacker discovered a vulnerability allowing unauthorized calls to a function that traded wBTC for wETH. Using a flash loan to… | explicit |
| C214 | 2024-01-16 | Hector Network | Access Control | Hector Network's compensation contract for token holders was exploited when a malicious account deposited only 0.0001 HEC and then transferred $2.7M worth of assets to itself. The… | unconfirmed |
| C217 | 2024-01-27 | Citadel.one | Access Control | Citadel.one, a portfolio management dApp on Arbitrum, suffered an access control vulnerability that allowed unauthorized extraction of wrapped Ethereum (WETH) and USD Coin (USDC). The… | unconfirmed |
| C225 | 2024-02-22 | Swarm Markets | Access Control | A vulnerability in Swarm Markets' xTokenWrapper contract allowed unauthorized access to withdraw assets. While a MEV bot intercepted most of the attacker's attempts, the first hacker… | unconfirmed |
| C228 | 2024-03-06 | ALP | Access Control | ALP contract vulnerability where a function intended to be internal was left public, allowing unauthorized calls. Documented in DeFiHackLabs vulnerability database; amount not… | unconfirmed |
| C234 | 2024-03-29 | ETHFIN | Access Control | ETHFIN smart contract exploited via an access control vulnerability allowing unauthorized calls to privileged functions. | unconfirmed |
| C240 | 2024-04-24 | XBridge | Access Control | XBridge cross-chain bridge built by SaitaChain was exploited on April 24, 2024 on Ethereum and BNB Chain when unprotected listToken and withdrawTokens functions allowed attacker to… | unconfirmed |
| C245 | 2024-05-14 | Predy Finance | Access Control | Predy Finance's PredyPool contract lacked adequate access control in the take() function, allowing attackers to manipulate the liabilities array and drain liquidity from existing… | explicit |
| C248 | 2024-05-28 | Orion Protocol | Access Control | Orion Protocol was exploited via inadequate access control in the PredyPool contract's trade() function. Attackers manipulated the liabilities array and drained liquidity from trading… | explicit |
| C259 | 2024-07-26 | Solrise Finance | Access Control | the Casper blockchain was exploited via a privilege escalation vulnerability that allowed contract installers to bypass access rights checks on urefs. Attackers gained unauthorized… | unconfirmed |
| C263 | 2024-08-13 | Vowcurrency | Access Control | Vowcurrency Protocol on Ethereum was exploited for approximately $1.2M when the usdRateSetter address changed the VOW/vUSD exchange rate from 1 to 100 without atomic validation. In the… | unconfirmed |
| C274 | 2024-11-07 | CoW | Access Control | CoW Protocol on Ethereum was exploited through an access control vulnerability, resulting in approximately $59K in losses. | unconfirmed |
| C275 | 2024-11-09 | X319 | Access Control | the X319 contract on BNB Chain was exploited through an access control vulnerability, resulting in approximately $12.9K in losses. | unconfirmed |
| C280 | 2024-11-23 | AK1111 | Access Control | the AK1111 contract on BNB Chain was exploited through an access control vulnerability that allowed unauthorized fund extraction of approximately $31.5K. | unconfirmed |
| C284 | 2024-12-16 | BTC24H | Access Control | BTC24H Lock contract on Polygon was exploited in December 2024 for $85,700. The claim function failed to verify if msg.sender was an eligible claimant, allowing anyone to claim BTC24H… | unconfirmed |
| C295 | 2025-03-18 | four.meme | Access Control | Four.Meme's launch feature improperly restricted token transfers before public listing. An attacker used a low-level function to bypass MODE_TRANSFER_RESTRICTED, creating unauthorized… | unconfirmed |
| C301 | 2025-04-04 | AIRWA | Access Control | AIRWA token exploited on Binance Smart Chain through improper access control vulnerability. Lack of proper permission checks allowed unauthorized fund extraction from the protocol. | unconfirmed |
| C302 | 2025-04-16 | R0AR | Access Control | R0ARStaking contract contained a backdoor embedded by an external developer during deployment. The backdoor directly modified storage slots to set a falsified balance for the… | unconfirmed |
| C303 | 2025-04-22 | Bitcoin Mission | Access Control | Bitcoin Mission lost ~$1.3M in wrapped BTC in April 2025 when a privileged wrapped BTC handling function lacked access-control checks, allowing an unauthorized caller to move the… | unconfirmed |
| C305 | 2025-05-09 | LND | Access Control | LND, a Sonic-based Aave fork, lost $1.18M in May 2025 when a developer with unilateral deployment control introduced a malicious access-control modification that reached production… | unconfirmed |
| C309 | 2025-05-28 | Cork V1 | Access Control | Cork Protocol suffered a $12 million exploit when an attacker created fraudulent market structures with an unprotected beforeSwap hook lacking authorization checks. Missing input… | unconfirmed |
| C311 | 2025-06-06 | ForceBridge | Access Control | Force Bridge (Nervos Network) was exploited via missing access controls on privileged functions. Attackers drained $3.9M across ETH and BSC (539 ETH, 898,300 USDC, 257,800 USDT, 0.79… | unconfirmed |
| C318 | 2025-07-09 | Texture | Access Control | Texture's Solana lending protocol lost $2.2M to a vault access control vulnerability. Attacker returned $1.98M after being offered a 10% bounty. | unconfirmed |
| C321 | 2025-07-28 | SuperRare | Access Control | SuperRare RareStakingV1 contract was exploited for ~$730K (11.9M RARE) via broken access control in updateMerkleRoot(). Attacker submitted malicious Merkle roots for fraudulent token… | unconfirmed |
| C326 | 2025-09-08 | Nemo Yield Trading | Access Control | Nemo on Sui was drained of ~$2.59M when unaudited code left an internal flash-loan function publicly callable and a query function able to mutate state, enabling the attacker to drain… | explicit |
| C330 | 2025-10-04 | Abracadabra Spell | Access Control | Abracadabra Money on Ethereum suffered a critical exploit of the cook() multi-action function where improper state handling allowed attackers to bypass solvency checks: Action 5 set… | unconfirmed |
| C341 | 2025-12-28 | MSCST | Access Control | an attacker exploited missing access control in MSCST's releaseReward() function, flash loaning 46.8M GPC tokens to inflate GPC/WBNB price on PancakeSwap and extract ~$130K in BNB… | explicit |
| C349 | 2026-02-28 | Wise Lending V2 | Access Control | Wise Lending V2 suffered a flashloan exploit on Arbitrum and Ethereum with significant losses. The exact attack vector remains unclear from available public sources. | explicit |
| C358 | 2026-03-16 | CheckoutPool | Access Control | Fun.xyz's legacy CheckoutPool contract on Polygon exposed a bridge() function without access control or recipient binding, allowing attackers to redirect execution into trusted… | unconfirmed |
| C362 | 2026-04-04 | BSC TMM/USDT | Access Control | attacker used flashloans to burn ~850M TMM tokens, reducing the TMM reserve to 1 token in the TMM/USDT pool. This price distortion allowed swapping for 272M USDT, netting $1.665M… | explicit |
| C365 | 2026-04-12 | SubQuery Network | Access Control | SubQuery Network Settings contract on Base was exploited on April 12, 2026 due to missing owner guard on functions, allowing attacker to drain 382.4M SQT from pooled staking, 272… | unconfirmed |
| C373 | 2026-04-28 | YieldCore-3rd-deal | Access Control | YieldCore's RWAVault overrode ERC4626 withdraw() and redeem() functions but removed the standard authorization check when msg.sender ≠ owner. Any caller could specify an arbitrary… | unconfirmed |
| C378 | 2026-05-11 | Huma | Access Control | Huma Finance's deprecated V1 BaseCreditPool contracts on Polygon were exploited via a credit-lifecycle logic error combined with unrestricted access control. An attacker created… | unconfirmed |
| C382 | 2026-05-13 | Transit Finance | Access Control | Transit Finance on Tron was exploited for $1.88M via deprecated contract officially discontinued in 2022 but left active on-chain. Attacker exploited historical vulnerabilities to… | unconfirmed |
| C401 | 2026-07-26 | ChainConnect | Access Control | ChainConnect's EVM integration was compromised through unauthorized access, allowing attackers to drain ~$650,000 in tokens from bridge contracts on Ethereum, BNB Chain, Avalanche… | unconfirmed |
| C402 | 2026-07-26 | WEMIX.FI Lend | Access Control | an attacker obtained administrative control of the WEMIX$ stablecoin contract and minted 5.23M counterfeit WEMIX$ tokens. These were swapped for real WEMIX and USDC.e and dispersed… | unconfirmed |
| C424 | 2026-10-06 | MakerDAO ETH-A Liquidation Keeper Bot | Access Control | A dormant third-party MakerDAO ETH-A liquidation keeper had an unprotected drain routine that lacked ds-auth authorization. Any caller could invoke the function and provide the… | PoC code |
| C433 | 2026-10-31 | Troves | Access Control | On October 31, an attacker exploited permissions retained by a legacy rebalancing contract after it had been replaced, resulting in approximately 8.6 BTC in losses from Troves'… | unconfirmed |

## AC02 — Initialization / Reinitialization

Card: [`AC02-initialization-reinitialization.md`](../../blind/patterns/AC02-initialization-reinitialization.md) · primary cases: 15 · direct flash-loan evidence: 0

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C002 | 2017-11-09 | Parity Multisig | Access Control | a user called 'devops199' accidentally exploited a vulnerability in Parity's multi-sig wallet library contract by calling initWallet then kill(), permanently disabling over 500… | unconfirmed |
| C027 | 2021-03-09 | DODO AMM | Access Control | DODO's V2 Crowdpooling contract left init() callable after funding, allowing an attacker to reconfigure pools with worthless tokens and drain the real reserves. Around $3.8M was taken… | unconfirmed |
| C033 | 2021-05-05 | ValueDefi | Access Control | ValueDefi's vSwap pool on BSC was exploited via reinitialization vulnerability in access control. Attacker re-initialized pool, set themselves as operator, called… | unconfirmed |
| C053 | 2021-08-10 | Punk Protocol | Access Control | Punk Protocol was exploited for $8.95M when attacker used delegatecall to rerun unguarded Initialize function, changing forge address to gain withdrawal control. White-hat frontran and… | unconfirmed |
| C054 | 2021-08-12 | DAO Maker Vesting | Access Control | DAO Maker's vesting system was exploited when the init() function lacked access control, allowing an attacker to reset parameters on 4 token contracts (DERC, CPD, CAPS, SHO) and drain… | unconfirmed |
| C063 | 2021-09-04 | DAO Maker Vesting | Access Control | DAO Maker's vesting contracts were exploited via an unauthenticated init() function allowing contract reset and ownership claim. The attacker used emergencyExit() to extract ~$4M from… | unconfirmed |
| C106 | 2022-06-05 | Wintermute | Access Control | Wintermute lost 20 million Optimism governance tokens when an Ethereum L1 multisig address was provided for L2 deposit but had not been pre-deployed on Optimism. An attacker deployed… | unconfirmed |
| C244 | 2024-05-06 | Perpy | Access Control | Perpy Finance's staking contract proxy was not properly initialized, allowing attackers to invoke initialization functions and gain control. The attacker updated the contract and… | unconfirmed |
| C262 | 2024-08-06 | Ronin Bridge | Access Control | Ronin Bridge was exploited for $12M (4K ETH + 2M USDC) due to an incomplete contract upgrade. The bridge manager was upgraded to v4, but the v3 initialization function, which set… | unconfirmed |
| C268 | 2024-09-16 | WXETA | Access Control | an attacker reinitialized the WXETA contract through its unguarded initialize function, granted themselves minting permissions, and drained USDT/WXETA liquidity pools for $110,000. | unconfirmed |
| C319 | 2025-07-10 | Kinto Bridge | Access Control | Kinto K token contract on Arbitrum was exploited on July 10, 2025 via hidden/uninitialized proxy implementation slot (CPIMP-class vulnerability), allowing attacker to mint ~110K… | unconfirmed |
| C340 | 2025-12-18 | Rari Capital | Access Control | Rari Capital Fuse lending pools (dormant after prior $80M+ hacks) were exploited for $2M via unprotected proxy upgrade vulnerability. Attacker hijacked implementation contract to gain… | unconfirmed |
| C377 | 2026-05-10 | Renegade | Access Control | Renegade V1 on Arbitrum was exploited for $209K via unprotected initializer function and proxy version counter desynchronization. Attacker injected malicious logic via delegatecall to… | unconfirmed |
| C421 | 2026-09-16 | Startale | Access Control | Attacker exploited Startale ERC-7579 smart-account initialization logic to take control of pre-funded counterfactual accounts as they were deployed. The initializeAccount(bytes)… | unconfirmed |
| C448 | 2026-12-18 | Auric Network | Access Control | Auric Network's AUSC token contract on Ethereum was exploited through an initialization vulnerability. The attacker repeatedly triggered rebases until the token's scaling factor… | unconfirmed |

## AC03 — Unvalidated / Arbitrary External Call

Card: [`AC03-unvalidated-external-call.md`](../../blind/patterns/AC03-unvalidated-external-call.md) · primary cases: 34 · direct flash-loan evidence: 3

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C035 | 2021-05-08 | Rari Capital | Access Control | attacker exploited Rari's ibETH integration; using dYdX flashloan and ibETH.work's arbitrary call capability, attacker artificially inflated ibETH.totalETH() to withdraw more ETH than… | explicit |
| C094 | 2022-03-26 | Auctus | Access Control | Auctus options protocol had a beta contract allowing arbitrary low-level calls with controlled calldata. An attacker exploited this to drain approved user funds from wallets, targeting… | unconfirmed |
| C096 | 2022-03-30 | BasketDAO | Access Control | BasketDAO's BMIZapper contract lacked input validation in the _primitiveToBMI function, allowing arbitrary external calls. The attacker passed a malicious address to drain all approved… | unconfirmed |
| C126 | 2022-11-09 | Brahma Finance | Access Control | Brahma Finance's TopGear vault on Ethereum was exploited via an arbitrary external call vulnerability in the Zapper contract, where the swapTarget parameter was not validated, allowing… | unconfirmed |
| C133 | 2022-12-25 | Rubic | Access Control | Rubic lost $1.4M on December 25, 2022 when USDC was mistakenly added to the router whitelist and routerCallNative lacked input validation. Attacker exploited user pre-approvals to… | unconfirmed |
| C140 | 2023-02-07 | CoWSwap | Access Control | CoW Swap was exploited through a vulnerability in the SwapGuard contract which permitted arbitrary external calls. The attacker forced the GPv2Settlement contract to approve a… | unconfirmed |
| C144 | 2023-02-20 | Dexible V2 | Access Control | Dexible V2's selfSwap function lacked router validation, allowing attacker to call token contracts with transferFrom targeting accounts with Dexible approvals, draining $2.047M from 17… | unconfirmed |
| C145 | 2023-02-20 | Hope Finance | Access Control | Hope Finance (Arbitrum stablecoin protocol) was exploited by an insider who modified the TradingHelper contract to redirect GenesisRewardPool funds to an attacker address. ~$2M was… | unconfirmed |
| C146 | 2023-02-20 | Revert Finance | Access Control | Revert Finance's V3Utils contract was exploited through an access control vulnerability allowing arbitrary code execution. Attackers transferred approved user funds by executing… | unconfirmed |
| C189 | 2023-08-18 | Exactly | Access Control | Exactly Protocol's DebtManager on Optimism was exploited on August 18, 2023 when unvalidated market address parameter allowed attacker to bypass permit checks and reenter… | unconfirmed |
| C196 | 2023-10-23 | Maestro | Access Control | A vulnerability in the Maestro Router 2 contract behind a Telegram trading bot allowed attackers to execute arbitrary external calls, pulling tokens from user wallets that had granted… | unconfirmed |
| C207 | 2023-12-17 | Flooring Protocol | Access Control | Flooring Protocol's contract upgrade introduced a vulnerability in its multicall mechanism that lacked proper context isolation. Attackers exploited this to call transferFrom on user… | unconfirmed |
| C215 | 2024-01-17 | BasketDAO | Access Control | BasketDAO was exploited via a flaw in its smart contract that allowed arbitrary low-level external calls in the approval process. The vulnerability enabled attackers to drain approved… | unconfirmed |
| C229 | 2024-03-08 | Unizen | Access Control | the Unizen DeFi aggregator on Ethereum was exploited for $2.1M (primarily USDT and DAI) via an external call vulnerability introduced in a contract upgrade. The CEO reimbursed affected… | unconfirmed |
| C236 | 2024-04-15 | Chainge Finance | Access Control | ChaingeFinance on BSC was exploited via arbitrary external call in the swap function. Both the target contract and callData parameters were controllable, allowing attackers to execute… | unconfirmed |
| C238 | 2024-04-20 | Rico | Access Control | the Rico protocol on Arbitrum was exploited via an arbitrary external call vulnerability. An attacker was able to execute unauthorized calls within the vulnerable contract, extracting… | unconfirmed |
| C249 | 2024-05-31 | MixedSwapRouter | Access Control | MixedSwapRouter on Arbitrum was exploited through an arbitrary external call vulnerability that allowed unauthorized token transfers from the protocol. | unconfirmed |
| C254 | 2024-07-12 | Dough Finance | Access Control | Dough Finance on Ethereum was exploited for approximately $1.96 million via unvalidated call data in the ConnectorDeleverageParaswap contract, where attackers combined a flashloan with… | explicit |
| C258 | 2024-07-24 | Spectra Finance | Access Control | Spectra Protocol's router contract was exploited for approximately $73,000 via an arbitrary call vulnerability in the execute function. The attacker crafted inputData to manipulate… | unconfirmed |
| C264 | 2024-08-28 | Aave | Access Control | the ParaSwapRepayAdapter peripheral contract of Aave was exploited for approximately $56,000. The _buyOnParaSwap function had excessive token allowances that weren't properly adjusted… | unconfirmed |
| C294 | 2025-03-07 | 1inch Swap | Access Control | 1inch disclosed a $5M exploit in Fusion v1 resolver contracts when a buffer overflow in _settleOrder() allowed an attacker to trigger integer underflow and hijack control flow to… | unconfirmed |
| C328 | 2025-09-27 | Hyperdrive HL Lending | Access Control | Hyperdrive (lending protocol on Hyperliquid L1) lost approximately $782,000 to an exploit where attackers exploited an arbitrary router call vulnerability, making repeated withdrawals… | unconfirmed |
| C343 | 2026-01-06 | IPOR Fusion | Access Control | Fusion PlasmaVault on Arbitrum was exploited via EIP-7702 delegation; missing instantWithdraw validation allowed malicious fuse contracts to execute arbitrary code and drain 336,580… | unconfirmed |
| C367 | 2026-04-19 | Custom sAVAX Rebalancer | Access Control | a custom rebalancer contract on Avalanche was exploited via an arbitrary external call vulnerability. The attacker abused a public function that executed unchecked external calls while… | unconfirmed |
| C375 | 2026-05-04 | SquidRouterModule | Access Control | SquidRouterModule, a third-party Gnosis Safe module for Squid Router, was exploited via a verification error in executeSameChainActions(). The function accepted a publicly available… | unconfirmed |
| C381 | 2026-05-13 | ShapeShift FOX Colony | Access Control | An attacker exploited the EtherRouterCreate3 contract's meta-transaction mechanism by abusing the arbitrary self-call capability combined with DSAuth's automatic authorization logic… | unconfirmed |
| C403 | 2026-07-28 | Crypto DAO | Access Control | an unprotected exec() function in Crypto DAO's vault on BNB Chain allowed any caller to execute transfers, draining $8.2M USDT. | unconfirmed |
| C405 | 2026-08-05 | Unistreets | Access Control | Unistreets on Ethereum was exploited via an arbitrary external call vulnerability, resulting in a loss of approximately $17,750. The exploiter address and transaction were identified… | unconfirmed |
| C414 | 2026-08-31 | Aquifer | Access Control | Aquifer allowed the caller to supply the input-side token program used during swaps instead of pinning it to the canonical SPL Token Program. The attacker supplied a malicious program… | unconfirmed |
| C418 | 2026-09-11 | ether.fi Liquid | Access Control | Veda’s AtomicQueue allowed the caller of solve() to supply an arbitrary solver address without authenticating that the address had consented to participate as the solver. The… | unconfirmed |
| C422 | 2026-10-01 | FlashLoopAdapter | Access Control | FlashLoopAdapter’s open()/close() authorization trusted any caller whose isModuleEnabled() response returned true, allowing an attacker-controlled fake Safe to pass the check. The… | PoC code |
| C436 | 2026-11-13 | Pennysia | Access Control | an attacker exploited an arbitrary external call vulnerability in Pennysia's Settlement contract on Ethereum, stealing approximately $5,131 from four users. The attacker deployed… | unconfirmed |
| C444 | 2026-12-05 | TokenWorks | Access Control | an attacker exploited an arbitrary external-call vulnerability in TokenWorks' NFTStrategy contracts. The buyTargetNFT() function allowed the attacker to direct strategy contracts to… | unconfirmed |
| C450 | 2026-12-18 | TokenWorks | Access Control | TokenWorks' FwogStrategy was exploited through the same arbitrary external call vulnerability in the buyTargetNFT() function used against its NFTStrategy contracts on December 5, 2026… | unconfirmed |

## AC04 — Token Approval / transferFrom Abuse

Card: [`AC04-approval-transferfrom-abuse.md`](../../blind/patterns/AC04-approval-transferfrom-abuse.md) · primary cases: 29 · direct flash-loan evidence: 4

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C012 | 2020-06-18 | Bancor V3 | Access Control | Bancor Network v0.6 smart contract lacked authentication on the 'from' address parameter, allowing anyone to use stored token approvals to steal user funds. The Bancor team conducted a… | unconfirmed |
| C069 | 2021-12-03 | Polygon | Access Control | White-hat hackers discovered a critical vulnerability in Polygon's PoS genesis contract MRC20 token where the transfer function lacked balance/allowance checks. This would have allowed… | unconfirmed |
| C081 | 2022-02-18 | Rigoblock | Access Control | RigoBlock's Dragos contracts lacked the onlyOwner modifier on the setMultipleAllowances function, allowing attackers to modify token allowances without authorization. An attacker… | unconfirmed |
| C091 | 2022-03-21 | LI.FI | Access Control | LI.FI's swap aggregator was exploited via unchecked external calls in the swap contract. The attacker drained $600,000 from 29 user wallets that had granted infinite token approvals. | unconfirmed |
| C148 | 2023-02-27 | LaunchZone | Access Control | LaunchZone on BSC suffered a $700,000 exploit via missing access control on the transferFrom() function in the Bscex SwapX contract. The attacker manipulated LZ token prices and… | unconfirmed |
| C149 | 2023-02-27 | swapX | Access Control | swapX on BSC was exploited through a lack of access control in the 0x4f1f05bc function. The attacker repeatedly called this function to manipulate DND token prices and drain… | unconfirmed |
| C159 | 2023-04-12 | MetaPoint | Access Control | MetaPoint was exploited through a public approval function that allowed attackers to transfer all user assets. The attacker created bulk contracts to invoke the unrestricted approve… | unconfirmed |
| C165 | 2023-06-02 | Hector Lending | Access Control | Hector Lending's cross-chain bridge on Fantom was exploited on June 2, 2023. An unlimited USDC approval on a beta bridge contract was exploited to drain ~650,000 USDC, after which the… | unconfirmed |
| C166 | 2023-06-10 | Atlantis Loans | Access Control | On June 7, attacker exploited weak governance controls to pass malicious proposal ID 52, gaining admin access to token proxy. Attacker modified ABep20Delegate with backdoor to extract… | unconfirmed |
| C170 | 2023-06-15 | Hashflow | Access Control | A vulnerable function in Hashflow's contract allowed attackers to trigger transferFrom() on approved user tokens. The attacker exploited an approve-related issue across five chains… | unconfirmed |
| C173 | 2023-06-19 | Ara Finance | Access Control | On June 18-19, 2023, an attacker exploited Ara Finance's unrestricted swap contract by flash-loaning 1.202 million USDT on BNB Chain. The contract lacked access control and held… | explicit |
| C177 | 2023-07-09 | CivFund | Access Control | CivFund had unrestricted token approvals that allowed an attacker to drain users' approved funds. The exploit abused callback functions to execute unauthorized fund transfers to… | unconfirmed |
| C198 | 2023-10-31 | Unibot | Access Control | Unibot's newly-deployed unverified router contract contained a call injection vulnerability allowing attackers to insert arbitrary transferFrom() calls and drain $640,000 in approved… | unconfirmed |
| C226 | 2024-02-28 | Seneca | Access Control | Seneca Protocol's Chamber contract was exploited on February 28, 2024 via improper token approval handling that allowed unauthorized transfers of ~1,900 ETH and 50,000 senUSD. The… | unconfirmed |
| C231 | 2024-03-20 | ParaSwap | Access Control | Augustus V6 contract vulnerability allowed attackers to drain approved user wallets. 386 wallets were exposed; approximately $300K was stolen, with 90% returned after the main… | unconfirmed |
| C256 | 2024-07-16 | LiFi Finance | Access Control | LI.FI protocol was exploited via insufficient input validation in GasZipFacet.sol, where the depositToGasZipERC20 function allowed user-controlled _swapData parameters to reach… | unconfirmed |
| C278 | 2024-11-20 | MainnetSettler | Access Control | the MainnetSettler contract was exploited through an approval vulnerability that allowed arbitrary calls. Users with Hold token approvals to MainnetSettler had their tokens drained… | unconfirmed |
| C282 | 2024-12-01 | Spectral Labs | Access Control | Spectral Labs' Syntax V2 was exploited for 14,793 SPEC (~$250K) via an unintended infinite ERC-20 approval in AgentToken.sol's tax-calculation path. The attacker used a flashloan and… | explicit |
| C287 | 2025-01-02 | MoonHacker | Access Control | MoonHacker Vault on Optimism was exploited when an attacker took a flashloan of USDC from Aave, passed a malicious contract as the mToken parameter in the executeOperation function… | explicit |
| C329 | 2025-09-28 | dTRINITY | Access Control | The dTRINITY swap adapter suffered a missing authorization check in its swapLiquidity() function. The attacker called the swap function using addresses of victims who had previously… | unconfirmed |
| C335 | 2025-12-02 | Goldfinch | Access Control | A flaw in Goldfinch's legacy collectInterestRepayment() function permitted transfers from any approved address without proper safeguards. An attacker deposited USDC to manipulate share… | unconfirmed |
| C338 | 2025-12-12 | ZEROBASE | Access Control | Attackers deployed a malicious phishing contract on BSC that impersonated the ZEROBASE frontend, tricking users into authorizing USDT transfers. The fake contract collected token… | unconfirmed |
| C345 | 2026-01-25 | Aperture LM | Access Control | Aperture Finance V3/V4 contracts across Ethereum, Base, and Arbitrum were exploited for $3.67M via arbitrary external call vulnerability. Insufficient validation allowed attackers to… | unconfirmed |
| C363 | 2026-04-07 | SquidMulticall | Access Control | SquidMulticall exposes a permissionless run() function that executes arbitrary external calls with no access control. When users mistakenly approved tokens directly to SquidMulticall… | unconfirmed |
| C376 | 2026-05-05 | Ekubo | Access Control | Ekubo's EVM swap router contracts were exploited when attackers discovered the contracts failed to verify whether the payer had authorized transactions. Attackers stole 17 wBTC ($1.4… | unconfirmed |
| C386 | 2026-05-25 | Bitmor | Access Control | In May 2026, Bitmor DCA contract on Base was exploited; access control flaw allowed attackers to drain wallets of any users with active token approvals. | unconfirmed |
| C408 | 2026-08-22 | The Sandbox | Access Control | The Sandbox’s SAND cross-chain bridge was exploited after an attacker abused approveAndCall on the Base SAND OFT contract to hijack LayerZero delegate permissions. The attacker changed… | unconfirmed |
| C419 | 2026-09-15 | Bonfire | Access Control | BonfireSwap’s public transfer path accepted a caller-supplied token owner address and passed it as the from address to BONFIRE’s transferFrom without verifying that the caller was that… | explicit |
| C452 | 2026-12-19 | Gate Web3 | Access Control | Gate Web3 users suffered losses involving outstanding token approvals granted to a deprecated router contract. Gate reported that its wallet infrastructure, users' private keys and… | unconfirmed |

## AC05 — Proxy Upgrade / Ownership Takeover

Card: [`AC05-proxy-upgrade-ownership-takeover.md`](../../blind/patterns/AC05-proxy-upgrade-ownership-takeover.md) · primary cases: 19 · direct flash-loan evidence: 0

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C025 | 2021-02-27 | Furucombo | Access Control | Furucombo exploited February 27, 2021 for ~$14M via delegatecall hijack. Attacker deployed a fraudulent contract impersonating Aave v2 implementation. Furucombo failed to authenticate… | unconfirmed |
| C147 | 2023-02-27 | DungeonSwap | Access Control | DungeonSwap and Launch Zone protocols were exploited through excessive user permissions in the implementation contract. An attacker abused insufficient access controls to manipulate… | unconfirmed |
| C154 | 2023-03-28 | Safemoon | Access Control | SafeMoon suffered an $8.9 million exploit via a publicly-accessible burn function left unprotected after an upgrade. The attacker destroyed SFM tokens to inflate their value… | unconfirmed |
| C164 | 2023-05-24 | Local Traders | Access Control | Local Traders protocol on BSC was exploited when an attacker called an unprotected function (0xb5863c10) to become the contract owner, then manipulated token pricing to purchase LCT… | unconfirmed |
| C190 | 2023-09-01 | SharedStake | Access Control | SharedStake was exploited when improper ownership checks allowed an attacker to gain admin access. The attacker created a minter address with unlimited permissions, minted sgETH tokens… | unconfirmed |
| C232 | 2024-03-25 | Curio | Access Control | Curio exploited March 23-25, 2024 via access control flaw in voting power. Attacker with small CGT stake escalated voting power to execute delegatecall to malicious contract, minting… | unconfirmed |
| C242 | 2024-04-30 | Pike V1 | Access Control | Pike upgraded spoke contracts with new dependencies that altered storage layout, particularly the 'initialized' variable. On April 30, 2024, this storage misalignment allowed attackers… | unconfirmed |
| C257 | 2024-07-23 | DeltaPrime | Access Control | DeltaPrime on Arbitrum suffered a $1M loss on July 23, 2024 when a flawed account ownership transfer allowed attackers to take control of accounts and withdraw collateral. | unconfirmed |
| C296 | 2025-03-18 | Voltage V3 | Access Control | An attacker compromised the SimpleChefStaking proxy contract, replacing its implementation with a malicious one. The attacker then used the forceWithdraw function to drain collateral… | unconfirmed |
| C299 | 2025-03-30 | SIR | Access Control | SIR.trading on Ethereum was exploited for $355K via callback validation flaw. Vault contract's callback did not validate Uniswap pool address, allowing replacement with… | unconfirmed |
| C300 | 2025-04-01 | UPCX | Access Control | UPCX payment platform was exploited when an attacker used a compromised private key to upgrade the ProxyAdmin contract, enabling execution of withdrawByAdmin to drain 18.4M UPC tokens… | unconfirmed |
| C327 | 2025-09-22 | UXLINK | Access Control | An attacker exploited a delegatecall in UXLINK's multisig wallet to rewrite the owner set without signer approval. This enabled draining ~$11.3M in stablecoins/ETH/WBTC, seizing ~490M… | unconfirmed |
| C336 | 2025-12-04 | US Permissionless Dollar | Access Control | In December 2025, USPD stablecoin protocol was exploited through its smart contract deployment process. Attacker used Multicall3 to claim admin role before the official deployment… | unconfirmed |
| C337 | 2025-12-12 | Ribbon | Access Control | Aevo's legacy Ribbon DOV vaults were drained of $2.7 million on December 12, 2025. An oracle upgrade created a decimal mismatch (8 vs 18 decimals) with legacy assets. The attacker… | unconfirmed |
| C361 | 2026-04-01 | Drift Trade | Access Control | Drift Protocol on Solana was exploited for ~$295M when attackers tricked Security Council members into pre-signing transactions via Solana durable nonces, handing over admin control… | unconfirmed |
| C364 | 2026-04-09 | Aethir | Access Control | attacker took over AethirOFTAdapter on BNB Chain and drained ~423K ATH via unprotected ownership/admin function with no multisig or timelock. Funds were bridged to TRON via Symbiosis… | unconfirmed |
| C388 | 2026-06-01 | TesseraDAO | Access Control | An attacker gained control of TesseraDAO's core contract and used ownership privileges to mint 99M TSR tokens from nothing, swapping them for $2.49M USDT. The attacker reassigned… | unconfirmed |
| C446 | 2026-12-15 | PoolTogether V3 | Access Control | legacy PoolTogether v2 Pod contracts on Ethereum were exploited through an access-control failure involving an EIP-7702 authorization associated with an old deployer account. The… | unconfirmed |
| C453 | 2026-12-20 | DexFi Aggregator | Access Control | DexFinance was exploited across Base, Arbitrum and Robinhood Chain through unauthorized upgrades to the beacon contracts controlling its user vault implementations. According to… | unconfirmed |

## AC06 — Caller Impersonation / Spoofing

Card: [`AC06-caller-impersonation-spoofing.md`](../../blind/patterns/AC06-caller-impersonation-spoofing.md) · primary cases: 14 · direct flash-loan evidence: 3

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C068 | 2021-11-07 | ChainSwap | Access Control | ChainSwap bridge suffered an access control vulnerability in its cross-chain quota code. The attacker exploited a logical flaw that allowed invalid, non-whitelisted addresses to bypass… | unconfirmed |
| C075 | 2022-01-18 | Crosswise | Access Control | Crosswise's MasterChef contract had public exposure of privileged functions, allowing an attacker to gain unauthorized access. The hacker exploited this to set a trusted forwarder… | unconfirmed |
| C108 | 2022-06-08 | Gym Network | Access Control | GYM Network deployed a new contract function on June 6, 2022. On June 8, attacker exploited missing caller verification in depositFromOtherContract() to create deposit records without… | unconfirmed |
| C123 | 2022-10-27 | UvToken | Access Control | UvToken's mining pool contract on BSC was exploited via a logic error in the withdrawal mechanism where input validation failed to authenticate the caller, allowing an attacker to make… | unconfirmed |
| C150 | 2023-03-10 | Hedera | Access Control | Hedera Token Service (HTS) precompile bug March 9-11, 2023 allowed attacker to impersonate DEX pool accounts via delegatecall, draining ~$600K from Saucerswap, Pangolin, and Heliswap… | unconfirmed |
| C178 | 2023-07-10 | Arcadia V1 | Access Control | Arcadia Finance V1 vault was exploited via reentrancy in liquidation. Attacker registered a malicious contract as both router and whitelisted account, spoofing context to execute… | PoC code |
| C251 | 2024-06-11 | YOLO Games | Access Control | YOLO Games' Bazaar LBP (Liquidity Bootstrapping Pool) on Blast was exploited on June 11, 2024 for $1.5M. The exitPool function failed to verify msg.sender, allowing anyone to withdraw… | unconfirmed |
| C281 | 2024-11-26 | NFTG | Access Control | the NFTG protocol on BNB Chain suffered an access control vulnerability that allowed unauthorized fund extraction. The vulnerability was in the contract's access controls, permitting… | PoC code |
| C310 | 2025-06-06 | ALEX | Access Control | ALEX Protocol suffered an $8.37M exploit. Attacker deployed a malicious token with custom transfer logic, used it to spoof as-contract origin and masquerade as the vault, draining 8.4M… | unconfirmed |
| C355 | 2026-03-12 | Stake DAO Yield | Access Control | Stake DAO suffered multiple 2026 exploits: March 12 Oracle Message Spoofing caused $176K loss; May 27 deployer key compromise enabled minting 5.4T vsdCRV on Arbitrum in 25 seconds via… | unconfirmed |
| C372 | 2026-04-25 | Purrlend | Access Control | Purrlend's 2-of-3 admin multisig was compromised on HyperEVM and MegaETH, allowing attackers to assign themselves the bridge role and inherit elevated permissions to drain liquidity… | unconfirmed |
| C379 | 2026-05-11 | INK Finance | Access Control | INK Finance's Workspace Treasury Proxy on Polygon was exploited on May 11, 2026 for $140K USDT. Attacker deployed a malicious contract matching a whitelisted claimer address to bypass… | explicit |
| C380 | 2026-05-12 | SQ Protocol | Access Control | SQ Protocol was exploited when an attacker used EIP-7702 authorized transactions to call privileged staking functions via a hardcoded owner backdoor, minting fake positions and… | unconfirmed |
| C442 | 2026-12-03 | Hydration Lending | Access Control | an attacker exploited a vulnerability in Hydration's EVM runtime that allowed impersonation of address(0), gaining unauthorized administrative access to the SPY oracle receiver. The… | unconfirmed |

## TA01 — Share / LP Valuation & Donation

Card: [`TA01-share-lp-valuation-donation.md`](../../blind/patterns/TA01-share-lp-valuation-donation.md) · primary cases: 33 · direct flash-loan evidence: 13

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C006 | 2018-10-15 | EOSBet | Token & Share Accounting | EOSBet gaming platform was attacked on October 15, 2018 using a forged transfer notification exploit. Attackers leveraged the fake transfer notification vulnerability to drain funds… | unconfirmed |
| C016 | 2020-09-10 | SYFI | Token & Share Accounting | An anonymous trader exploited a rebase bug in SYFI's unaudited contract code. By staking a small amount and leveraging the arithmetic error in the rebase logic, they extracted nearly… | unconfirmed |
| C029 | 2021-04-04 | Force DAO | Token & Share Accounting | Force DAO was exploited hours after launch when the xFORCE vault contract assumed failed ERC20 transfers would revert. The Aragon Minime token returns false instead, allowing attackers… | unconfirmed |
| C032 | 2021-05-02 | Spartan | Token & Share Accounting | Spartan Protocol on BSC suffered the first flashloan attack on the chain, losing $30M. An attacker obtained a 100k WBNB flashloan, inflated the liquidity pool's asset balance through… | explicit |
| C040 | 2021-05-29 | Belt Finance | Token & Share Accounting | Belt Finance on BSC lost $6.3M on May 29, 2021 to a flash loan exploit. Attacker used flash loans to deposit into undersubscribed strategies and manipulate pool ratios, exploiting… | explicit |
| C136 | 2023-01-16 | LendHub | Token & Share Accounting | LendHub on Huobi Eco Chain was exploited on January 12, 2023 for ~$6M. The deprecated token remained active and priced identically to its replacement, allowing the attacker to exploit… | unconfirmed |
| C151 | 2023-03-13 | Euler V1 | Token & Share Accounting | Euler Finance was exploited via flash loan attack on the donateToReserves function. The attacker stole ~$197M in DAI, USDC, stETH, and WBTC via account balance inflation without actual… | explicit |
| C153 | 2023-03-18 | Zircon Gamma | Token & Share Accounting | Zircon was exploited on Moonriver and BSC via a donation attack on the burnOneSide function in modified Uniswap V2. Attacker donated to inflate pool reserves, then withdrew shares at… | unconfirmed |
| C160 | 2023-04-15 | Hundred Finance | Token & Share Accounting | Hundred Finance was drained of $7.4M on Optimism via a flashloan-funded donation to an empty WBTC pool, exploiting rounding errors in exchange rate calculation. | explicit |
| C169 | 2023-06-15 | CFC | Token & Share Accounting | An attacker exploited CFC's custom transfer logic on a Uniswap V2-style pool by repeatedly transferring tokens to the pair and invoking skim(), triggering the _transfer() function to… | unconfirmed |
| C172 | 2023-06-17 | Pawnfi | Token & Share Accounting | Pawnfi's ApeStaking contract allowed attackers to use the same NFT as collateral multiple times for borrowing APE tokens. The vulnerability stemmed from missing NFT transfer… | unconfirmed |
| C182 | 2023-07-24 | Palmswap | Token & Share Accounting | Palmswap's PLP vault was exploited for $901,000. The attacker used flashloans to purchase USDP at 1:1, inflated the pool value, then redeemed at the manipulated 1:1.9 rate by… | explicit |
| C199 | 2023-11-01 | Onyx Protocol | Token & Share Accounting | Onyx Protocol (Compound V2 fork) was exploited for $2.1M. An attacker used a 4,000 ETH flashloan, swapped to PEPE, and donated to inflate the new oPEPE market's exchange rate… | explicit |
| C212 | 2024-01-12 | Wise Lending V1 | Token & Share Accounting | Wise Lending was drained of $464K via a flashloan that exploited precision loss in _calculateShares() (division before multiplication), allowing accumulation of excess shares to… | explicit |
| C243 | 2024-04-30 | Yield Protocol | Token & Share Accounting | In April 2024, an attacker drained $181,000 from Yield Protocol on Arbitrum by exploiting a logic error in pool token accounting. Using flash-loaned assets, the attacker created a… | explicit |
| C246 | 2024-05-15 | Sonne Finance | Token & Share Accounting | Sonne Finance on Optimism was exploited for $20M through a donation attack. Market setup was split into separate timelock transactions, allowing the attacker to control execution order… | unconfirmed |
| C290 | 2025-02-11 | zkLend | Token & Share Accounting | zkLend lost $9.57M on February 11, 2025 on Starknet via an integer division rounding vulnerability. Attacker exploited truncated rounding in withdrawal calculations with precise wstETH… | unconfirmed |
| C298 | 2025-03-29 | Venus Core Pool | Token & Share Accounting | Venus Core Pool on zkSync Era suffered a donation attack when an attacker directly transferred tokens to the cToken contract, distorting exchange rates and accumulator calculations and… | unconfirmed |
| C314 | 2025-06-25 | Resupply | Token & Share Accounting | Resupply's newly-deployed (2 hours old) crcrvUSD vault on Ethereum was exploited. Attacker performed ERC4626 donation attack, minting 1 wei shares against 2,000 crvUSD, then deposited… | PoC code |
| C322 | 2025-08-10 | numa. | Token & Share Accounting | Numa's NumaVault on Sonic was exploited on August 10, 2025 for ~$313,000. Using a flash loan, the attacker inflated synthetic liabilities to collapse the collateral price, then… | explicit |
| C331 | 2025-10-09 | Astera.fi | Token & Share Accounting | Astera's lending markets on Linea were exploited through a liquidity-index inflation attack. The attacker inflated the index to overvalue their collateral, then borrowed across asUSD… | unconfirmed |
| C334 | 2025-11-30 | Yearn Ether | Token & Share Accounting | Yearn Finance yETH stableswap pool drained for $9M on deposit of 16 wei. Attacker minted 235 septillion yETH via accounting flaw caused by cached storage variables not resetting at… | unconfirmed |
| C339 | 2025-12-16 | Yearn Finance | Token & Share Accounting | Yearn Finance's legacy V1 TUSD vault was exploited for $300K via a donation attack. Attackers deposited Fulcrum sUSD tokens to artificially inflate share price, allowing Yearn TUSD… | unconfirmed |
| C350 | 2026-03-02 | Curve LlamaLend | Token & Share Accounting | Attacker flash-loaned 10M USDC and 15,986 WETH from Morpho Blue to manipulate sDOLA vault exchange rate, triggering liquidations of 27 borrowers in sDOLA/crvUSD market for ~$240K… | explicit |
| C356 | 2026-03-14 | Goose Finance | Token & Share Accounting | Goose Finance on BSC exploited for $8K via share accounting flaw in vault withdrawal logic on March 14, 2026. The bug evaded prior audits. | unconfirmed |
| C357 | 2026-03-15 | Venus Core Pool | Token & Share Accounting | an attacker drained $3.7M from Venus Protocol THE market on BSC by directly transferring THE tokens to inflate the exchange rate 3.81x, enabling massive borrowing. The attacker had… | unconfirmed |
| C359 | 2026-03-17 | dTRINITY dLEND | Token & Share Accounting | dTRINITY dLEND was exploited for ~$257K through an empty market vulnerability. The attacker manipulated the liquidityIndex via repeated flashloan premium accrual on a newly-deployed… | explicit |
| C369 | 2026-04-20 | Thetanuts Finance | Token & Share Accounting | Thetanuts Finance's vault contract on Ethereum was exploited for $50,000 via a first-depositor inflation flaw: an attacker minted 1 share, donated 1,000 ETH directly to the contract… | unconfirmed |
| C391 | 2026-06-19 | mySwap CL | Token & Share Accounting | at 7:15 AM UTC, mySwap's concentrated liquidity pools were exploited when an attacker created a fake EVIL token to manipulate pool accounting and share calculations. The attacker… | unconfirmed |
| C394 | 2026-07-05 | Lazy Summer Protocol | Token & Share Accounting | Summer.fi's Lazy Summer Protocol USDC vaults were exploited when an impaired Silo vault (from November 2025 Stream Finance collapse) remained in NAV calculations. The attacker… | unconfirmed |
| C412 | 2026-08-30 | Tectonic | Token & Share Accounting | The attacker built a leveraged TONIC/tTONIC collateral position through 98 recursive operations, then transferred TONIC directly into the tTONIC contract twice without minting… | unconfirmed |
| C416 | 2026-09-05 | Reddio RedSonic | Token & Share Accounting | RedSonic’s permissionless registerErc20() allowed stETH to be registered as a separate vault asset even though the ETH vault’s rsvETH share price already counted the vault’s raw stETH… | unconfirmed |
| C432 | 2026-10-27 | Fence Finance | Token & Share Accounting | An attacker exploited a tranche vault associated with Fence Finance and Valinor Digital by using a flash loan to obtain an inflated allocation of vault shares. The attacker… | explicit |

## TA02 — Exchange-Rate / Accounting Mismatch

Card: [`TA02-exchange-rate-accounting-mismatch.md`](../../blind/patterns/TA02-exchange-rate-accounting-mismatch.md) · primary cases: 17 · direct flash-loan evidence: 13

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C013 | 2020-06-28 | Balancer | Token & Share Accounting | Balancer pools holding deflationary tokens (like STA which burns 1% per transfer) were exploited. An attacker used a dYdX flashloan to repeatedly trade between STA and ETH, depleting… | explicit |
| C059 | 2021-08-19 | Pinecone Finance | Token & Share Accounting | On August 18-19, 2021, Pinecone Finance's staking pool was exploited when an attacker bypassed the frontend and directly invoked the smart contract to deposit more PCT tokens than… | unconfirmed |
| C074 | 2022-01-01 | Tinyman | Token & Share Accounting | Tinyman's AMM pools were exploited via a vulnerability in the liquidity withdrawal mechanism. An attacker could receive the same token twice after a burn rather than two different… | unconfirmed |
| C111 | 2022-07-25 | LPC | Token & Share Accounting | LPC's _transfer function incorrectly calculated balances when sender and recipient addresses were the same. Attackers used a flashloan to exploit this logic error and extract value. | explicit |
| C272 | 2024-10-22 | Vista Finance | Token & Share Accounting | Vista Finance's integration of ERC20FlashMint with staking logic failed to properly distinguish staked from free balances, allowing flashMint to incorrectly calculate available free… | explicit |
| C288 | 2025-01-06 | Mosca | Token & Share Accounting | Mosca is an on-chain MLM/membership program where users join by depositing USDT, BUSD, or USDC for internal credits to withdraw later. The exitProgram function had incomplete state… | PoC code |
| C316 | 2025-07-02 | Future Protocol | Token & Share Accounting | Future Protocol (FPC) on Binance Smart Chain was exploited via a flash loan attack combined with token burn manipulation. The attacker borrowed 23M USDT, swapped it all for FPC to… | explicit |
| C346 | 2026-01-27 | PGNLZ | Token & Share Accounting | PGNLZ's flawed burn mechanism allowed attackers to burn tokens directly from the PancakeSwap USDT-PGNLZ pool's balance without proper synchronization. This artificially reduced pool… | unconfirmed |
| C347 | 2026-02-22 | LAXO | Token & Share Accounting | LAXO token's flawed burn mechanism allowed an attacker to execute a burn-before-sync exploit via flash loans. By burning LAXO directly from the PancakeSwap pool without triggering a… | explicit |
| C352 | 2026-03-10 | Movie Token | Token & Share Accounting | Movie Token's extractFromPoolForLpMining function burned tokens directly from the PancakeSwap MT/WBNB LP pair without the pair's knowledge. Combined with a flash swap callback, this… | explicit |
| C354 | 2026-03-12 | AM | Token & Share Accounting | AM token's deferred burn mechanism was exploited where accumulated toBurnAmount caused unbounded burns on the next sell transaction. Flash loan-funded attackers inflated pair USDT… | explicit |
| C360 | 2026-03-23 | BCE | Token & Share Accounting | BCE token's flawed burn mechanism was exploited to manipulate AMM reserves via malicious contracts that triggered burns inside the PancakeSwap pool, distorting the BCE-USDT balance and… | PoC code |
| C387 | 2026-05-26 | SKP | Token & Share Accounting | An attacker exploited SKP's transfer hook that called pair.sync() prematurely during token transfers, before the router completed the corresponding swap. This allowed the attacker to… | explicit |
| C410 | 2026-08-25 | CometDEX | Token & Share Accounting | CometDEX’s Soroban AMM allowed same-asset swaps such as USDC→USDC. When token_in and token_out were identical, the contract loaded two independent copies of the same reserve record… | explicit |
| C423 | 2026-10-02 | GoldPesa | Token & Share Accounting | GoldPesa’s GPXHooks rebalanced protocol-owned GPX/USDC liquidity through Uniswap v4’s shared PositionManager without ensuring its currency deltas were isolated and settled. An attacker… | PoC code |
| C427 | 2026-10-14 | UNCX Network V2 | Token & Share Accounting | An attacker exploited UNCX Vesting V2’s shared token accounting by creating vesting positions, releasing a large position, donating tokens into the pool, and cancelling a topped-up… | unconfirmed |
| C439 | 2026-11-24 | Biswap V3 | Token & Share Accounting | An attacker exploited a liquidity accounting flaw in Biswap V3's burn() function on BSC. When both withdrawal components at the current price point evaluated to zero due to rounding… | PoC code |

## TA03 — Arithmetic / Decimal Error

Card: [`TA03-arithmetic-decimal-error.md`](../../blind/patterns/TA03-arithmetic-decimal-error.md) · primary cases: 19 · direct flash-loan evidence: 3

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C031 | 2021-04-28 | Uranium Finance | Token & Share Accounting | Uranium Finance on BSC suffered a calculation error in its v2 pair swap function. The sanity check validation used an incorrect constant (1,000,000) that was 100x too large compared to… | unconfirmed |
| C034 | 2021-05-07 | ValueDefi | Token & Share Accounting | ValueDefi custom-weighted pools drained on May 7, 2021. Uninitialized contracts lacked the 'initialized = true' flag, allowing attacker to re-initialize, set themselves as… | unconfirmed |
| C064 | 2021-09-15 | NowSwap | Token & Share Accounting | NowSwap DEX on Ethereum was exploited on September 15, 2021 when K constant value mismatch (updated in 2 of 3 code locations during upgrade) allowed attacker to swap 1 wei for 98% of… | unconfirmed |
| C065 | 2021-09-29 | Compound V2 | Token & Share Accounting | Compound V2's Comptroller had a conditional logic bug when Proposal 62 activated on September 29-30, 2021. An off-by-one error (> instead of >=) in the COMP distribution calculation… | unconfirmed |
| C070 | 2021-12-05 | Pizza DeFi | Token & Share Accounting | Pizza DeFi was exploited via an integer overflow in eCurve that allowed unbounded minting of Tripool tokens. The attacker used these tokens as collateral to drain $5M in assets. | unconfirmed |
| C152 | 2023-03-15 | Poolz Network | Token & Share Accounting | Poolz Finance was exploited through an integer overflow vulnerability in the unaudited LockedControl contract. The attacker manipulated the CreateMassPools function and GetArraySum… | unconfirmed |
| C161 | 2023-05-05 | DEUS Finance | Token & Share Accounting | DEUS Finance lost $6.5M across Arbitrum, BSC, and Ethereum when an attacker exploited a parameter ordering error in the DEI stablecoin's burnFrom function, reversing approval… | unconfirmed |
| C273 | 2024-10-25 | AARK (Aark Digital) | Token & Share Accounting | AARK (a perpetual DEX on Arbitrum) suffered a $1.9M exploit through a conversion-script decimal inflation vulnerability in its vault contracts. The protocol offered a 15% bounty for… | unconfirmed |
| C279 | 2024-11-21 | Matez | Token & Share Accounting | the Matez protocol on BNB Chain was exploited via an integer truncation vulnerability in its arithmetic operations, resulting in approximately $80K in losses. | unconfirmed |
| C297 | 2025-03-28 | Alkimiya | Token & Share Accounting | Alkimiya's SilicaPools contract unsafely downcast shares from uint256 to uint128 in the collateralizedMint function. An attacker used a flash loan to manipulate the truncated shares… | explicit |
| C306 | 2025-05-11 | Mobius Token | Token & Share Accounting | Mobius Token's minting function applied 10^18 decimal scaling twice to price data, allowing an attacker to mint ~9.73 quadrillion tokens and swap them for stablecoins, stealing $2.15M. | unconfirmed |
| C307 | 2025-05-22 | Cetus CLMM | Token & Share Accounting | Cetus CLMM on Sui suffered a math error in its checked_shlw function where an incorrect overflow threshold (0xffffffffffffffff << 192 instead of 1 << 192) allowed attackers to craft… | explicit |
| C313 | 2025-06-19 | Bankroll Network | Token & Share Accounting | old BankrollStack contracts containing an integer underflow vulnerability in the sell() function were exploited. Attackers manipulated dividend accounting through lingering token… | PoC code |
| C344 | 2026-01-08 | Truebit | Token & Share Accounting | Truebit Protocol suffered $26.44M exploit on January 8, 2026 from integer overflow in token purchase logic (Solidity 0.6.10 unpatched). Attacker minted TRU at negligible cost and sold… | unconfirmed |
| C397 | 2026-07-14 | Drips Network | Token & Share Accounting | legacy DaiDripsHub on Ethereum was exploited for 24,883 DAI via unsafe unsigned-to-signed integer conversion that reversed transfer direction from deposit to withdrawal. | unconfirmed |
| C407 | 2026-08-09 | USM | Token & Share Accounting | USM on Ethereum was exploited via an arithmetic error in its token accounting logic, resulting in a loss of approximately $136,000. Flagged by SlowMist; no dedicated post-mortem has… | unconfirmed |
| C415 | 2026-09-04 | Notional V2 | Token & Share Accounting | An attacker exploited an unchecked uint128 cast in Notional V1’s collateral valuation logic. By minting two fCash positions against the same payer with notionals of 1 and 2^128-1, the… | unconfirmed |
| C426 | 2026-10-08 | Ethervista | Token & Share Accounting | EtherVista’s EtherVistaPair.swap() contained an integer overflow vulnerability in its constant-product invariant check. Because the contract multiplied two uint112 reserves without… | unconfirmed |
| C440 | 2026-11-29 | EYEONTHESKY (EOS) | Token & Share Accounting | An attacker exploited an arithmetic error in EYEONTHESKY's reflection-token burn function, which deducted raw token amounts from reflection-scaled balances and total supply without… | unconfirmed |

## TA04 — Rounding / Precision

Card: [`TA04-rounding-precision.md`](../../blind/patterns/TA04-rounding-precision.md) · primary cases: 17 · direct flash-loan evidence: 8

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C038 | 2021-05-26 | Merlin | Token & Share Accounting | Merlin Labs (PancakeBunny fork) suffered a second exploit 8 hours after the first on May 26, 2021, draining ~$550K. The priceCalculator had critical math errors in share price… | unconfirmed |
| C100 | 2022-04-24 | Wiener DOGE | Token & Share Accounting | Wiener DOGE token exploited via flash loan attack. The deflationary token failed to exclude LP pairs from transfer fees, allowing an attacker to drain tokens from liquidity pools. The… | explicit |
| C168 | 2023-06-14 | Tropykus RSK | Token & Share Accounting | Tropykus RSK was exploited via a rounding error vulnerability in the redeem counter affecting interest rate calculations, resulting in $150,000 in losses. | unconfirmed |
| C171 | 2023-06-17 | Midas Capital | Token & Share Accounting | Midas Capital's HAY/BUSD pool on BSC was exploited for $340K-$600K via a rounding error in cToken redemption logic. The attacker crafted positions that rounded down to 1 wei… | explicit |
| C194 | 2023-10-13 | WiseLending | Token & Share Accounting | WiseLending was exploited through a flash loan attack that leveraged rounding errors in the _calculateShares function. The attacker used strategic deposits and withdrawals to… | explicit |
| C195 | 2023-10-18 | HOPE Lend | Token & Share Accounting | HopeLend was exploited via a precision loss vulnerability in hToken's share calculation during the _handleFlashLoanRepayment function. The attacker minted tiny PEPE shares, donated… | explicit |
| C203 | 2023-11-22 | KyberSwap Elastic | Token & Share Accounting | KyberSwap Elastic was exploited via a double rounding error in computeSwapStep() that allowed the final swap price to exceed the target threshold without updating liquidity state. The… | unconfirmed |
| C211 | 2024-01-02 | Radiant V2 | Token & Share Accounting | Radiant Protocol on Arbitrum suffered a flashloan attack exploiting rounding issues in the burn function on a newly activated USDC market. Attacker extracted 1,900 ETH (~$4.5 million)… | explicit |
| C220 | 2024-01-30 | Abracadabra Spell | Token & Share Accounting | Abracadabra's MIM stablecoin exploited for $6.5M via precision loss in collateral calculations. An attacker used rounding errors to bypass collateral validation, inflating borrow… | unconfirmed |
| C222 | 2024-02-15 | DualPools | Token & Share Accounting | A precision truncation vulnerability in DualPools' share calculation allowed attackers to exchange 1.9999... dLINK for massive amounts of LINK by exploiting data truncation to 1 unit… | PoC code |
| C325 | 2025-09-02 | Bunni V2 | Token & Share Accounting | a rounding error in Bunni V2's withdrawal logic allowed attackers to systematically withdraw more tokens than entitled, draining $8.4M across Ethereum ($2.4M) and UniChain ($5.9M). | unconfirmed |
| C332 | 2025-11-03 | Balancer V2 | Token & Share Accounting | Balancer V2's Composable Stable Pools were exploited for $128M via a rounding-down flaw in batchSwap invariant calculation. Minuscule discrepancies in each transaction compounded… | unconfirmed |
| C390 | 2026-06-15 | Thetanuts Finance | Token & Share Accounting | A deprecated Thetanuts Finance Index Vault was exploited through an integer-division rounding flaw in its mint accounting. Using a flash loan, the attacker reduced the index token… | explicit |
| C411 | 2026-08-30 | Balancer V1 | Token & Share Accounting | An attacker first used swaps to reduce the Balancer V1 BPool’s WBTC reserve to near-dust levels, then exploited rounding in joinswapPoolAmountOut. When the function reverse-calculated… | unconfirmed |
| C417 | 2026-09-09 | Zentra Finance | Token & Share Accounting | Zentra’s Aave V3-based lending implementation contained a boundary-condition accounting flaw in repayWithATokens. The attacker borrowed assets and requested repayment of the… | explicit |
| C425 | 2026-10-06 | Set Protocol | Token & Share Accounting | ETHMACOAPY’s actualizeFee() rounded redemption backing upward even when no fee was payable. Attackers donated collateral to trigger recalculation, temporarily acquired Set tokens, then… | unconfirmed |
| C429 | 2026-10-18 | Coffer | Token & Share Accounting | Coffer’s BTC pool incorrectly rounded tiny deposits to zero while still minting LP tokens, allowing an attacker to repeatedly obtain shares without providing equivalent assets. The… | unconfirmed |

## TA05 — Infinite / Unbacked Mint

Card: [`TA05-infinite-unbacked-mint.md`](../../blind/patterns/TA05-infinite-unbacked-mint.md) · primary cases: 35 · direct flash-loan evidence: 6

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C003 | 2018-09-12 | EOSBet | Token & Share Accounting | EOSBet gambling platform was exploited on September 14, 2018 via a smart contract vulnerability. Hackers created a malicious contract that generated fake transfer notifications… | unconfirmed |
| C004 | 2018-09-14 | NewDex | Token & Share Accounting | Newdex decentralized exchange was exploited on September 14, 2018 when hackers created one billion fake EOS tokens named 'EOS'. The platform's lack of smart contract validation and… | unconfirmed |
| C007 | 2018-10-31 | EOSCast | Token & Share Accounting | EOSCast gaming contract was exploited via a fake EOS token attack. The attacker created a malicious token contract named 'EOS' and launched 17 transfer attacks of varying amounts (100… | unconfirmed |
| C008 | 2019-03-29 | TronCrush | Token & Share Accounting | TronCrush's transfer function did not validate that the 'to' and 'from' addresses must be different, allowing an attacker to create tokens without foundation through self-transfers… | unconfirmed |
| C009 | 2019-04-11 | TronBank | Token & Share Accounting | TronBank's invest() function did not validate that msg.tokenId was the legitimate BTT token, allowing attackers to use counterfeit tokens and artificially inflate their BTT balance… | unconfirmed |
| C017 | 2020-10-11 | WLEO | Token & Share Accounting | Attacker gained access to the WLEO token contract's issuing mechanism and minted unlimited tokens. The attacker swapped the minted WLEO for ETH on Uniswap's liquidity pool, extracting… | unconfirmed |
| C018 | 2020-11-02 | Axion | Token & Share Accounting | Insider(s) injected malicious code into Axion's OpenZeppelin dependencies prior to deployment, enabling unlimited token minting via the unstake function. Attacker minted 79 billion AXN… | unconfirmed |
| C026 | 2021-03-05 | Paid Network | Token & Share Accounting | PAID Network's token contract was compromised on March 5, 2021 when an attacker gained access to the deployment wallet's private key. The attacker upgraded the contract to enable… | unconfirmed |
| C048 | 2021-07-03 | Haven Protocol | Token & Share Accounting | Beginning June 22, 2021, Haven Protocol was exploited through multiple vulnerabilities including miner reward validation bypass, xJPY to xBTC conversion exploitation, and hidden… | unconfirmed |
| C050 | 2021-07-16 | Bunny | Token & Share Accounting | attacker minted 2.1M unbacked polyBUNNY tokens via QuickSwap price manipulation on Polygon. The token crashed 82% ($10 to $2), causing $2.4M loss. Bunny compensated users with $2.4M in… | unconfirmed |
| C051 | 2021-07-28 | PolyYeld Finance | Token & Share Accounting | PolyYeld Finance was exploited when attackers discovered that the Masterchef contract could not properly handle xYELD's transfer tax reward distribution system. Attackers minted… | unconfirmed |
| C055 | 2021-08-13 | Acala Network | Token & Share Accounting | A misconfiguration in Acala's iBTC/aUSD liquidity pool (deployed August 14, 2022) allowed minting of 1.28 billion unbacked aUSD tokens. The network halted swaps, burned the tokens, and… | unconfirmed |
| C072 | 2021-12-21 | Gamma | Token & Share Accounting | Gamma Strategies (formerly Visor) was exploited for at least $4.5M via infinite mint vulnerability. Attacker minted unlimited tokens and converted to other assets; token migration… | unconfirmed |
| C105 | 2022-06-05 | Elrond | Token & Share Accounting | A newly deployed VM function executeOnDestContextByCaller allowed attackers to steal 1.65M EGLD (~$113M) and convert 917k to WEGLD, creating unbacked WEGLD in circulation. The team… | unconfirmed |
| C113 | 2022-08-14 | Acala | Token & Share Accounting | A misconfiguration in the iBTC/aUSD liquidity pool's incentive mechanism allowed unlimited minting of aUSD tokens instead of LP tokens. Over 1.2 billion aUSD were minted before the… | unconfirmed |
| C142 | 2023-02-11 | fcdep | Token & Share Accounting | the fcdep (EPMAX) protocol on BSC was attacked using a flash loan exploit. The attacker manipulated token balances through improper balance accounting to extract approximately $350K… | explicit |
| C202 | 2023-11-10 | Raft | Token & Share Accounting | an attacker exploited a precision error in Raft's divUp function during share token minting to mint ~$6.7M unbacked R tokens via a 6000 cbETH flash loan from Aave, causing a ~$3.3M net… | explicit |
| C209 | 2023-12-30 | Channels Finance | Token & Share Accounting | Channels Finance, a Compound V2 fork on BSC, suffered an inflation attack exploiting improper token accounting. The attacker manipulated the protocol's supply mechanics to mint… | PoC code |
| C218 | 2024-01-27 | Somesing | Token & Share Accounting | Somesing, a South Korean Web3 social music service, suffered a vulnerability attack that resulted in the theft of 730 million SSX tokens. Of these, 504 million were undistributed… | unconfirmed |
| C219 | 2024-01-29 | Barley Finance | Token & Share Accounting | Barley Finance, a volatility farming protocol, was exploited on its wBARL pod contract that had been deployed just two days prior. The attacker minted over 10% of the total BARL supply… | PoC code |
| C247 | 2024-05-20 | Gala Games | Token & Share Accounting | Gala Games minter private key was compromised on May 20, 2024, allowing minting of 5B GALA tokens (~$200M). The unused and unrotated key was likely stolen; attacker sold ~$200M before… | unconfirmed |
| C252 | 2024-06-13 | Holograph | Token & Share Accounting | On 13 June 2024 a former Holograph technical contractor exploited inadequate access control on the mint/operator functions to mint 1 billion HLG across nine transactions using internal… | unconfirmed |
| C269 | 2024-09-20 | OcelotDex | Token & Share Accounting | OcelotDex (a DEX gateway on Zetachain) suffered an infinite mint exploit draining $4.9 million when attackers exploited a vulnerability in the smart contract minting functionality that… | unconfirmed |
| C270 | 2024-09-20 | OcelotDex | Token & Share Accounting | Shezmu's vault contract vulnerability allowed unauthorized minting of ShezUSD stablecoin without collateral, bypassing required checks and enabling attackers to mint unlimited ShezUSD… | unconfirmed |
| C312 | 2025-06-17 | Meta Pool | Token & Share Accounting | Meta Pool's ERC4626 vault contract on Ethereum was exploited via an unprotected mint() function in Staking.sol. An attacker called the public mint function to create 9,705 mpETH tokens… | PoC code |
| C333 | 2025-11-23 | Port3 Network | Token & Share Accounting | Port3 Network's CATERC20 bridge from NEXA was exploited on November 22, 2025, via missing signature verification on mint function and unset owner address, allowing attacker to mint 1… | unconfirmed |
| C348 | 2026-02-23 | DGLD | Token & Share Accounting | DGLD (gold-backed stablecoin) cross-chain bridge on Base was exploited on February 23, 2026. Attackers discovered they could mint over 100M unbacked DGLD tokens on Base within 2.5… | unconfirmed |
| C351 | 2026-03-06 | SolvBTC | Token & Share Accounting | Solv Protocol BRO vaults were exploited on March 6, 2026 when ERC-3525 NFT deposit triggered callbacks that minted tokens before parent transaction completed, allowing double-minting… | unconfirmed |
| C389 | 2026-06-10 | Raydium AMM | Token & Share Accounting | Raydium on Solana lost $1.34M on June 10, 2026 in its deprecated AMM V3 program when attacker bypassed LP token validation using a fake token address. Attacker drained inactive pools… | unconfirmed |
| C392 | 2026-06-21 | Quicksilver Zone | Token & Share Accounting | Quicksilver Zone was exploited via unchecked ZK proof verification in the minting function. An OLPC token owner had previously set malicious parameters and renounced ownership… | unconfirmed |
| C395 | 2026-07-11 | BlueMove DEX | Token & Share Accounting | BlueMove DEX's liquidity pools were drained on July 11, 2026 totaling 700K+ SUI ($500K-700K) via either an LP token double-minting mechanism introduced in a May 31 upgrade or an… | unconfirmed |
| C413 | 2026-08-31 | Ankr | Token & Share Accounting | A vulnerability in Ankr’s ankrFLOW liquid-staking contract allowed an attacker to create approximately 8.6M unbacked ankrFLOW. The attacker supplied the unbacked tokens as collateral… | unconfirmed |
| C428 | 2026-10-16 | Affluent | Token & Share Accounting | Affluent’s lending vaults reportedly suffered unauthorized share minting that allowed attackers to redeem vault assets without providing corresponding deposits. The supplied analysis… | unconfirmed |
| C441 | 2026-12-02 | ApeChain Bridge | Token & Share Accounting | an attacker exploited an apparent native APE accounting vulnerability on ApeChain, using a CREATE2/SELFDESTRUCT loop to inflate approximately 1 APE into roughly 268 million APE. The… | unconfirmed |
| C449 | 2026-12-18 | stBNB | Token & Share Accounting | The stBNB contract allowed its token supply and liquidity pool balance to be adjusted based on the pool's WBNB reserves without independently verifying backing. An attacker used a… | explicit |

## TA06 — Fee / Reward / Interest Accounting

Card: [`TA06-fee-reward-interest-accounting.md`](../../blind/patterns/TA06-fee-reward-interest-accounting.md) · primary cases: 16 · direct flash-loan evidence: 5

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C023 | 2020-12-29 | Cover Protocol | Token & Share Accounting | Cover Protocol's Blacksmith contract was exploited on December 28-29, 2020, due to incorrect memory/storage reference in reward calculation logic, allowing unbounded minting of… | unconfirmed |
| C028 | 2021-03-16 | Iron Finance | Token & Share Accounting | Iron Finance lost $170,000 when a ValueDefi error inflated farming reward rates by 365x, allowing attackers to drain all SIL rewards from the IRON/SIL and IRON/BUSD pools. | unconfirmed |
| C037 | 2021-05-23 | Bogged Finance | Token & Share Accounting | A flashloan attacker exploited a bug in Bogged's deflationary token _txBurn() method, which charged only 1% instead of the intended 5% fee per transfer. This allowed the attacker to… | explicit |
| C041 | 2021-06-03 | Hunny Finance | Token & Share Accounting | An incorrect calculation in the Hunny Minter contract allowed an attacker to execute a malicious contract 91 times, locking 1.1M in tokens via incorrect accounting logic. While the… | unconfirmed |
| C047 | 2021-06-29 | Merlin | Token & Share Accounting | Merlin was exploited for $330K when an attacker deployed a fake Alpaca-BNB vault and sent 1000 BNB to trick the contract into inflating reward calculations. | unconfirmed |
| C082 | 2022-02-23 | Flurry Finance | Token & Share Accounting | Flurry Finance yield aggregator was exploited via manipulation of the rhoToken multiplier. An attacker switched an address from EOA to contract and artificially inflated rhoToken… | unconfirmed |
| C099 | 2022-04-21 | Zeed Finance | Token & Share Accounting | Zeed Finance experienced an arithmetic error in reward distribution calculation. The vulnerability allowed the attacker to manipulate calculations to extract approximately $1M. | unconfirmed |
| C125 | 2022-11-07 | MooCAKECTX | Token & Share Accounting | MooCAKECTX on BSC was exploited via a flashloan attack targeting the reward settlement logic, where the attacker borrowed 50,000 CAKE, pledged twice in the same transaction without… | explicit |
| C250 | 2024-06-02 | Velocore V2 | Token & Share Accounting | Velocore V2 was exploited for ~$6.8M when a fee rate calculation allowed values exceeding 100%. The attacker used a flash loan to shrink the pool and trigger LP token underflow… | explicit |
| C289 | 2025-01-13 | Mosca2 | Token & Share Accounting | Mosca2's join() function was a balance multiplier due to composable logic flaws. The function attempted to top-up a member's balance but instead allowed permissionless balance… | unconfirmed |
| C304 | 2025-04-26 | Impermax V3 | Token & Share Accounting | Impermax V3 on Base was exploited for $300K via fee accounting mismatch in collateral valuation. Attacker manipulated LP pool price ticks, accumulated fees, then overborrowed against… | PoC code |
| C342 | 2026-01-05 | TMX TRIBE | Token & Share Accounting | On January 5-6, 2026, attacker exploited TMX TRIBE perpetual futures (Arbitrum/Optimism) via flawed AUM calculation ignoring USDG liabilities. Repeated mint-stake-swap loops allowed… | unconfirmed |
| C409 | 2026-08-24 | PacaSwap DEX | Token & Share Accounting | An attacker exploited an arithmetic flaw in Tessellation’s metagraph fee-transaction accounting. A specially constructed batch of fee transactions caused an intermediate subtraction to… | unconfirmed |
| C430 | 2026-10-19 | AlpsCon AI Trade Hub | Token & Share Accounting | AlpsCon AI Trade Hub’s V7–V9 contracts incorrectly applied accumulated historical profit-per-share values to balances imported from preceding versions, allowing newly deposited funds… | explicit |
| C437 | 2026-11-14 | Kava Lend | Token & Share Accounting | attackers exploited an arithmetic flaw in Kava Lend's BUSD market that allowed its supply interest index to increase approximately 243,000-fold when calculated against an extremely… | unconfirmed |
| C451 | 2026-12-19 | Panoptic V2 | Token & Share Accounting | Panoptic V2 was exploited through a discrepancy between estimated and collected trading fees in its options settlement mechanism. According to SlowMist, the inconsistent fee accounting… | unconfirmed |

## RE01 — Classic Reentrancy

Card: [`RE01-classic-reentrancy.md`](../../blind/patterns/RE01-classic-reentrancy.md) · primary cases: 33 · direct flash-loan evidence: 17

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C001 | 2016-06-17 | The DAO | Reentrancy | The DAO hack of June 17, 2016 was the first major Ethereum reentrancy attack. Attacker recursively called splitDAO before balance updates, extracting 3.6M ETH (~$60M). | unconfirmed |
| C015 | 2020-09-10 | Coral | Reentrancy | The wRAM token contract had a reentrancy vulnerability in the buyram function. When wram::buyram was called multiple times simultaneously, the asynchronous call to eosio::buyram caused… | unconfirmed |
| C019 | 2020-11-12 | Akropolis | Reentrancy | Akropolis lost $2 million in DAI from its yCurve and sUSD pools. The attacker used a flash loan to exploit a bug in the SavingsModule smart contract where the deposit logic minted… | explicit |
| C020 | 2020-11-17 | Origin Protocol | Reentrancy | at 00:47:19 UTC an attacker exploited a flash-loan-funded reentrancy in OUSD VaultCore's mint function to inflate totalSupply. The contract failed to validate the transferred-in asset… | explicit |
| C036 | 2021-05-14 | flash.sx / vaults.sx | Reentrancy | A reentrancy vulnerability in vaults.sx's flashloan contract allowed an attacker to recursively extract 1.18M EOS and 462K USDT. The attacker distributed funds across 246 accounts… | explicit |
| C039 | 2021-05-28 | BurgerSwap | Reentrancy | BurgerSwap exploited May 28, 2021 for $7.2M in BURGER, WBNB, and USDC. Missing code line in Uniswap V2 fork enabled reentrancy. Attacker created a fake token to manipulate price, then… | explicit |
| C058 | 2021-08-17 | SurgeBNB | Reentrancy | SurgeBNB suffered a reentrancy attack funded by a 10,000 BNB flash loan. The sell function updated balances after external calls, letting attacker repeatedly withdraw value. | explicit |
| C062 | 2021-09-03 | Siren | Reentrancy | the SIREN protocol on Polygon was exploited via reentrancy in withdrawCapital, allowing repeated withdrawals before balance updates. The attacker drained ~$3.5M across multiple AMM… | unconfirmed |
| C073 | 2021-12-21 | Gamma | Reentrancy | Visor Finance's staking contract was exploited via reentrancy in the delegateTransferERC20 interface. Attackers recursively called the withdrawal function before state updates were… | unconfirmed |
| C127 | 2022-11-10 | DFX V2 | Reentrancy | DFX Finance V2 was exploited for $4.3 million (plus $3.2M via MEV) through a reentrancy vulnerability in the flash function introduced in V2. The contract failed to prevent reentrant… | explicit |
| C137 | 2023-01-17 | Midas Capital | Reentrancy | On January 15-17, 2023 Midas Capital's Jarvis Polygon pool was exploited via a flashloan-enabled reentrancy attack targeting a recently-added collateral token, draining $660,000 of… | explicit |
| C139 | 2023-02-02 | Orion Pools | Reentrancy | Orion Protocol on BSC and Ethereum was exploited via reentrancy in swapThroughOrionPool. Attacker created a fake token (ATK) and used reentrancy to hijack deposit logic, extracting $3M. | unconfirmed |
| C155 | 2023-04-04 | Sentiment | Reentrancy | Sentiment on Arbitrum lost ~$1M due to reentrancy in integrated Balancer; attacker used flashloan price manipulation to drain funds. Sentiment recovered 90% ($900K+) within days… | explicit |
| C158 | 2023-04-11 | Paribus | Reentrancy | Paribus was exploited through a reentrancy vulnerability in a Compound V2 fork, where the transfer occurred before storage updates. An attacker used flash loans and the reentrant… | explicit |
| C179 | 2023-07-11 | Libertify | Reentrancy | A reentrancy vulnerability in LibertiVault's deposit function allowed attackers to mint excess shares by re-entering before totalSupply was updated. The attacker used flash loans to… | explicit |
| C188 | 2023-08-09 | Earning.Farm | Reentrancy | Earning.Farm (yield farming platform on Ethereum) was exploited for approximately $528,000-$540,000 via a reentrancy vulnerability in the withdraw() function where flawed share-burning… | PoC code |
| C193 | 2023-09-16 | uniclyNFT | Reentrancy | A reentrancy vulnerability in uniclyNFT's PointFarm contract allowed an attacker to repeatedly call the deposit() function without proper state updates. The attacker minted rewards… | unconfirmed |
| C204 | 2023-12-13 | Peapods Finance | Reentrancy | Peapods Finance's WeightedIndex contract suffered a reentrancy attack exploited via flashloan mechanisms. The attacker extracted PEAS tokens from the protocol; the hacker (white-hat)… | explicit |
| C205 | 2023-12-16 | GoodDollar | Reentrancy | GoodDollar's reserve contract contained a reentrancy vulnerability that allowed an attacker to repeatedly call withdraw functions before state updates completed. The Protocol Guardians… | PoC code |
| C206 | 2023-12-16 | NFT Trader | Reentrancy | NFT Trader's old smart contracts contained reentrancy vulnerabilities that allowed attackers to drain NFT collateral. Multiple actors exploited the flaw to steal 13 Mutant Apes, 37… | unconfirmed |
| C216 | 2024-01-25 | Nebula Revelation | Reentrancy | Nebula Revelation's staking contract on Optimism was exploited via a reentrancy vulnerability. The attacker used a self-destructing contract to complete all malicious operations within… | unconfirmed |
| C224 | 2024-02-19 | RuggedArt | Reentrancy | A reentrancy vulnerability in the RuggedArt contract allowed attackers to manipulate contract state during transaction execution and drain funds through unsafe external calls. | unconfirmed |
| C227 | 2024-02-28 | Smoofs | Reentrancy | A reentrancy vulnerability in the Smoofs staking contract allowed attackers to drain funds through unsafe external calls that enabled state to be manipulated during transaction… | unconfirmed |
| C235 | 2024-04-12 | Sumer.money | Reentrancy | SumerMoney (a Compound fork) on Base was exploited via reentrancy vulnerability. An attacker used a flashloan and reentrancy call to manipulate exchange rates and redeem collateral at… | explicit |
| C253 | 2024-07-02 | MintRisesPrices | Reentrancy | MintRisesPrices on BNB Chain suffered a reentrancy attack where the attacker repeatedly entered and exited mint and burn functions in a single transaction, manipulating pricing… | unconfirmed |
| C265 | 2024-09-02 | Pythia | Reentrancy | Pythia Finance's algorithmic stablecoin protocol was exploited for approximately $53,000 via a reentrancy vulnerability in the claim rewards function. The attacker repeatedly called… | unconfirmed |
| C283 | 2024-12-10 | Clober Liquidity Vault | Reentrancy | Clober Liquidity Vault on Base was exploited for ~$501K via reentrancy in the Rebalancer contract's _burn function. The attacker used a malicious contract and 267.4 ETH flashloan to… | explicit |
| C285 | 2024-12-17 | GemPad | Reentrancy | GemPad's token launchpad was exploited via reentrancy in the collectFees function across Ethereum, Base, and BNB Chain. Attacker stole $1.9 million from multiple liquidity locker… | unconfirmed |
| C286 | 2024-12-27 | Bizness | Reentrancy | Standing on Bizness protocol on Base was exploited via a reentrancy vulnerability in its contract logic. The attacker repeatedly called functions before state was properly updated… | unconfirmed |
| C292 | 2025-02-21 | StepHeroNFTs | Reentrancy | The StepHeroNFTs claimReferral function was vulnerable to reentrancy, allowing an attacker to repeatedly trigger transfers before state updates. The attacker drained approximately 90K… | unconfirmed |
| C293 | 2025-02-22 | Unverified_35bc | Reentrancy | An unverified smart contract on BSC was exploited via reentrancy, where the attacker repeatedly triggered a function that transferred funds before updating state. | unconfirmed |
| C317 | 2025-07-09 | GMX V1 EVM | Reentrancy | GMX V1 perpetuals on Arbitrum suffered a $42M exploit through reentrancy in executeDecreaseOrder(). Attacker exploited the assumption that _account is an EOA, using a contract to… | PoC code |
| C320 | 2025-07-15 | Arcadia V2 | Reentrancy | Arcadia V2 RebalancerSpot was exploited through an unvalidated router address parameter. Attacker registered a malicious router, flash-loaned $1.5B from Morpho Blue, bypassed health… | explicit |

## RE02 — Cross-Function / Cross-Contract Reentrancy

Card: [`RE02-cross-function-cross-contract-reentrancy.md`](../../blind/patterns/RE02-cross-function-cross-contract-reentrancy.md) · primary cases: 4 · direct flash-loan evidence: 2

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C101 | 2022-05-01 | Rari Capital | Reentrancy | Rari Capital's Fuse lending pools were exploited via a reentrancy vulnerability in exitMarket() when an attacker used a Balancer flashloan to deposit collateral, then recursively… | explicit |
| C110 | 2022-07-10 | Omni | Reentrancy | Omni, an NFT money market, was exploited via reentrancy across two functions lacking reentrancy guards and not following the checks-effects-interactions pattern. The attacker used NFTs… | PoC code |
| C117 | 2022-10-04 | Sovryn | Reentrancy | Sovryn's legacy Lend/Borrow pool was exploited via cross-contract reentrancy in closeWithDeposit. Attacker manipulated iToken price through fallback functions triggered by RBTC/rUSDT… | unconfirmed |
| C230 | 2024-03-20 | Dolomite | Access Control | An old Dolomite DEX contract on Ethereum (deployed 2019) was exploited via a reentrancy vulnerability. The attacker bypassed the noEntry reentrancy guard by calling the callFunction… | unconfirmed |

## RE03 — Read-Only Reentrancy

Card: [`RE03-read-only-reentrancy.md`](../../blind/patterns/RE03-read-only-reentrancy.md) · primary cases: 4 · direct flash-loan evidence: 3

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C141 | 2023-02-10 | dForce Lending | Reentrancy | An attacker exploited read-only reentrancy in dForce's Curve vault integration on Arbitrum and Optimism. During asset withdrawal, the attacker called back into the protocol to… | PoC code |
| C167 | 2023-06-12 | Sturdy V1 | Reentrancy | Sturdy Finance was drained of ~$800K via a flashloan-funded read-only reentrancy attack on Balancer pools during oracle checks, inflating B-stETH-STABLE prices. | explicit |
| C181 | 2023-07-21 | Conic Finance | Reentrancy | Conic Finance exploited twice on July 21, 2023 for ~$4.2M ($3.3M ETH Omnipool, $934K crvUSD Omnipool) via read-only reentrancy in CurveLPOracleV2. Price manipulation extracted value… | PoC code |
| C183 | 2023-07-25 | EraLend | Reentrancy | EraLend on zkSync suffered a read-only reentrancy attack in code borrowed from SyncSwap, where an attacker repeatedly called a vulnerable function to manipulate asset prices via the… | unconfirmed |

## RE04 — Callback / ERC-777 / Token-Hook Reentrancy

Card: [`RE04-callback-token-hook-reentrancy.md`](../../blind/patterns/RE04-callback-token-hook-reentrancy.md) · primary cases: 20 · direct flash-loan evidence: 7

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C005 | 2018-10-07 | SpankChain | Reentrancy | SpankChain payment channel hub was exploited via a reentrancy vulnerability on October 6, 2018. An attacker created a malicious token contract masquerading as an ERC20, with a transfer… | PoC code |
| C010 | 2020-04-18 | Uniswap V1 | Reentrancy | An attacker exploited a reentrancy vulnerability in Uniswap V1's imBTC liquidity pool using ERC777's callback mechanism. By calling deposit, triggering the ERC777 callback before… | unconfirmed |
| C011 | 2020-04-19 | dForce Lending | Reentrancy | dForce/Lendf.Me was exploited via ERC777 reentrancy; attacker repeatedly supplied and withdrew tokens before balance updates, stealing $25M. Funds were recovered by law enforcement and… | unconfirmed |
| C044 | 2021-06-20 | Polydex | Reentrancy | A reentrancy vulnerability in the PLX Locker smart contract exploiting ERC777 token callbacks allowed an attacker to recursively call withdraw functions and drain 500K worth of assets… | unconfirmed |
| C049 | 2021-07-13 | DeFiPie | Reentrancy | On July 12-13, 2021, DeFiPie (now pieLABS) was exploited via a reentrancy vulnerability combined with an overborrowing flaw. The attacker created a malicious token contract with a… | unconfirmed |
| C061 | 2021-08-30 | CREAM Lending | Reentrancy | CREAM Finance suffered a reentrancy attack losing 418M AMP tokens and 1,308 ETH (~$18.8M). Using a 500 ETH flash loan as seed capital, the attacker exploited a reentrancy vulnerability… | explicit |
| C071 | 2021-12-18 | Grim Finance | Reentrancy | Grim Finance's GrimBoostVault lacked reentrancy guards. Attackers exploited this via nested calls during safeTransferFrom to accumulate false collateral through repeated deposits. | unconfirmed |
| C084 | 2022-03-05 | Bacon Protocol | Reentrancy | Bacon Protocol NFT mortgage lending platform was exploited via reentrancy in the lend() function. The contract used ERC777 without considering callback security, allowing an attacker… | unconfirmed |
| C087 | 2022-03-13 | Paraluni Masterchef | Reentrancy | Paraluni MasterChef lost $1.7M on March 13, 2022 to a flashloan-funded reentrancy attack. Attacker borrowed 157K USDT and 157K BUSD via PancakeSwap, exploited depositByAddLiquidity's… | explicit |
| C088 | 2022-03-15 | Agave | Reentrancy | On Gnosis Chain, attackers exploited xDAI's non-standard _callAfterTransfer() callback reentrancy; using flashloans to stack borrows before balance updates, they withdrew amounts far… | explicit |
| C089 | 2022-03-15 | Hundred Finance | Reentrancy | On March 15-16, 2022, an attacker exploited a reentrancy vulnerability in Hundred Finance's callback handling to borrow $6 million across multiple markets. The attacker deposited ~$2M… | unconfirmed |
| C095 | 2022-03-27 | Revest Finance | Reentrancy | Revest Finance was exploited via ERC1155 reentrancy when the fnftId counter was incremented after the external callback. The attacker re-entered the mint function to create multiple… | unconfirmed |
| C097 | 2022-03-31 | Ola Finance | Reentrancy | Voltage Finance on Fuse was drained of ~$4.67M via a reentrancy attack. The attacker funded a flash loan, borrowed against collateral, then used ERC677's transfer callback to reenter… | explicit |
| C121 | 2022-10-26 | N00dleSwap | Reentrancy | N00dleSwap on Ethereum was exploited via a reentrancy vulnerability in the token's ERC777 callback mechanism, allowing an attacker to drain approximately $29K in tokens by reentering… | unconfirmed |
| C135 | 2022-12-29 | Jaypeggers | Reentrancy | Jaypeggers (JAY token) on Ethereum was exploited through a reentrancy vulnerability. The buyJay function lacked proper validation and allowed the attacker to insert a malicious… | unconfirmed |
| C255 | 2024-07-15 | Minterest | Reentrancy | An attacker flash loaned USDY tokens, triggering a reentrancy attack during the transfer fallback function. Exchange rate updates executed immediately after borrow operations, allowing… | explicit |
| C260 | 2024-07-31 | Terra 2.0 | Reentrancy | A June 2024 upgrade to Terra Phoenix reintroduced an unpatched ibc-go 7.3.x fork, reintroducing a reentrancy bug in ibc-hooks timeout callback. An attacker exploited this to mint… | unconfirmed |
| C266 | 2024-09-03 | Penpie | Reentrancy | Penpie was drained of ~$27M via a reentrancy attack. The attacker created malicious SY tokens mimicking Pendle yield tokens and exploited missing reentrancy protection in… | unconfirmed |
| C385 | 2026-05-24 | Fractal Protocol | Reentrancy | Fractal Protocol's USDF vault on Arbitrum was drained of 13,700 USDC.e via re-entrant flashloan attack. The attacker looped through Balancer V2 batchSwap callbacks to recursively call… | explicit |
| C404 | 2026-07-30 | Set Protocol | Reentrancy | Set Protocol was exploited for ~$9.6K via reentrancy in Index Coop's ExchangeIssuance contract. Attacker supplied malicious manager pre-issue hook that inflated positionMultiplier… | unconfirmed |

## RE05 — Compiler / Reentrancy-Guard Bug

Card: [`RE05-compiler-reentrancy-guard-bug.md`](../../blind/patterns/RE05-compiler-reentrancy-guard-bug.md) · primary cases: 1 · direct flash-loan evidence: 1

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C185 | 2023-07-30 | Curve DEX | Reentrancy | multiple Curve Finance pools were exploited via a Vyper 0.2.15/0.2.16/0.3.0 compiler bug in reentrancy guards. Attackers stole ~$61.7M across pETH-ETH, alETH-ETH, msETH-ETH, and… | PoC code |

## IV01 — Missing Input / Parameter Validation

Card: [`IV01-missing-input-validation.md`](../../blind/patterns/IV01-missing-input-validation.md) · primary cases: 44 · direct flash-loan evidence: 2

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C021 | 2020-11-22 | Pickle | Input Validation | Pickle's ControllerV4.swapExactJarForJar function lacked jar whitelisting, allowing an attacker to create fake jars and siphon 19.76M DAI from the pDAI jar via missing input validation. | unconfirmed |
| C024 | 2021-02-09 | Growth DeFi | Input Validation | On 8 February 2021 an attacker created a worthless rAXZZ token and a GRO/rAXZZ Uniswap pool, then used the single-asset deposit feature of Growth DeFi's stkGRO/rAAVE farming contract… | unconfirmed |
| C042 | 2021-06-07 | 88mph | Input Validation | A critical initialization bug in the 88mph NFT contract allowed anyone to call initialize() multiple times, enabling arbitrary contract owner takeover and unrestricted NFT minting. An… | unconfirmed |
| C046 | 2021-06-25 | xWin Finance | Input Validation | A flashloan attacker exploited invalid slippage control logic in xWin's reward distribution system, which did not properly validate transaction slippage limits. The attacker obtained a… | explicit |
| C057 | 2021-08-15 | Ref Finance | Input Validation | On August 14-15, 2021, Ref Finance was exploited when a faulty security hotfix failed to properly validate and debit users' LP token balances when removing liquidity from pools. This… | unconfirmed |
| C067 | 2021-10-18 | Glide Finance | Input Validation | Attacker exploited a fee parameter error in Glide Finance's contract. The team had changed a fee parameter post-audit from 1,000 to 10,000 but failed to update the corresponding value… | unconfirmed |
| C076 | 2022-01-18 | Multichain | Input Validation | Multichain's token contracts for WETH, PERI, OMT, WBNB, MATIC, and AVAX lacked proper validation of ERC20 permit() function calls. An attacker exploited this vulnerability to steal… | unconfirmed |
| C077 | 2022-01-28 | Qubit | Input Validation | On January 27-28, 2022 an attacker drained $80 million from Qubit Finance's QBridge cross-chain bridge by calling the deposit function with a zero address token and no ETH, exploiting… | unconfirmed |
| C079 | 2022-02-06 | Meter | Input Validation | On February 5-6, 2022, Meter's bridge was exploited via missing validation on an alternative deposit function variant. Attacker called the function directly with arbitrary amounts… | unconfirmed |
| C083 | 2022-03-03 | Treasure | Input Validation | Treasure marketplace's buyItem() function failed to validate token types, allowing attackers to purchase NFTs by specifying incorrect ERC721/ERC1155 amounts for free. | unconfirmed |
| C085 | 2022-03-09 | Fantasm Finance | Input Validation | Fantasm Finance's mint function validated msg.value instead of the actual FTM amount transferred, allowing attackers to mint XFTM without collateral. The attacker drained the reserve… | unconfirmed |
| C093 | 2022-03-23 | Cashio | Input Validation | Cashio's infinite-mint bug arose from two missing account-validation checks in the collateral deposit path, letting attackers use fake tokens as Saber LP collateral. ~2 billion CASH… | unconfirmed |
| C119 | 2022-10-21 | Bond Protocol | Input Validation | attacker deployed counterfeit bond tokens on Bond Protocol's OlympusDAO market and redeemed them for legitimate OHM collateral, draining $300K before returning funds hours later… | unconfirmed |
| C122 | 2022-10-27 | Team Finance | Input Validation | Team Finance's migrate function, which moves locked LP positions from Uniswap v2 to v3, never validated that token and pair parameters matched the caller's lock. On 27 October 2022, an… | unconfirmed |
| C124 | 2022-11-02 | Skyward Finance | Input Validation | Skyward Finance was exploited on November 2, 2022 when missing input validation in treasury redemption logic allowed attacker to redeem 1.08M $NEAR (~$3M) in a single transaction… | unconfirmed |
| C128 | 2022-11-16 | SheepFarm | Input Validation | SheepFarm gaming token on BSC was exploited via a register function that failed to update user timestamps after registration, allowing an attacker to call it multiple times to increase… | unconfirmed |
| C129 | 2022-11-18 | Polynomial | Input Validation | Polynomial Protocol on Optimism suffered a missing input validation vulnerability. The flaw affected a select number of users in a contract variant not used for all functionality. The… | unconfirmed |
| C131 | 2022-12-05 | RFB | Input Validation | RFB protocol on BSC was exploited through predictable random number generation. The attacker predicted the random numbers used by the protocol's randomness mechanism, allowing them to… | unconfirmed |
| C138 | 2023-01-17 | OmniEstate | Input Validation | the OMNI Real Estate Token (ORT) staking pool on BSC was exploited due to insufficient parameter validation. The StakingPool contract's _Check_reward function returned an incorrect… | unconfirmed |
| C156 | 2023-04-10 | SushiSwap | Input Validation | SushiSwap's RouteProcessor2 contract was exploited due to missing validation of route parameters across Ethereum, BSC, Arbitrum, and Optimism. Attacker created malicious routes… | unconfirmed |
| C197 | 2023-10-29 | Astrid Finance | Input Validation | On October 28-29, 2023, Astrid Finance on Ethereum was exploited for $228K via missing input validation on withdraw() parameters. Attacker manipulated _restakedTokenAddress to create… | unconfirmed |
| C208 | 2023-12-20 | Transit Finance | Input Validation | Transit Finance's router contract failed to validate swap pool paths provided by users. An attacker supplied a forged pool address in the path parameter, causing the router to transfer… | unconfirmed |
| C213 | 2024-01-16 | Bungee | Input Validation | Socket's Bungee bridge aggregator was exploited on January 16, 2024 when missing validation of the swapExtraData parameter allowed over 700 users to lose $3.3M via injected… | unconfirmed |
| C223 | 2024-02-16 | ParticleTrade | Input Validation | ParticleTrade suffered an exploit due to unverified user input validation, allowing attackers to manipulate contract state and steal funds. | unconfirmed |
| C239 | 2024-04-23 | Magpie Protocol | Input Validation | Magpie Protocol's MagpieRouterV2 was exploited for $129K affecting 221 wallets. The router validated selector presence but not position, allowing attackers to embed selectors in call… | unconfirmed |
| C241 | 2024-04-24 | YIEDL | Input Validation | the YIEDL protocol on BSC was exploited via insufficient input validation on the dataList parameter in the redeem function. An attacker bypassed redemption share requirements by… | unconfirmed |
| C261 | 2024-08-01 | Convergence | Input Validation | Convergence Finance lost $212K worth of CVG tokens when input validation was missing from the claimMultipleStaking function. The attacker passed an arbitrary malicious contract address… | unconfirmed |
| C267 | 2024-09-11 | Omnipus | Input Validation | Omnipus presale contracts were exploited for approximately $30,000 when a commented-out check in OAppSender.sol's payNative() function allowed attackers to bypass validation. The… | unconfirmed |
| C271 | 2024-09-23 | Bankroll Network | Input Validation | Bankroll Network's token sale contract lacked validation on the _customerAddress parameter, allowing attackers to manipulate profitPerShare_ calculations and extract dividends without… | unconfirmed |
| C276 | 2024-11-11 | DeltaPrime | Input Validation | DeltaPrime was exploited across Arbitrum and Avalanche when an attacker created a malicious trading pair, used it to convert borrowed collateral into fake reward tokens, and withdrew… | unconfirmed |
| C277 | 2024-11-15 | ThalaSwap | Input Validation | an attacker exploited missing balance validation in Thala's v1 farming contracts to unstake $25.5M in LP tokens without owning them. Thala recovered $25M within 6 hours through… | unconfirmed |
| C308 | 2025-05-27 | Usual USD0 | Input Validation | Usual USD0++ Investment vault lost $43K on May 27, 2025 via an arbitrage exploit. Attacker abused a capped unwrapping mechanism lacking proper validation while depositing into the… | unconfirmed |
| C315 | 2025-06-25 | Silo Finance | Input Validation | Silo Finance lost $546,000 when an experimental leverage contract was mistakenly deployed to mainnet. Attacker exploited unchecked borrow() return values, using a malicious token… | unconfirmed |
| C366 | 2026-04-13 | Dango | Input Validation | Dango Protocol was exploited for $1.9M via missing validation on donation amounts. Attackers donated negative amounts to manipulate protocol balances, cashing out $410K before the team… | unconfirmed |
| C368 | 2026-04-20 | Juicebox V3 | Input Validation | Juicebox V3 REVLoans was exploited for 21.77 ETH (~$52,000). Attacker exploited unvalidated source struct in borrowFrom to forge accounting context; by matching forged and destination… | unconfirmed |
| C370 | 2026-04-22 | Kipseli | Input Validation | an MEV bot exploited Kipseli's PropAMM Router on Base via a denomination/decimals mismatch in the quote logic, swapping 0.04 WETH for 0.926 cbBTC worth ~$72.35K. | unconfirmed |
| C374 | 2026-05-01 | Bisq | Input Validation | Bisq v1 was exploited via missing validation on negative miner fee values in trade protocol. Modified client allowed attacker to pull value from multisig outputs; ~11 BTC stolen from… | unconfirmed |
| C399 | 2026-07-23 | Lien | Input Validation | On July 23-24, 2026, Lien Finance on Ethereum suffered a $542,000 exploit when an attacker bypassed the burn-before-swap logic in the GeneralizedDotc contract. The attacker minted… | unconfirmed |
| C400 | 2026-07-25 | Projekt | Input Validation | Projekt reward vault attacked July 25, 2026 for $560K via flashloan exploit. Attacker flash-loaned 14K WETH from Morpho to create fake purchase records in the unvalidated trackPurchase… | explicit |
| C431 | 2026-10-22 | WAX Multi-Chain Bridge | Input Validation | WAX’s eth.token::withdraw function failed to validate that max_fee was nonnegative. By setting max_fee = -quantity, the attacker reduced the total account debit to zero while retaining… | unconfirmed |
| C434 | 2026-11-08 | ACryptoS | Input Validation | attackers exploited a missing input validation check in ACryptoS's concentrated-liquidity vaults across Arbitrum, BSC, Polygon, Base, and Optimism, stealing approximately $665,429 from… | unconfirmed |
| C438 | 2026-11-18 | K3 Capital | Input Validation | Attackers exploited missing input validation in K3 Capital's sBOLD vault swap function, which accepted caller-supplied 1inch swap calldata without verifying that the approved… | unconfirmed |
| C445 | 2026-12-06 | Aquarius Stellar | Input Validation | six Aquarius pools containing Ultra Stellar yield tokens were exploited through a combination of missing swap input validation and incorrect token transfer handling. An oversized… | unconfirmed |
| C447 | 2026-12-17 | Flex | Input Validation | A missing validation check in Flex's exit router allowed an MEV bot to bypass the curator vault's liquidity buffer and trigger collateral redemptions in the ysyBOLD/USDC lending… | unconfirmed |

## IV02 — User-Supplied Path / Route Validation

Card: [`IV02-user-supplied-path-route.md`](../../blind/patterns/IV02-user-supplied-path-route.md) · primary cases: 9 · direct flash-loan evidence: 3

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C080 | 2022-02-08 | Superfluid | Input Validation | Superfluid (money streaming protocol on Polygon) suffered an exploit of approximately $8.7 million via a vulnerability in the CTX (context) validation mechanism where the attacker… | unconfirmed |
| C116 | 2022-10-02 | Transit Swap | Input Validation | an attacker exploited a missing payer check in Transit Swap's claimTokens function, pulling tokens from any wallet with an approval to the contract across Ethereum and BSC. Transit… | unconfirmed |
| C221 | 2024-02-01 | Affine Protocol | Input Validation | The Affine Protocol's flashloan callback failed to validate userData parameters from untrusted sources. Attackers exploited this to trigger the upgrade path and steal collateral assets. | explicit |
| C233 | 2024-03-28 | PrismaLST | Input Validation | Prisma Finance was exploited on March 28, 2024 via a flash loan attack on MigrateTroveZap. The onFlashLoan callback lacked origin validation, allowing the attacker to spoof migration… | explicit |
| C237 | 2024-04-19 | Hedgey | Input Validation | Hedgey Finance drained for $44.7M (USDC, NOBL, MASA, BONUS) from Arbitrum and Ethereum vaults. Attacker exploited missing validation in createLockedCampaign, using flashloans to bypass… | explicit |
| C324 | 2025-08-30 | Cozy V2 | Input Validation | Cozy Finance lost $427K on August 29, 2025 on Optimism when completeWithdraw function lacked caller verification, letting attacker complete withdrawals using only a user's redemption… | unconfirmed |
| C353 | 2026-03-11 | DBXen | Input Validation | DBXen's ERC2771 meta-transaction implementation had an identity confusion bug where burnBatch() used _msgSender() to identify the actual user but onTokenBurned() used msg.sender() to… | unconfirmed |
| C383 | 2026-05-20 | RetoSwap | Input Validation | RetoSwap (Haveno fork on Monero) failed to verify ACK message sources. Attackers registered attacker-controlled addresses as arbitrators for multisig wallets, stealing $2.7M from… | unconfirmed |
| C398 | 2026-07-21 | FlashTrade | Input Validation | Flash Trade's Solana perpetuals exchange suffered a $98K unauthorized withdrawal when an attacker exploited an incomplete validation path in MagicBlock's SDK. The ephemeral macro's… | unconfirmed |

## IV03 — Signature Verification Flaw

Card: [`IV03-signature-verification-flaw.md`](../../blind/patterns/IV03-signature-verification-flaw.md) · primary cases: 12 · direct flash-loan evidence: 0

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C078 | 2022-02-02 | Portal | Input Validation | attackers exploited Wormhole Portal by using a deprecated insecure signature verification function to mint 120,000 wrapped ETH on Solana without locking equivalent collateral on… | unconfirmed |
| C107 | 2022-06-08 | ApolloX | Input Validation | ApolloX on BSC was exploited when a hacker accumulated 255 signatures using a flaw in the Trading Rewards Contract and used them to withdraw 53 million APX tokens from the Withdrawal… | unconfirmed |
| C143 | 2023-02-15 | Multichain | Input Validation | the AnyswapV4Router contract of Multichain was exploited via a front-running attack. The attacker exploited a lack of signature verification in the permit mechanism to front-run the… | unconfirmed |
| C192 | 2023-09-06 | GMBL.COMPUTER | Input Validation | hours after launch, GMBL.COMPUTER on Arbitrum was exploited when the off-chain signature server issued valid signatures for spoofed referral claims without verifying deposits, draining… | unconfirmed |
| C210 | 2023-12-31 | Orbit Bridge | Input Validation | Orbit Bridge was drained for ~$81.5M across its Ethereum vault when 7 of 10 multisig signer private keys were compromised, enabling fraudulent withdrawal signatures. | unconfirmed |
| C291 | 2025-02-18 | Cardex | Input Validation | Cardex (fantasy trading card game on Abstract layer-2) suffered a session key compromise affecting approximately 9,000 wallets when a session signer private key was exposed on the… | unconfirmed |
| C384 | 2026-05-23 | Mure | Input Validation | Mure's MureDistribution proxy on Ethereum was drained in a single transaction on 21 May 2026 after a caller-controlled signer address was passed to SignatureChecker, causing it to fall… | unconfirmed |
| C393 | 2026-06-25 | Lixir Finance | Input Validation | Lixir Finance vaults were exploited via insufficient nonce validation in permit() function. Attacker reused a single non-owner signature across 41 calls on six vault clones to gain… | unconfirmed |
| C396 | 2026-07-13 | Lumi Finance | Input Validation | Lumi Finance on Arbitrum lost ~$270K through Sodium smart account ERC-1271 validation flaws. The exploit required two bugs: (1) Sodium accepted attacker-controlled contracts as valid… | unconfirmed |
| C420 | 2026-09-16 | Nimiq | Input Validation | Nimiq’s Polygon swap contracts served as OpenGSN forwarders while relying on their own preRelayedCall path to authenticate requests rather than independently verifying the user’s… | unconfirmed |
| C435 | 2026-11-10 | Curve Finance (CowSwapBurner) | Input Validation | an attacker exploited a signature verification flaw in Curve Finance's CowSwapBurner contract on Ethereum, stealing approximately $38,206 in accumulated DAO fee revenue. The contract's… | unconfirmed |
| C443 | 2026-12-05 | Bebop | Input Validation | an attacker exploited a flaw in Bebop's settlement contract signature-validation mechanism, enabling unauthorized transfers of approximately $5.3 million in assets belonging to two… | unconfirmed |

## IV04 — Signature Replay

Card: [`IV04-signature-replay.md`](../../blind/patterns/IV04-signature-replay.md) · primary cases: 2 · direct flash-loan evidence: 0

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C175 | 2023-07-03 | AzukiDAO | Input Validation | On July 3-4, 2023, AzukiDAO's governance token claim contract was exploited via signature replay when the signatureClaimed mapping was never verified. The attacker replayed one valid… | unconfirmed |
| C406 | 2026-08-08 | Atomic Green | Input Validation | Atomic Green on Arbitrum was exploited via a signature replay vulnerability, resulting in a loss of approximately $29,984. Flagged by SlowMist with the exploiter address and… | unconfirmed |

## IV05 — Hash / Merkle / Proof Coverage

Card: [`IV05-hash-merkle-proof-coverage.md`](../../blind/patterns/IV05-hash-merkle-proof-coverage.md) · primary cases: 2 · direct flash-loan evidence: 0

| ID | Date | Protocol | Class | Mechanism | Flash loan |
|---|---|---|---|---|---|
| C323 | 2025-08-25 | Panoptic V1.1 | Input Validation | a critical hash-collision vulnerability was discovered in Panoptic V1.1's position fingerprinting scheme. The non-collision-resistant XOR-hashing would have allowed attackers to bypass… | unconfirmed |
| C371 | 2026-04-23 | Giddy | Input Validation | GiddyVaultV3 on Ethereum was exploited for $1.3M via incomplete EIP-712 signature coverage. Unvalidated parameters (aggregator, fromToken, toToken, amount) in SwapInfo structure… | unconfirmed |

