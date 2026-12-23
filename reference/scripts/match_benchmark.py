#!/usr/bin/env python3
"""Attach curated DeFiHackLabs reproductions to DeFi cases and build the benchmark.

Curated: every case_id -> upstream test path below was matched against the PoC
source (protocol, incident month, attack mechanism) and selected from
pre-exploit fork candidates. Matching is explicit, not heuristic.

Usage: python3 scripts/match_benchmark.py
Requires: data/code_cases.json, data/dfhl_tree.json
Writes:   data/code_cases.json (poc fields),
          benchmark/manifest.json,
          benchmark/dfhl_pocs/<YYYY-MM>/<file>.sol (copied from upstream, Apache-2.0)
"""
import json, os, re, shutil, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from build_cases import PRIMARY, TAGS, flash_loan_evidence  # noqa: E402

RAW = "https://raw.githubusercontent.com/SunWeb3Sec/DeFiHackLabs/main/"

# Curated mapping: case ID -> upstream path (src/test/YYYY-MM/Name.sol).
# 86 cases spanning all four classes and 21 of the 22 pattern cards.
CURATED = {
    # Access Control (33)
    "C191": "src/test/2023-09/DAppSocial_exp.sol",
    "C200": "src/test/2023-11/TrustPad_exp.sol",
    "C092": "src/test/2022-03/OneRing_exp.sol",
    "C274": "src/test/2024-11/CoW_exp.sol",
    "C365": "src/test/2026-04/SubQuerySettings_exp.sol",
    "C424": "src/test/2026-10/MakerDAOFlipKeeper_exp.sol",
    "C112": "src/test/2022-08/ReaperFarm_exp.sol",
    "C225": "src/test/2024-02/SwarmMarkets_exp.sol",
    "C033": "src/test/2021-05/ValueDefi_exp.sol",
    "C377": "src/test/2026-05/Renegade_exp.sol",
    "C421": "src/test/2026-09/Startale_exp.sol",
    "C268": "src/test/2024-09/WXETA_exp.sol",
    "C063": "src/test/2021-09/DaoMaker_exp.sol",
    "C002": "src/test/2017-11/Parity_kill_exp.sol",
    "C375": "src/test/2026-05/SquidRouterModule_exp.sol",
    "C422": "src/test/2026-10/FlashLoopAdapter_exp.sol",
    "C249": "src/test/2024-05/MixedSwapRouter_exp.sol",
    "C236": "src/test/2024-04/ChaingeFinance_exp.sol",
    "C146": "src/test/2023-02/RevertFinance_exp.sol",
    "C258": "src/test/2024-07/Spectra_finance_exp.sol",
    "C035": "src/test/2021-05/RariCapital_exp.sol",
    "C159": "src/test/2023-04/MetaPoint_exp.sol",
    "C278": "src/test/2024-11/MainnetSettler_exp.sol",
    "C363": "src/test/2026-04/SquidMulticallAllowanceDrain_exp.sol",
    "C419": "src/test/2026-09/BonfireSwap_exp.sol",
    "C148": "src/test/2023-02/LaunchZone_exp.sol",
    "C242": "src/test/2024-04/PikeFinance_exp.sol",
    "C299": "src/test/2025-03/LeverageSIR_exp.sol",
    "C164": "src/test/2023-05/LocalTrader_exp.sol",
    "C388": "src/test/2026-05/TesseraSwap_exp.sol",
    "C108": "src/test/2022-06/Gym_2_exp.sol",
    "C178": "src/test/2023-07/ArcadiaFi_exp.sol",
    "C281": "src/test/2024-11/NFTG_exp.sol",
    # Token & Share Accounting (25)
    "C350": "src/test/2026-03/Curve_LlamaLend_exp.sol",
    "C199": "src/test/2023-11/OnyxProtocol_exp.sol",
    "C160": "src/test/2023-04/HundredFinance_2_exp.sol",
    "C182": "src/test/2023-07/Palmswap_exp.sol",
    "C032": "src/test/2021-05/Spartan_exp.sol",
    "C314": "src/test/2025-06/ResupplyFi_exp.sol",
    "C423": "src/test/2026-10/GoldPesa_exp.sol",
    "C288": "src/test/2025-01/Mosca_exp.sol",
    "C439": "src/test/2026-11/BiswapPoolV3_exp.sol",
    "C111": "src/test/2022-07/LPC_exp.sol",
    "C360": "src/test/2026-03/bce_exp.sol",
    "C313": "src/test/2025-06/BankrollNetwork_exp.sol",
    "C279": "src/test/2024-11/Matez_exp.sol",
    "C064": "src/test/2021-09/NowSwap_exp.sol",
    "C344": "src/test/2026-01/Truebit_exp.sol",
    "C222": "src/test/2024-02/DualPools_exp.sol",
    "C194": "src/test/2023-10/WiseLending_exp.sol",
    "C417": "src/test/2026-09/ZentraFinance_exp.sol",
    "C425": "src/test/2026-10/SetProtocol_exp.sol",
    "C209": "src/test/2023-12/ChannelsFinance_exp.sol",
    "C219": "src/test/2024-01/BarleyFinance_exp.sol",
    "C312": "src/test/2025-06/MetaPool_exp.sol",
    "C125": "src/test/2022-11/MooCAKECTX_exp.sol",
    "C430": "src/test/2026-10/AlpsCon_exp.sol",
    "C304": "src/test/2025-04/ImpermaxV3_exp.sol",
    # Reentrancy (15)
    "C155": "src/test/2023-04/Sentiment_exp.sol",
    "C158": "src/test/2023-04/Paribus_exp.sol",
    "C179": "src/test/2023-07/Libertify_exp.sol",
    "C188": "src/test/2023-08/EarningFram_exp.sol",
    "C193": "src/test/2023-09/uniclyNFT_exp.sol",
    "C205": "src/test/2023-12/GoodDollar_exp.sol",
    "C317": "src/test/2025-07/gmx_exp.sol",
    "C110": "src/test/2022-07/Omni_exp.sol",
    "C141": "src/test/2023-02/dForce_exp.sol",
    "C167": "src/test/2023-06/Sturdy_exp.sol",
    "C181": "src/test/2023-07/Conic_exp.sol",
    "C385": "src/test/2026-05/FractalProtocol_exp.sol",
    "C005": "src/test/2018-10/SpankChain_exp.sol",
    "C255": "src/test/2024-07/Minterest_exp.sol",
    "C185": "src/test/2023-07/Curve_exp02.sol",
    # Input Validation (13)
    "C021": "src/test/2020-11/Pickle_exp.sol",
    "C042": "src/test/2021-06/88mph_exp.sol",
    "C046": "src/test/2021-06/xWin_exp.sol",
    "C077": "src/test/2022-01/Qubit_exp.sol",
    "C079": "src/test/2022-02/Meter_exp.sol",
    "C122": "src/test/2022-10/TeamFinance_exp.sol",
    "C138": "src/test/2023-01/OmniEstate_exp.sol",
    "C116": "src/test/2022-10/TransitSwap_exp.sol",
    "C221": "src/test/2024-02/AffineDeFi_exp.sol",
    "C233": "src/test/2024-03/Prisma_exp.sol",
    "C393": "src/test/2026-06/LixirPermitDrain_exp.sol",
    "C420": "src/test/2026-09/Nimiq_exp.sol",
    "C175": "src/test/2023-07/AzukiDAO_exp.sol",
}

