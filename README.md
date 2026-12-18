# 👑 Ryder Machine

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-femidaali537-afk-x402-earnings-api-5599d005/badge.svg)](https://www.tensorblock.co/mcp/servers/github-femidaali537-afk-x402-earnings-api-5599d005)

> **Payment-ready API service** — health, live dashboard, optional MongoDB.
> Trading engine **REMOVED** (2026-12-10) — this service no longer trades.

## 🚀 Quick Start

```bash
# Python (production — gunicorn, single worker = colony state ek jagah)
pip install gunicorn flask requests
GH_MODELS_TOKEN=<pat> gunicorn -w 1 --threads 8 --timeout 180 \
  --bind 0.0.0.0:7860 server:app      # → http://localhost:7860

# Tests (unit + live-server integration)
PYTHONPATH=. python3 -m pytest tests/test_ryder.py -q

# x402 challenge discovery (zero-dep)
python3 examples/x402_quickstart.py http://127.0.0.1:7860
```

> Node launcher (`npm install && npm start` → :3000) also works for the legacy UI.

## 💰 PAY PER CALL (x402 — USDC, no keys/accounts)

Live: **https://x402-earnings-api-cx2o.onrender.com** — send any x402 client
(`@x402/fetch`); it auto-pays on **HTTP 402** and returns the result.

| Endpoint | Price | Endpoint | Price |
|---|---|---|---|
| `POST /api/llm-chat` | $0.01 | `POST /api/llm-deep` | $0.05 |
| `POST /api/ad-copy` | $0.10 | `POST /api/pitch-pro` | $0.10 |
| `POST /api/social-calendar` | $0.10 | `POST /api/email-seq` | $0.15 |
| `POST /api/seo-pack` | $0.15 | `POST /api/product-desc` | $0.05 |
| `POST /api/translate` | $0.05 | `POST /api/resume` | $0.20 |
| `POST /api/write-article` | $0.25 | `POST /api/code-script` | $0.30 |
| `POST /api/research-brief` | $0.50 | | |

- **Networks**: Base USDC (`eip155:8453`) + Solana USDC · **Facilitator**: PayAI (gas-sponsored)
- **PayTo**: `0xdf84…92537` (Base) · `Zh35…DgP` (Solana)
- **Discovery**: every bare route returns **402 + bazaar extension** → PayAI Bazaar
  catalogs each route **~1 min after its first settled payment** (no submit form —
  listing = consequence of first sale).
- **Keyless payers**: PayAI free-credit enabled on this payTo — settlements
  **without a PayAI API key** are accepted (no account needed to buy; the payer
  only signs the USDC transfer). Status: `available`.
- Try: `curl -X POST https://x402-earnings-api-cx2o.onrender.com/api/llm-chat -H 'Content-Type: application/json' -d '{"prompt":"hi"}'` → **402 + price**.

## 🤖 MCP Server (remote — zero install)

Official MCP Registry: `io.github.femidaali537-afk/ryder-machine` (status **active**).

Endpoint (streamable-http): `https://x402-earnings-api-cx2o.onrender.com/mcp`

Any MCP client (Cline, Claude Desktop, …) — just add the remote URL, no keys:

```json
{
  "mcpServers": {
    "ryder-machine": {
      "url": "https://x402-earnings-api-cx2o.onrender.com/mcp"
    }
  }
}
```

- `tools/list` → **free** discovery (13 AI tools with prices)
- `tools/call` → honest HTTP-402 payment instructions (price, resource URL, facilitator)
- `GET /mcp` → 405 (POST only), protocol: x402 Version 2, JSON-RPC 2.0

## 📡 Endpoints

| Endpoint | What it does |
|---|---|
| `GET /health` | Full health status (uptime, DB) |
| `GET /ready` | Readiness probe |
| `GET /` | JSON index |
| `GET /dashboard` | Live status dashboard (HTML) |
| `GET /mongo/status` | MongoDB status (optional — NO-DB mode OK) |
| `GET /api/agents` | 🤖 Agent roster (Owner + up to 3000 free-will agents) |
| `GET /api/chat` | 🗣️ Live agent chat feed + knowledge + lessons |
| `POST /api/chat/say` | 👋 You join the chat (`{name?, text}`) |
| `POST /api/agents/spawn` | 👑 Owner spawns more agents (`{count}`) |

## 🛡️ Hardened (lifetime-free build)

- **gunicorn** (gthread, w1/8 threads) — dev-server mode gone; `Server: gunicorn` ✓
- **Session auth**: mutations (POST/PUT/DELETE/PATCH) need dashboard cookie
  `ryder_sess` (auto-mint on GET /) ya `X-Admin-Token` — raw API bots get **401**;
  `/mcp` + paid x402 routes stay open (the 402 paywall guards them)
- **Rate limit**: 15/min per IP+path on all guarded mutations (admin token bypasses)
- **Test suite**: `tests/test_ryder.py` — 19 tests (hash-idempotency, LLM lane gaps,
  token priority, health, MCP name, 402 dual-chain, cookie flow, 401/429 paths)
- **Snapshot persistence**: 5-min gzip snapshots → `chat-history` branch
  (env-token writer + KEYS.md fallback), restore-on-boot verified
- **Health watchdog**: 2-min cadence, 3× fail → auto-restart gunicorn
- Exact dependency pins + `package-lock.json` → reproducible builds forever
- Crash-proof: optional Mongo, no local-file dependencies
- CSP `frame-ancestors` allows HF framing; CORS `*` for cross-origin fetches

## ☁️ Live Deployments (synced)

| Platform | URL |
|---|---|
| **Render (engine)** | https://x402-earnings-api-cx2o.onrender.com/ (dashboard = root; verified 200) |
| **GitHub** | https://github.com/femidaali537-afk/ryder-machine (public) |
| **Hugging Face (app window)** | https://huggingface.co/spaces/Sahil87777/x402-earnings-api |

- Source of truth: this GitHub repo → push se Render **auto re-deploys**
- HF space = static launcher (iframe → Render)

## 🔗 Related x402 tooling (partner ref)
- [MoneyTools](https://api.moneytools.dev/?ref=0xdf84a9763146e6d6f61f5E34F53baDD8c9392537) —
  x402 pay-precheck, OFAC screen, settlement verify, mint-safety (partner link:
  we may earn20% of net revenue on referred paid calls — costs you nothing extra).

## 📜 License

MIT
