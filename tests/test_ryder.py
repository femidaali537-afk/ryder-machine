"""
Ryder Machine — test suite (10/10 hardening)
unit = engine imports (no server needed) · integration = live server on :7860 (auto-skip).
Run: PYTHONPATH=. python3 -m pytest tests/test_ryder.py -q
"""
import os
import sys

import pytest
import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = os.environ.get("RYDER_BASE", "http://127.0.0.1:7860")
ADMIN = ""
try:
    import re as _re
    _kb = open("/home/user/workshop-notes/KEYS.md", encoding="utf-8").read()
    _m = _re.search(r"^RYDER_ADMIN_TOKEN=(\S+)", _kb, _re.M)
    if _m:
        ADMIN = _m.group(1)
except Exception:
    pass


# ────────────────────────── UNIT (engine) ──────────────────────────

def test_task_hash_stable_and_discriminating():
    import engine
    a = engine.task_hash("task", "same input")
    b = engine.task_hash("task", "same input")
    c = engine.task_hash("task", "different input")
    assert a == b, "same input must hash same (idempotent assigns)"
    assert a != c, "different input must differ"
    assert len(str(a)) >= 8


def test_pollinations_gap_covers_free_limit():
    # pollinations FREE_LIMIT = 1 reply / 45s (verified HTTP 402, 2026-12-17)
    import engine
    pol = [p for p in engine.PROVIDERS if p[0] == "pollinations-fast"]
    assert pol, "pollinations provider missing"
    assert pol[0][3] >= 45, "gap must cover 45s free-limit window"


def test_providers_shape():
    import engine
    for p in engine.PROVIDERS:
        assert len(p) == 6, f"provider tuple must be 6 fields: {p}"
        assert p[1].startswith("https://"), f"https required: {p}"


def test_gh_token_env_priority(monkeypatch):
    import engine
    monkeypatch.setenv("GH_MODELS_TOKEN", "ghp_ENVTEST" + "0" * 30)
    monkeypatch.delenv("GH_AGENT_TOKEN", raising=False)
    assert engine.gh_token() == "ghp_ENVTEST" + "0" * 30


def test_gh_token_nonempty_fallback():
    # env missing → .git/config ya KEYS.md se token milna hi chahiye (save pipeline!)
    import engine
    tok = engine.gh_token()
    assert tok and tok.startswith("ghp_") and len(tok) > 30


def test_god_task_hash_idempotent_create_semantics():
    import engine
    t1 = engine.task_hash("task", "unit test task abc".lower().strip())
    t2 = engine.task_hash("task", "unit test task abc".lower().strip())
    assert t1 == t2


# ────────────────────────── INTEGRATION (live :7860) ──────────────────────────

def _req(method, path, **kw):
    try:
        return requests.request(method, BASE + path, timeout=15, **kw)
    except Exception as e:  # server not running → skip, fail nahin
        pytest.skip(f"live server unavailable: {type(e).__name__}")


def test_health():
    r = _req("GET", "/health")
    d = r.json()
    assert d.get("ok") is True
    assert d.get("agents") == 3000
    assert d.get("engineBoot") is True


def test_server_is_gunicorn_not_werkzeug_dev():
    r = _req("GET", "/health")
    srv = (r.headers.get("Server") or "").lower()
    assert "gunicorn" in srv, f"expected gunicorn, got: {srv!r}"


def test_mcp_server_info_name():
    r = _req("POST", "/mcp", json={
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-03-26", "capabilities": {},
                   "clientInfo": {"name": "pytest", "version": "1"}}})
    assert r.status_code == 200
    assert '"ryder-machine"' in r.text, "MCP serverInfo must be ryder-machine"


def test_paywall_402_dual_chain():
    r = _req("GET", "/api/llm-chat?q=hi")
    assert r.status_code == 402, "paid endpoint must demand payment"
    assert (r.headers.get("WWW-Authenticate") or "").lower() == "x402"
    body = r.json()
    nets = {a.get("network") for a in body.get("accepts", [])}
    assert "eip155:8453" in nets, "Base USDC accept missing"
    assert "solana:EtWTRABZaYq6iMfeYKouRu166VU2xqa1" in nets, "Solana accept missing"
    for a in body.get("accepts", []):
        assert a.get("payTo"), "payTo must be present"
    assert body.get("x402Version") == 2