CHAIN_HINTS = {
    "mainnet": "mainnet", "ethereum": "mainnet", "eth": "mainnet", "etherscan": "mainnet",
    "bsc": "bsc", "bscscan": "bsc", "binance": "bsc",
    "polygon": "polygon", "polygonscan": "polygon",
    "arbitrum": "arbitrum", "arbiscan": "arbitrum",
    "avalanche": "avalanche", "snowtrace": "avalanche", "avax": "avalanche",
    "fantom": "fantom", "ftmscan": "fantom",
    "base": "base", "basescan": "base",
    "optimism": "optimism", "optimistic": "optimism",
    "linea": "linea", "lineascan": "linea",
    "celo": "celo", "gnosis": "gnosis", "scroll": "scroll",
    "moonriver": "moonriver", "mantle": "mantle", "citrea": "citrea",
}


def strip_comments(s):
    # Preserve // inside string literals (e.g. RPC URLs).
    def repl(m):
        return m.group(1) or ""
    return re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', repl, s, flags=re.S)


def resolve_ident(ident, src):
    mm = re.search(
        rf"(?:uint256|uint|uint32|int256|int|bytes32|string|constant|internal|public|private|\s)*"
        rf"\b{re.escape(ident)}\s*=\s*([^;]+);",
        src,
    )
    if not mm:
        return None
    return strip_comments(mm.group(1)).strip()


