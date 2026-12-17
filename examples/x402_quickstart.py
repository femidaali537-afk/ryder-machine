#!/usr/bin/env python3
"""
Ryder Machine — x402 quickstart (zero-dependency, Python stdlib only).

Flow: call a paid endpoint WITHOUT payment → get HTTP 402 + payment requirements →
pay via any x402 client (e.g. @x402/fetch in Node, or the PayAI facilitator) →
retry with `X-PAYMENT-HEADER` → 200 answer.

This script does step 1 (discover the challenge) so you can SEE the price,
wallets and networks. The actual payment signing happens in a wallet-capable
x402 client (browser wallet or backend signer) — never share private keys.

Run:  python3 examples/x402_quickstart.py [base_url]
Base: https://x402-earnings-api-cx2o.onrender.com (prod) | http://127.0.0.1:7860 (local)
"""
import json
import sys
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else
        "https://x402-earnings-api-cx2o.onrender.com").rstrip("/")


def get(path: str) -> tuple[int, dict, dict]:
    req = urllib.request.Request(BASE + path, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, dict(r.headers), json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        body = e.read() or b"{}"
        try:
            return e.code, dict(e.headers), json.loads(body)
        except Exception:
            return e.code, dict(e.headers), {"raw": body[:500].decode("utf-8", "ignore")}


def main() -> None:
    print(f"▶ Base: {BASE}")

    status, _, health = get("/health")
    print(f"  /health → {status} ok={health.get('ok')} agents={health.get('agents')}")

    status, headers, body = get("/api/llm-chat?q=What%20is%20x402%3F")
    print(f"  /api/llm-chat (no payment) → HTTP {status}")
    if status != 402:
        print("  (already 200? endpoint not paywalled right now)")
        print(" ", json.dumps(body)[:400])
        return

    print(f"  WWW-Authenticate: {headers.get('WWW-Authenticate') or headers.get('www-authenticate')}")
    usdc_raw = int(body.get("accepts", [{}])[0].get("amount", 0))
    print(f"  price: ${usdc_raw / 1_000_000:.2f} USDC"
          f" on {body.get('accepts', [{}])[0].get('network', '?')}  (raw={usdc_raw} = 6-decimals USDC)")
    for acc in body.get("accepts", []):
        print(f"    • {acc.get('network'):<28} payTo={acc.get('payTo', '')[:14]}…")
    print(f"  facilitator: https://facilitator.payai.network")
    print()
    print("Next (wallet se pay karke call):")
    print("  Node:  import { wrapFetch } from 'x402-fetch'  # ya @x402/fetch")
    print("         const fetchPay = wrapFetch(fetch, walletClient)")
    print("         const r = await fetchPay(f'{BASE}/api/llm-chat?q=hi')  → 200")
    print("  Browser: wagmi/coinbase wallet se same wrapFetch — dekho README Quickstart.")


if __name__ == "__main__":
    main()
