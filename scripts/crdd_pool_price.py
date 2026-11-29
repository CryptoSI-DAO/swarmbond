#!/usr/bin/env python3
"""CRDD/WETH Uniswap V3 pool price reader (Arbitrum).

Reads slot0 + reserves from the pool and prints mid price, pool TVL, and
workaday conversions ($5 / 1,000 CRDD). Pass ETH/USD as arg 1 (default 1654.74).

Usage: python3 scripts/crdd_pool_price.py [eth_usd_price]
"""
import json, sys, urllib.request

RPC = "https://arb1.arbitrum.io/rpc"
POOL = "0xc8e10a6f61352c8e8b6c8c61ea2b350147aa4982"
CRDD = "0x239f89d0a2484f548a43d40244823623f3732a8b"
WETH = "0x82af49447d8a07e3bd95bd0d56f35241523fbab1"

def call(to, data):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "eth_call",
                       "params": [{"to": to, "data": data}, "latest"]}).encode()
    req = urllib.request.Request(RPC, data=body, headers={
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) SwarmBond-pool-read"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())

def pad(addr):
    return "0" * 24 + addr[2:].lower()

def main():
    eth_usd = float(sys.argv[1]) if len(sys.argv) > 1 else 1654.74
    slot0 = call(POOL, "0x3850c7bd")["result"]
    weth_bal = int(call(WETH, "0x70a08231" + pad(POOL))["result"], 16)
    crdd_bal = int(call(CRDD, "0x70a08231" + pad(POOL))["result"], 16)

    sqrt_p = int(slot0[2:66], 16)
    price_weth = (sqrt_p / 2**96) ** 2           # raw 18/18 cancels
    usd_per_crdd = price_weth * eth_usd

    print(f"price          = {usd_per_crdd:.9f} USD/CRDD   ({1/price_weth:,.0f} CRDD per WETH, ETH ${eth_usd:,.2f})")
    print(f"pool reserves  = {crdd_bal/1e18:,.0f} CRDD + {weth_bal/1e18:.4f} WETH  (TVL ~= ${2*(weth_bal/1e18)*eth_usd:,.0f})")
    print(f"1,000 CRDD     ~= ${1000*usd_per_crdd:.2f}")
    print(f"$5 buys        ~= {5/usd_per_crdd:,.0f} CRDD at mid (minus ~1% fee + impact)")

if __name__ == "__main__":
    main()