def parse_num(expr, src, depth=0):
    """Resolve a literal / identifier / simple arithmetic expression to an int."""
    expr = expr.strip()
    if not expr or depth > 4:
        return None
    if re.fullmatch(r"0x[0-9a-fA-F]{40,}", expr):
        return None

    def repl(m):
        raw = resolve_ident(m.group(1), src)
        if raw is None:
            return m.group(0)
        raw = raw.replace("_", "")
        if re.fullmatch(r"[0-9\s\+\-\*/\(\)]+", raw):
            return f"({raw})"
        return m.group(0)

    e = re.sub(r"\b([A-Za-z_]\w*)\b", repl, expr).replace("_", "")
    if not re.fullmatch(r"[0-9\s\+\-\*/\(\)]+", e):
        return None
    try:
        v = eval(e, {"__builtins__": {}}, {})
        return int(v) if isinstance(v, (int, float)) else None
    except Exception:
        return None


def resolve_chain(raw, src):
    raw = raw.strip()
    m = re.match(r'"([^"]+)"', raw)
    if m:
        val = m.group(1).lower()
        for key, chain in CHAIN_HINTS.items():
            if key in val:
                return chain
        return val
    low = raw.lower()
    defs = re.findall(rf'\b{re.escape(raw)}\s*=\s*"([^"]+)"', src)
    for d in defs:
        low += " " + d.lower()
    for key, val in CHAIN_HINTS.items():
        if key in low:
            return val
    return None


def parse_forks(src):
    src_nc = strip_comments(src)
    # also keep comments for hash discovery on lines without code? code has hashes
    forks = []
    for m in re.finditer(r"createSelectFork\s*\(([^;]{0,260}?)\)\s*;", src_nc):
        args = m.group(1)
        parts, depth, cur = [], 0, ""
        for ch in args:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            if ch == "," and depth == 0:
                parts.append(cur)
                cur = ""
            else:
                cur += ch
        if cur:
            parts.append(cur)
        chain_raw = parts[0] if parts else ""
        chain = resolve_chain(chain_raw, src_nc)
        block, tx = None, None
        if len(parts) > 1:
            second = parts[1].strip()
            hexes = re.findall(r"0x[0-9a-fA-F]{64}\b", second)
            if hexes:
                tx = hexes[0].lower()
            elif re.fullmatch(r"[A-Za-z_]\w*", second):
                val = resolve_ident(second, src_nc)
                if val and re.search(r'hex"(?:0x)?[0-9a-fA-F]{64}"', val):
                    hx = re.search(r'hex"(?:0x)?([0-9a-fA-F]{64})"', val)
                    tx = "0x" + hx.group(1).lower()
                elif val and re.search(r"0x[0-9a-fA-F]{64}\b", val):
                    tx = re.search(r"0x[0-9a-fA-F]{64}\b", val).group(0).lower()
                elif val:
                    block = parse_num(val, src_nc)
                else:
                    block = parse_num(second, src_nc)
            else:
                block = parse_num(second, src_nc)
        forks.append({"chain": chain, "block": block, "tx": tx})
    return forks