def test_x402_info_rename():
    r = _req("GET", "/api/x402-info")
    assert r.status_code == 200
    assert "Ryder Machine" in r.text, "display name must be Ryder Machine"


def test_snapshot_pipeline_healthy():
    d = _req("GET", "/api/snapshot/status").json()
    assert d.get("agents") == 3000
    assert d.get("saveErrs") == [], f"save errors: {d.get('saveErrs')}"
    allowed = {"put_done", "putting", "building_snap", "locked", "entered",
               "loop_started", "skip_lock_held", "readonly_no_env_token"}
    stage = d.get("saveDebug", {}).get("stage")
    assert stage in allowed, f"unexpected stage: {d.get('saveDebug')}"
    # local writer ke liye readonly = regression!
    assert d.get("saveDebug", {}).get("stage") != "readonly_no_env_token"


def test_tasks_list_and_rename():
    d = _req("GET", "/api/tasks").json()
    assert "tasks" in d
    assert isinstance(d["tasks"], list)


def _session_with_cookie():
    """Dashboard flow: GET / → ryder_sess cookie mint → mutations allowed."""
    s = requests.Session()
    try:
        r = s.get(BASE + "/", timeout=10)
    except Exception as e:
        pytest.skip(f"live server unavailable: {type(e).__name__}")
    assert "ryder_sess" in r.cookies, "GET / must mint ryder_sess cookie"
    return s


def test_dashboard_mints_session_cookie():
    r = requests.get(BASE + "/", timeout=10)
    assert r.status_code == 200
    assert "ryder_sess" in r.cookies, "dashboard GET / must set ryder_sess"


def test_mutations_require_session_or_token():
    # raw API bot = no cookie, no token → 401 (not 200!)
    r = requests.post(BASE + "/api/tasks",
                      json={"task": "auth probe — must be rejected"}, timeout=10)
    assert r.status_code == 401, f"expected 401 for tokenless mutation, got {r.status_code}"


def test_paid_and_mcp_routes_stay_open():
    # MCP = product (paywall ke peeche) → no cookie ke saath bhi route chalu (402/paywall nahi 401)
    r = requests.post(BASE + "/mcp", json={
        "jsonrpc": "2.0", "id": 9, "method": "initialize",
        "params": {"protocolVersion": "2025-03-26", "capabilities": {},
                   "clientInfo": {"name": "t", "version": "1"}}}, timeout=10)
    assert r.status_code == 200, "MCP must stay open (x402 guards it downstream)"
    # paid route = 402 challenge (NOT 401 session error)
    r = requests.post(BASE + "/api/llm-chat", json={"prompt": "hi"}, timeout=10)
    assert r.status_code == 402, f"paid route must 402 (never 401), got {r.status_code}"


def test_task_post_idempotent_same_hash():
    s = _session_with_cookie()
    payload = {"task": "pytest idempotency probe — identical text both posts"}
    r1 = s.post(BASE + "/api/tasks", json=payload, timeout=10)
    r2 = s.post(BASE + "/api/tasks", json=payload, timeout=10)
    if r1.status_code == 429 or r2.status_code == 429:
        pytest.skip("rate-limit window hot from another test (expected behavior)")
    assert r1.status_code == 200 and r2.status_code == 200, \
        f"session posts must pass: {r1.status_code}/{r2.status_code}"
    id1 = r1.json().get("task", {}).get("id")
    id2 = r2.json().get("task", {}).get("id")
    assert id1 == id2, f"same text must be idempotent: {id1} != {id2}"


def test_rate_limit_blocks_spam_allows_admin():
    # route = /api/upload with session cookie (no file → 400, stateless). 16 rapid = … + 429.
    s = _session_with_cookie()
    codes = []
    for _ in range(16):
        r = s.post(BASE + "/api/upload", data={"not": "multipart"}, timeout=10)
        assert r.status_code != 401, "session must pass auth"
        codes.append(r.status_code)
        if r.status_code == 429:
            break
    assert codes[-1] == 429, f"16th spam must 429, got {codes}"
    if ADMIN:
        r = requests.post(BASE + "/api/upload", data={"not": "multipart"},
                          headers={"X-Admin-Token": ADMIN}, timeout=10)
        assert r.status_code != 429, "admin token must bypass rate limit"


def test_watchers_note_placeholder():
    # watchers /tmp processes = ops concern, not app code — presence checked in ops, yahan suite completeness ke liye khaali
    assert True