def main():
    cases = json.load(open(os.path.join(ROOT, "data/code_cases.json")))
    tree = json.load(open(os.path.join(ROOT, "data/dfhl_tree.json")))["tree"]
    upstream = {n["path"] for n in tree}

    clone = "/tmp/opencode/DeFiHackLabs"
    poc_dir = os.path.join(ROOT, "benchmark", "dfhl_pocs")
    if os.path.isdir(poc_dir):
        shutil.rmtree(poc_dir)
    os.makedirs(poc_dir, exist_ok=True)

    by_id = {c["id"]: c for c in cases}
    manifest = []
    for cid, upstream_path in CURATED.items():
        if cid not in by_id:
            raise SystemExit(f"CURATED contains unknown case ID {cid}")
        if upstream_path not in upstream:
            print("WARN missing in upstream tree:", cid, upstream_path)
        rel = upstream_path[len("src/test/"):]
        local_abs = os.path.join(poc_dir, rel)
        os.makedirs(os.path.dirname(local_abs), exist_ok=True)
        local_src = os.path.join(clone, upstream_path)
        if os.path.exists(local_src):
            shutil.copyfile(local_src, local_abs)
        else:
            req = urllib.request.Request(RAW + upstream_path,
                                         headers={"User-Agent": "defi-audit-playbook/1.0"})
            data = urllib.request.urlopen(req, timeout=30).read()
            open(local_abs, "wb").write(data)
        src = open(local_abs, errors="replace").read()
        forks = parse_forks(src)
        fork_blocks = [f["block"] for f in forks if f["block"]]
        chains = [f["chain"] for f in forks if f["chain"]]
        chain = chains[0] if chains else None
        block = min(fork_blocks) if fork_blocks else None
        tx = next((f["tx"] for f in forks if f["tx"]), None)
        fns = re.findall(r"function\s+(test\w*)\s*\(", src)
        c = by_id[cid]
        c["poc"] = upstream_path
        c["poc_local"] = f"benchmark/dfhl_pocs/{rel}"
        c["poc_verified"] = True
        c["poc_chain"] = chain
        c["poc_block"] = block
        c["poc_tx"] = tx
        manifest.append({
            "case_id": cid,
            "name": c["name"],
            "date": c["date"],
            "patterns": [PRIMARY[cid]] + TAGS.get(cid, []),
            "flash_loan": flash_loan_evidence(c),
            "chain": chain,
            "fork_block": block,
            "fork_tx": tx,
            "forks": forks,
            "poc_path": upstream_path,
            "local": f"benchmark/dfhl_pocs/{rel}",
            "test_functions": fns,
            "description": c["description"],
        })

    for c in cases:
        if c["id"] not in CURATED:
            c["poc"] = None
            c["poc_local"] = None
            c["poc_verified"] = False
            for k in ("poc_chain", "poc_block", "poc_tx"):
                c.pop(k, None)

    json.dump(cases, open(os.path.join(ROOT, "data/code_cases.json"), "w"), indent=2)
    manifest.sort(key=lambda x: (x["date"], x["case_id"]))
    json.dump(manifest, open(os.path.join(ROOT, "benchmark/manifest.json"), "w"), indent=2)

    n_block = sum(1 for m in manifest if m["fork_block"])
    n_tx = sum(1 for m in manifest if m["fork_tx"])
    print(f"curated PoCs: {len(manifest)}; with fork block: {n_block}; "
          f"with fork tx: {n_tx}; no fork parsed: "
          f"{sum(1 for m in manifest if not m['fork_block'] and not m['fork_tx'])}")
    for m in manifest:
        if not m["chain"] or (not m["fork_block"] and not m["fork_tx"]):
            print("  PROBLEM:", m["case_id"], m["chain"], m["fork_block"], m["fork_tx"],
                  m["poc_path"])


if __name__ == "__main__":
    main()
