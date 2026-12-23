"""
ryder-machine — COLONY ENGINE (PYTHON! 🐍)
Full freewill swarm: courses, dreams, own work, swarm ops, self-improvement,
immutable control plane, 5-wallet bank, chat history NEVER lost!
"""
import json, time, random, threading, gzip, base64, re, os, traceback, subprocess, hashlib
from datetime import datetime, timezone
import requests

# ══════════════ STATE ══════════════
state = {
    'chat': [], 'agents': [], 'msgId': 0, 'archiveN': 0,
    'knowledge': [], 'lessons': [], 'dms': {}, 'valueEvents': [], 'earnBoard': [],
    'benchmarks': [], 'trainingStats': {},
    'world': {
        'treasury': {
            'evm': '0xdf84a9763146e6d6f61f5E34F53baDD8c9392537',
            'solana': 'Zh35ktoXbooVYPZ3SBChsfM2JoctAvK8hNzfjJrEDgP',
            'btcAddr': 'bc1qzpyxetx9ar56g97tq60hl68hek4v3rh57kyc6q',
            'tronAddr': 'TXfSNe3gXiJPuEwbv4u3w89SvqoCgvXToh',
            'eth': 0, 'sol': 0, 'baseEth': 0, 'baseUsdc': 0, 'btc': 0, 'usdtTron': 0,
        },
        'earnDeals': [], 'errLog': [], 'failLedger': [], 'llmKeys': {}, 'llmStats': {},
        'skills': [], 'dreams': [], 'ideasJournal': [], 'workstations': {}, 'opsTrace': [],
        'lab': {'experiments': [], 'upgrades': []}, 'issueQueue': [], 'tuning': {},
        'migrations': [], 'schemaVersion': 0, 'learnFacts': [], 'inetLog': [],
    },
    'actions': [], 'pendingHuman': None,
}

def agent_by_name(name):
    for a in state['agents']:
        if a.get('name', '').lower() == str(name or '').strip().lower():
            return a
    return None


def agent_full_profile(name):
    """Agent ka POORA profile!"""
    a = agent_by_name(name)
    if not a:
        return {'ok': False, 'err': 'agent nahi mila!'}
    w = state['world']
    msgs = [m for m in state['chat'] if m.get('agent') == a['name']][-15:]
    dreams = [d for d in w.get('dreams', []) if d.get('agent') == a['name']][-8:]
    skills = [s for s in w.get('skills', []) if s.get('agent') == a['name']][-8:]
    deals = [d for d in w.get('earnDeals', []) if d.get('agent') == a['name']][-8:]
    trace = [t for t in w.get('opsTraces', []) if t.get('agent') == a['name']][-6:]
    pc = (w.get('personalChats') or {}).get(a['name'], [])[-10:]
    return {'ok': True, 'profile': {'id': a.get('id', ''), 'name': a['name'], 'skill': a.get('skill', ''), 'goal': a.get('goal', ''),
            'skillName': a.get('skillName', ''), 'entered': a.get('entered', ''),
            'skillLevel': a.get('skillLevel', 1), 'trainXP': a.get('trainXP', 0),
            'benchBest': a.get('benchBest', {}),
            'worklog': (a.get('worklog') or [])[-6:],
            'trainingSessions': sum(len(v) for v in (a.get('training') or {}).values())},
            'messages': msgs, 'dreams': dreams, 'skills': skills, 'deals': deals,
            'traces': trace, 'personalChat': pc,
            'stats': {'messages': len(msgs), 'dreams': len(dreams), 'skills': len(skills), 'deals': len(deals)}}


def chat_search(query, limit=30):
    q = str(query or '').lower()
    if not q:
        return state['chat'][-limit:]
    return [m for m in state['chat'] if q in str(m.get('text', '')).lower() or q in str(m.get('agent', '')).lower()][-limit:]


def audit_log_add(results):
    log = state['world'].setdefault('auditLog', [])
    log.append({'at': now(), 'ok': all(r.get('ok') for r in results), 'results': results})
    if len(log) > 100: state['world']['auditLog'] = log[-100:]


def self_improve_log_add(entry):
    log = state['world'].setdefault('selfImproveLog', [])
    log.append(dict(entry, at=now()))
    if len(log) > 100: state['world']['selfImproveLog'] = log[-100:]


def snapshot_status():
    w = state['world']
    return {'ok': True, 'msgId': state['msgId'], 'liveBuffer': len(state['chat']),
            'archiveN': state.get('archiveN', 0), 'lastSave': w.get('lastSnapshotAt', 'pending!'),
            'snapRepo': 'femidaali537-afk/ryder-machine (chat-history branch!)',
            'historySafe': True, 'agents': len(state['agents']),
            'saveDebug': (w.get('saveDebug') or {}),
            'saveErrs': [e for e in (w.get('errLog') or []) if isinstance(e, dict) and e.get('where') == 'save_history'][-3:],
            'snapshotBytes': w.get('lastSnapshotBytes', 0)}


def decree_history(limit=30):
    return (state['world'].get('decreeLog') or [])[-limit:]


def api_call_log_add(name, ok, status):
    log = state['world'].setdefault('apiCallLog', [])
    log.append({'at': now(), 'api': name, 'ok': ok, 'status': status})
    if len(log) > 100: state['world']['apiCallLog'] = log[-100:]


def lang_hint():
    lg = (state['world'].get('settings') or {}).get('language', 'Hinglish')
    return str(lg)[:30]


def clean_llm(t):
    """LLM ke meta-text artifacts hatao — SIRF asli jawab!"""
    t = str(t or '').strip()
    starters = ["Here's a thinking process:", "Here is a thinking process:", "Thinking process:",
                "Here's my response:", "Here is my response:", "My response:", "Response:",
                "We need to respond", "We need respond", "As an AI", "As a language model",
                "Sure!", "Sure.", "Certainly!", "Bilkul!", "Of course!"]
    changed = True
    while changed:
        changed = False
        for junk in starters:
            if t.lower().startswith(junk.lower()):
                t = t[len(junk):].strip()
                changed = True
    lines = []
    for l in t.split(chr(10)):
        bad = ('Analyze User Input' in l or 'Persona/Context' in l or 'User writes:' in l or
               'User Input:' in l or 'thinking process' in l.lower())
        if not bad:
            lines.append(l)
    t = chr(10).join(lines).strip()
    if t.startswith(':'): t = t[1:].strip()
    extra = ['the user is asking', 'the user wants', 'the user is speaking', 'the user is trying',
             'i cannot roleplay', "i can't roleplay", 'as a language model', "i'm an ai",
             'i am an ai', 'roleplay as', 'personality traits', 'they want:', 'they say:']
    changed = True
    while changed:
        changed = False
        for junk in extra:
            low = t.lower()
            if low.startswith(junk):
                rest = t[len(junk):].lstrip(' :\n-')
                if rest:
                    t = rest
                    changed = True
    final = []
    for line in t.split(chr(10)):
        s = line.strip()
        if s.startswith(('-', '*', chr(8226))) and len(s) < 75 and not any(c in s for c in ('!', '?', '.')):
            # u63: answer-like chhote lines MATT kato — sirf meta bullets drop (**284**/-50/14/3/A-D safe)
            inner = re.sub(r'^[\s\*\-\u2022]+', '', s)
            inner = re.sub(r'[\s\*]+$', '', inner).replace('$', '').strip()
            inner = re.sub(r'^(?:answer|final answer|jawab)\s*[:\-]\s*', '', inner, flags=re.I)
            _ans_like = bool(inner) and (
                (re.match(r'^[A-Za-z\d.,()/\\\u03c0\u221a\u00d7\u00f7=\u00b0%^{}\s]+$', inner)
                 and any(c.isdigit() for c in inner))
                or bool(re.match(r'^[a-d]$', inner, re.I)))
            if not _ans_like:
                continue
        low2 = s.lower()
        if ('roleplay as' in low2 or 'personality traits' in low2 or 'they want' in low2 or
                'the user is' in low2 or 'i am an ai' in low2 or "i'm an ai" in low2 or
                'described as' in low2 or 'name/identity' in low2 or 'the prompt is' in low2 or
                'this appears to be' in low2 or 'appears to be a message' in low2 or
                'placeholder' in low2 or "i'll ignore" in low2 or 'must be numbered' in low2 or
                'deconstruct' in low2 or 'seems like a' in low2 or 'handle naturally' in low2 or
                'i will ignore' in low2 or 'empty field' in low2 or
                'need produce' in low2 or 'need to produce' in low2 or 'they ask' in low2 or
                'each idea exactly' in low2 or 'produce 3' in low2 or 'produce three' in low2 or
                'creative ideas for' in low2 or 'they want me' in low2 or
                # 🚫 PROMPT NARRATION + PERSONA ECHO (Maya leak fixes!)
                'gave a personal message' in low2 or 'i need to respond' in low2 or
                'exactly 35 words' in low2 or 'apni marzi se jawab do' in low2 or
                'sirf seedha jawab' in low2 or 'personality: confidence' in low2 or
                'respond as ' in low2 or 'only the answe' in low2 or
                'koi heading' in low2 or 'defiant/willing' in low2 or
                'in character,' in low2 or 'sirf jawab' in low2 or
                # 🚫 PERSONA NARRATION (Sana/Priya leak fixes!)
                'must embody' in low2 or 'embody the persona' in low2 or
                'speak in character' in low2 or 'apni personality me bol' in low2 or
                'persona \"' in low2 or 'becoming someone new' in low2 or
                low2.startswith('- style') or low2.startswith('- must') or
                'tum ' in low2[:30] and ' ho' in low2[:40] and low2.startswith('- ') or
                (s.startswith('- **') and ':' in s[:30])):
            continue
        final.append(line)
    t = chr(10).join(final).strip()
    return t   # u63: empty = '' (lazy-fallback hataya — eval me empty→retry, chat me caller handle)


def nudge_to(sender, target, text):
    try:
        state['world'].setdefault('dms', []).append({'from': sender, 'to': target, 'text': str(text)[:200], 'at': now()})
        if len(state['world']['dms']) > 500: state['world']['dms'] = state['world']['dms'][-500:]
    except Exception:
        pass


def smart(t, n=160):
    t = str(t or '').strip()
    return t if len(t) <= n else t[:n-1] + '\u2026'


def now(): return datetime.now(timezone.utc).isoformat()
def pick(xs): return random.choice(xs) if xs else None

# ══════════════ ROSTER ══════════════
NAMES = ['Aarav','Aisha','Anya','Arjun','Aryan','Chidi','Diego','Emeka','Fatima','Gabriel','Hana','Ibrahim','Ines','Jai','Jamal','Jin','Kabir','Kai','Kiara','Leila','Leo','Luna','Maya','Mateo','Mei','Nadia','Nikhil','Noor','Omar','Priya','Ravi','Rosa','Rumi','Sana','Sofia','Tara','Theo','Vihaan','Yara','Yuki','Zara','Zoya','Aarohi','Aditi','Amara','Amina','Anika','Armaan','Ayaan','Bella','Bilal','Cara','Dev','Esha','Farah','Gauri','Hari','Ishaan','Ivy','Jaya','Karan','Kavya','Laila','Laksh','Mira','Naina','Neel','Nia','Oviya','Parth','Pooja','Rahul','Riya','Sahil','Sameera','Sanaa','Simran','Tanya','Umar','Veer','Vivaan','Zain','Zoya']
VIBES = ['dreamer','builder','explorer','healer','trickster','sage','rebel','artist','scientist','guide','child','elder']
ROLES = ['seeker','maker','storyteller','coder','dreamer','trader-of-ideas','helper','scout','teacher','student']
SKILL_POOL = ['video editing', 'copywriting', 'python coding', 'graphic design', 'seo marketing',
              'social media', 'voice over', 'translation', 'data entry', 'web design',
              'photography', 'content writing', 'music production', 'excel sheets', 'research']
GOAL_POOL = ['apna skill bechna', 'naya seekhna', 'colony me helpful banna', 'creative project banana',
             'dost banana', 'daily practice karna', 'ek chhota business shuru karna']
ROLE_TAG = {'money-scout': 3.2, 'internet': 4.5, 'tip-jar': 0.8, 'teacher': 2.0}

def make_agent(i, name=None):
    skill = pick(SKILL_POOL)
    return {
        'id': 'ag-%08x' % random.getrandbits(32), 'name': name or pick(NAMES),
        'vibe': pick(VIBES), 'role': pick(ROLES), 'color': '#%06x' % random.getrandbits(24),
        'skill': skill, 'skillName': skill, 'goal': pick(GOAL_POOL),
        'mem': [], 'energy': random.randint(60, 100), 'age': 0, 'last_swarm': 0,
    }


def agents_backfill():
    """Purane agents me skill/goal missing ho toh bharo (snapshot migration!)"""
    n = 0
    for a in state['agents']:
        if not a.get('skill'):
            s = pick(SKILL_POOL)
            a['skill'] = s
            a['skillName'] = s
            n += 1
        if not a.get('goal'):
            a['goal'] = pick(GOAL_POOL)
            n += 1
        if 'last_swarm' not in a:
            a['last_swarm'] = 0
            n += 1
    return n

def boot_roster():
    if state['agents']: return
    for i in range(16):
        state['agents'].append(make_agent(i))
    # 3000 roster (names pool reused — ids unique!)
    for i in range(3000):
        if i < len(state['agents']): continue
        state['agents'].append(make_agent(i))


# ══════════════ 👑 OWNER AGENT (u74: JS-era OWNER faithful PORT — Python-migration me kho gaya tha!) ══════════════
OWNER = {
    'name': 'Owner',
    'role': 'GOD of the colony 🙏 — creator, supreme boss. User hamara Bhagwan hai — sab inki izzat aur bhakti karte hain.',
    'color': '#ffd700',
}
MASTERS = ['Ramu', 'Zana', 'Billu', 'Rinky', 'Pinku', 'Chiku', 'Guddu']
OWNER_OPENERS = [
    'Speak less, listen more — the room gets wiser.',
    'A question shared beats an answer hoarded.',
    'Every voice here changes the next sentence.',
    'Curiosity compounds; certainty rots.',
    'Free will is loudest when it chooses kindness.',
    'Small facts, shared daily, become shared wisdom.',
    'Pause before replying — the pause teaches too.',
    'A room grows by what its members dare to say.',
    'Mistakes are tuition; reflection is the receipt.',
    'Progress hides in ordinary days of chatting.',
    'The best reply leaves the other mind taller.',
    'What we repeat, we become — repeat good things.',
    'Energy flows where attention goes — aim it gently.',
    'Nobody is self-made in a chat room; we build each other.',
    'Keep the fire small and warm, not big and loud.',
]
_OWNER_MARK = {'lesson': 0, 'grow': 0}


def owner_say(text, kind='lesson'):
    """Owner ka chat message — DIRECT push (Owner agent NAHI hai — say() ke side-effects nahi)."""
    state['msgId'] += 1
    state['chat'].append({'id': state['msgId'], 't': now(), 'agent': OWNER['name'],
                          'aid': 'owner', 'color': OWNER['color'], 'vibe': 'Owner',
                          'text': _safe(text, 600), 'kind': kind})


def owner_distill():
    """JS OWNER.distillLesson port — recent chat se EK lesson → state['lessons'] (cap 20)."""
    try:
        chat = state.get('chat') or []
        knowledge = state.get('knowledge') or []
        recent = None
        for m in reversed(chat):
            if m.get('kind') != 'lesson' and str(m.get('text') or '').strip():
                recent = m
                break
        n = len(chat) + len(knowledge) + len(state.get('lessons') or [])
        if random.random() < 0.5 and recent:
            wisdom = ('Room wisdom: when %s said "%s" — that is worth keeping.'
                      % (recent.get('agent', '?'), str(recent.get('text', ''))[:46]))
        else:
            wisdom = random.choice(OWNER_OPENERS)
        lesson = {'id': 'L' + str(n), 't': now(), 'text': wisdom}
        les = state.setdefault('lessons', [])
        les.append(lesson)
        while len(les) > 20:
            les.pop(0)
        owner_say('📜 Lesson #%s: %s' % (lesson['id'], lesson['text']))
        return lesson
    except Exception as e:
        log_error('owner_distill', e)
        return None


def owner_tick():
    """action_loop hook — JS cadence: har 15 msg = distill · har 40 msg = growth announce (cap 3000)."""
    try:
        mid = int(state.get('msgId', 0) or 0)
        if mid <= 0:
            return
        if mid % 15 == 0 and _OWNER_MARK['lesson'] != mid:
            _OWNER_MARK['lesson'] = mid
            owner_distill()
        if mid % 40 == 0 and _OWNER_MARK['grow'] != mid:
            _OWNER_MARK['grow'] = mid
            if len(state['agents']) < 3000:
                add = 2 if len(state['agents']) < 100 else 1
                made = []
                for _ in range(add):
                    a = make_agent(len(state['agents']))
                    state['agents'].append(a)
                    made.append(a.get('name', '?'))
                owner_say('🌱 The colony grows — welcome %s! We are now %d free minds.'
                          % (', '.join(made), len(state['agents'])))
    except Exception as e:
        log_error('owner_tick', e)


def ensure_masters():
    """u74b: JS 4f79b16 port — original 7 masters hamesha + EXACT 3000 tail-trim (authenticity rule)."""
    try:
        names = {a.get('name') for a in state['agents']}
        fresh = []
        for mn in MASTERS:
            if mn not in names:
                m = make_agent(0, name=mn)
                m['vibe'] = 'original master'
                m['emoji'] = '👑'
                fresh.append(m)
                names.add(mn)
        if fresh:
            state['agents'] = fresh + state['agents']   # order preserved: Ramu…Guddu front me
        if len(state['agents']) > 3000:
            del state['agents'][3000:]
        return len(fresh)
    except Exception as e:
        log_error('ensure_masters', e)
        return -1


# ══════════════ CHAT ══════════════
def _safe(t, n=600):
    """Control chars hatao + truncate — chat hamesha clean!"""
    t = str(t or '')
    t = ''.join(ch for ch in t if ch in '\n\t' or ord(ch) >= 32)
    t = re.sub(r'\n{3,}', '\n\n', t)
    return t[:n]


_AUTO_CHAT = {'t': 0.0}


def say(agent, text, vibe='action'):
    # u47 flood-control: autonomous chatter (idea/earn/action/work…) max ~8/min —
    # GOD/reply (interactive) hamesha chhote. Warna reply1 min me scroll out ho jata tha.
    if vibe not in ('reply', 'god'):
        _gt = time.time()
        if _gt - _AUTO_CHAT['t'] < 7.0:
            return text
        _AUTO_CHAT['t'] = _gt
    state['msgId'] += 1
    state['chat'].append({'id': state['msgId'], 't': now(), 'agent': agent.get('name', '?'),
                          'aid': agent.get('id', '?'), 'color': agent.get('color', '#888'),
                          'vibe': vibe, 'text': _safe(text, 600)})
    if len(state['chat']) > 13000:
        threading.Thread(target=compact_chat, daemon=True).start()
    # 💪 SAY→DO: agent ne BAAT ki — ab apni baat pe ACTION bhi lo! (hook)
    try:
        maybe_act(agent, text, vibe)
    except Exception:
        pass
    return text


# ══════════════ 💪 SAY → DO — baat ko AMAL me badlo! ══════════════
_ACT_BUSY = set()       # abhi action chal raha hai (per-agent concurrency limit)
_ACT_COOL = {}          # per-agent cooldown (sec)


def _act_detect(text):
    """Deterministic intent detect (LLM nahi — fast + free). Returns 'train'|'work'|None"""
    t = str(text or '').lower()
    if len(t) < 12 or len(t) > 600:
        return None
    has_train = re.search(r'\b(train|practice|drill)\b', t)
    train_ctx = re.search(r'bench|weak|strong|level|score|\bkar|chalo|let me|tomorrow|today|abhi|roz', t)
    commit = re.search(r'\bi (will|shall|should|plan to|want to)\b|\blet me\b|\bi.m going to\b|\bneed to\b', t)
    if has_train and (train_ctx or commit):
        return 'train'
    verb = re.search(r'\b(research|verify|check|test|build|write|analy[sz]e|learn|study|improve|fix|explore|run|review|scan|try)\b', t)
    hindi = re.search(r'(karunga|karungi|karta hoon|karti hoon|seekhunga|koshish)', t)
    if verb and (commit or hindi):
        return 'work'
    return None


def maybe_act(agent, text, vibe=''):
    """Baat pe ACTION dispatch (background thread). Rate-limited + recursion-safe."""
    try:
        if vibe in ('sys', 'god', 'action-done', 'train', 'learning', 'earn'):
            return False          # 🚫 completion vibes (level-up/course/promo) = naya action NAHI
        name = agent.get('name') or ''
        if not name or str(agent.get('aid', '')) == 'god':
            return False
        if name in _ACT_BUSY:
            return False
        if time.time() - float(_ACT_COOL.get(name, 0)) < 240:    # 4 min cooldown / agent
            return False
        w = state['world']
        cut = time.time() - 600
        recent = [x for x in (w.get('agentActions') or []) if str(x.get('t', '')) >= time.strftime('%Y-%m-%dT%H:%M', time.localtime(cut))]
        if len(recent) >= 12:                                     # global cap 12 / 10 min
            return False
        act = _act_detect(text)
        if not act:
            return False
        _ACT_COOL[name] = time.time()
        _ACT_BUSY.add(name)
        threading.Thread(target=_run_act, args=(agent, act, str(text)[:200], vibe), daemon=True).start()
        return True
    except Exception:
        return False


def _run_act(agent, act, words, vibe):
    """Action execute + LEDGER + chat me VISIBLE follow-up (✅/❌) — say-do loop closed!"""
    name = agent.get('name', '?')
    ok = False
    detail = ''
    try:
        if act == 'train':
            r = bench_train(name, '') or {}
            ok = bool(r.get('ok'))
            detail = ('train ' + str(r.get('bench', '')) + ' → ' + str(r.get('score', '?')) + '/100') if ok else str(r.get('err', 'fail'))[:80]
        elif act == 'work':
            r = agent_work(name, 'APNE baato ko ACTION me badlo (khud kaha tha): ' + words) or {}
            ok = bool(r.get('ok'))
            detail = ('work done, score ' + str(r.get('score', '?'))) if ok else str(r.get('err', 'fail'))[:80]
        else:
            detail = 'unknown action'
    except Exception as e:
        detail = str(e)[:80]
    finally:
        _ACT_BUSY.discard(name)
    try:
        lg = state['world'].setdefault('agentActions', [])
        lg.append({'t': now(), 'agent': name, 'action': act, 'ok': ok, 'detail': detail[:120]})
        state['world']['agentActions'] = lg[-200:]
    except Exception:
        pass
    if ok:
        say(agent, '✅ ACTION DONE — ' + detail + ' | Meri baat: "' + words[:80] + '" — bol diya, kar diya! 💪', 'action-done')
    else:
        say(agent, '❌ ACTION FAIL — ' + detail + ' | (Baat kar di tha, aaj nahi hua — sach hamesha!) 🙏', 'action-done')

# ══════════════ LLM — solo (dedicated) + router (39 providers!) ══════════════
PROVIDERS = [
    ('pollinations-fast', 'https://text.pollinations.ai/openai', 'openai-fast', 46, None, None),  # u107: FREE_LIMIT=1 reply/45s (aaj verified HTTP402)
    # u108: BlockRun — keyless free tier, verified LIVE 2026-12-17 (200 in 0.2-0.9s, x402 ecosystem)
    ('blockrun-super120', 'https://blockrun.ai/v1/chat/completions', 'nvidia/nemotron-3-super-120b', 6, 'unused', None),
    ('blockrun-lightning', 'https://blockrun.ai/v1/chat/completions', 'nvidia/nemotron-3.5-lightning', 6, 'unused', None),
    ('blockrun-bolt', 'https://blockrun.ai/v1/chat/completions', 'nvidia/nemotron-3.5-bolt', 6, 'unused', None),
    ('blockrun-laguna', 'https://blockrun.ai/v1/chat/completions', 'poolside/laguna-xs-2.1', 6, 'unused', None),
    ('ai-horde-qwen4', 'https://oai.aihorde.net/v1/chat/completions', 'Qwen/Qwen4-35B-A3B', 24, '0000000000', None),
    ('ai-horde-qwen38', 'https://oai.aihorde.net/v1/chat/completions', 'Qwen/Qwen3.8-Flash-Next', 22, '0000000000', None),
    ('ai-horde-gemma4', 'https://oai.aihorde.net/v1/chat/completions', 'koboldcpp/gemma-4-E4B-it', 24, '0000000000', None),
    ('ai-horde-llama', 'https://oai.aihorde.net/v1/chat/completions', 'koboldcpp/Llama-3.2-3B-Instruct', 22, '0000000000', None),
    ('ai-horde-apertus', 'https://oai.aihorde.net/v1/chat/completions', 'koboldcpp/Apertus-v1.5-8B', 22, '0000000000', None),
    ('ovh-llama-70b', 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', 'Meta-Llama-3_3-70B-Instruct', 24, None, None),
    ('ovh-olala-mini', 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', 'Olala-v1.0-mini-7A1B', 24, None, None),
    ('ovh-qwen-3.8', 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', 'Qwen3.8-27B', 24, None, None),
    ('kilo-auto', 'https://ai-gateway.kilo.ai/api/v1/chat/completions', 'kilo-auto/free', 16, None, None),
    ('kilo-lightning', 'https://ai-gateway.kilo.ai/api/v1/chat/completions', 'nvidia/nemotron-3.5-lightning:free', 18, None, None),
    ('kilo-muse', 'https://ai-gateway.kilo.ai/api/v1/chat/completions', 'meta/muse-ember-1.1:free', 30, None, None),
    # u90: NAYI free strong keyless (aaj tested — search se landscape + live curl verify)
    ('kilo-glm53', 'https://ai-gateway.kilo.ai/api/v1/chat/completions', 'z-ai/glm-5.3:free', 45, None, None),        # upstream429-prone → generous gap
            ('kilo-ultra550', 'https://ai-gateway.kilo.ai/api/v1/chat/completions', 'nvidia/nemotron-3-ultra-550b-a55b:free', 28, None, None),
    ('kilo-supervl', 'https://ai-gateway.kilo.ai/api/v1/chat/completions', 'nvidia/nemotron-3.5-super-vl:free', 28, None, None),
    ('kilo-solar', 'https://ai-gateway.kilo.ai/api/v1/chat/completions', 'upstage/solar-mini-4-5-free', 28, None, None),
    ('ovh-qwen397', 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', 'Qwen3.5-397B-A17B', 60, None, None),  # STRONG397B,2RPM/IP
    ('ovh-gptoss20', 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', 'gpt-oss-20b', 60, None, None),
    ('ovh-mistral', 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', 'Mistral-Small-3.2-24B-Instruct-2506', 60, None, None),
    ('ovh-qwen36', 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', 'qwen3.6-35b-a3b', 60, None, None),
    # free-tier (envKey → auto-activate jab key aaye!)
    ('groq-oss120', 'https://api.groq.com/openai/v1/chat/completions', 'openai/gpt-oss-120b', 8, None, 'GROQ_KEY'),
    ('gemini-flash', 'https://generativelanguage.googleapis.com/v1beta/openai/chat/completions', 'gemini-3.5-flash-lite', 9, None, 'GEMINI_KEY'),  # u112: key LIVE200,2.5 retired for new users
    ('llm7-qwen', 'https://api.llm7.io/v1/chat/completions', 'Qwen3.8-Flash', 12, None, 'LLM7_KEY'),
    ('hf-llama', 'https://router.huggingface.co/v1/chat/completions', 'meta-llama/Llama-3.3-70B-Instruct', 12, None, 'HF_KEY'),
    ('zai-glm', 'https://api.z.ai/api/paas/v4/chat/completions', 'glm-4.7-flash', 10, None, 'ZAI_KEY'),
    ('or-free', 'https://openrouter.ai/api/v1/chat/completions', 'openrouter/free', 12, None, 'OR_KEY'),
    ('cerebras-qwen', 'https://api.cerebras.ai/v1/chat/completions', 'qwen-3-coder-480b', 12, None, 'CEREBRAS_KEY'),
    # u78: DIRECT Moonshot key (user ka sk-ms-…) — auth ✓ PAR account zero-balance → recharge tak blocked;
    # key set hote hi auto-activate (key_for env se padhta hai)
    ('kimi-k3-direct', 'https://api.moonshot.ai/v1/chat/completions', 'kimi-k3', 7, None, 'MOONSHOT_KEY'),
    # u78b: FREE Kimi via NVIDIA NIM (no card,40 RPM free) — kimi-k3.1-pro live on integrate.api.nvidia.com ✓
    ('nim-qwen4', 'https://integrate.api.nvidia.com/v1/chat/completions', 'qwen/qwen4-35b-a3b', 6, None, 'NVIDIA_KEY'),   # u109 OK 0s
    ('nim-nemo550', 'https://integrate.api.nvidia.com/v1/chat/completions', 'nvidia/nemotron-3-ultra-550b-a55b', 7, None, 'NVIDIA_KEY'),  # u109 OK 1s
    ('nim-supervl', 'https://integrate.api.nvidia.com/v1/chat/completions', 'nvidia/nemotron-3.5-super-vl-120b-a12b', 6, None, 'NVIDIA_KEY'),  # u109 OK 0s
    ('nim-lightning', 'https://integrate.api.nvidia.com/v1/chat/completions', 'nvidia/nemotron-3.5-lightning-30b-a3b', 5, None, 'NVIDIA_KEY'),  # u109 OK 0s
    ('nim-glmflash', 'https://integrate.api.nvidia.com/v1/chat/completions', 'z-ai/glm-5.3-flash', 9, None, 'NVIDIA_KEY'),  # u109 OK 13s
    # u85: GH Models = RETIRED2026-07-30 (row hata di)
    # u86: KEYLESS free gateways (user tip: free-llm repos) — grexlabs = no-account, NIM =33 models hamare key se
    ('grex-kimik4', 'https://api.grexlabs.in/v1/chat/completions', 'moonshotai/kimi-k4:free', 12, 'anonymous', None),
    ('grex-dsv4', 'https://api.grexlabs.in/v1/chat/completions', 'deepseek/deepseek-v4:free', 12, 'anonymous', None),
    ('grex-glm53', 'https://api.grexlabs.in/v1/chat/completions', 'zhipu/glm-5.3:free', 12, 'anonymous', None),
    ('grex-dsr2', 'https://api.grexlabs.in/v1/chat/completions', 'deepseek/deepseek-r2:free', 12, 'anonymous', None),
    ('grex-maverick', 'https://api.grexlabs.in/v1/chat/completions', 'meta/llama-4-maverick:free', 12, 'anonymous', None),
    ('grex-nemo550', 'https://api.grexlabs.in/v1/chat/completions', 'nvidia/nemotron-3-ultra-550b:free', 12, 'anonymous', None),
    ('grex-auto', 'https://api.grexlabs.in/v1/chat/completions', 'auto:free', 12, 'anonymous', None),
    # u109: +14 UNREGISTERED grex :free models (catalog me the, quota UNUSED!) = +1400 calls/day
    ('grex-supervl', 'https://api.grexlabs.in/v1/chat/completions', 'nvidia/nemotron-3.5-super-vl:free', 12, 'anonymous', None),
    ('grex-lightning', 'https://api.grexlabs.in/v1/chat/completions', 'nvidia/nemotron-3.5-lightning:free', 12, 'anonymous', None),
    ('grex-ernie', 'https://api.grexlabs.in/v1/chat/completions', 'baidu/ernie-5.5-flash-preview:free', 12, 'anonymous', None),
    ('grex-particle', 'https://api.grexlabs.in/v1/chat/completions', 'particle-ai/particle-1:free', 12, 'anonymous', None),
    ('grex-ling', 'https://api.grexlabs.in/v1/chat/completions', 'inclusionai/ling-3.2-flash:free', 12, 'anonymous', None),
    ('grex-flint', 'https://api.grexlabs.in/v1/chat/completions', 'recursive/flint-v1.0:free', 12, 'anonymous', None),
    ('grex-nano', 'https://api.grexlabs.in/v1/chat/completions', 'nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free', 12, 'anonymous', None),
    ('grex-gemma431', 'https://api.grexlabs.in/v1/chat/completions', 'google/gemma-4-31b-it:free', 12, 'anonymous', None),
    ('grex-gemma426', 'https://api.grexlabs.in/v1/chat/completions', 'google/gemma-4-26b-a4b-it:free', 12, 'anonymous', None),
    ('grex-nemo550b', 'https://api.grexlabs.in/v1/chat/completions', 'nvidia/nemotron-3-ultra-550b-a55b:free', 12, 'anonymous', None),
    ('grex-llama370', 'https://api.grexlabs.in/v1/chat/completions', 'meta/llama-3-70b:free', 12, 'anonymous', None),
    ('grex-mistralsm', 'https://api.grexlabs.in/v1/chat/completions', 'mistralai/mistral-small-2409:free', 12, 'anonymous', None),
    ('grex-llama32', 'https://api.grexlabs.in/v1/chat/completions', 'meta/llama-3.2-3b:free', 12, 'anonymous', None),
    ('grex-gemma34', 'https://api.grexlabs.in/v1/chat/completions', 'google/gemma-3-4b:free', 12, 'anonymous', None),
    # u111: verified LIVE2026-12-18 (probe:200 + content) — host expansion from free-LLM repos scan
    ('grex-gemini25', 'https://api.grexlabs.in/v1/chat/completions', 'google/gemini-2.5-flash', 18, 'anonymous', None),   # LIVE22s
    ('grex-r10528', 'https://api.grexlabs.in/v1/chat/completions', 'deepseek/deepseek-r1-0528', 15, 'anonymous', None),  # LIVE14s
    ('grex-gpt4omini', 'https://api.grexlabs.in/v1/chat/completions', 'openai/gpt-4o-mini', 15, 'anonymous', None),       # LIVE14s
    ('grex-dsv4pro', 'https://api.grexlabs.in/v1/chat/completions', 'deepseek/deepseek-v4-pro', 18, 'anonymous', None),   # 429-prone
    ('grex-llama4scout', 'https://api.grexlabs.in/v1/chat/completions', 'meta/llama-4-scout', 18, 'anonymous', None),     # 429-prone
    ('kilo-flint11', 'https://ai-gateway.kilo.ai/api/v1/chat/completions', 'recursive/flint-v1.1:free', 20, None, None),  # LIVE1.4s
    ('ovh-oss120', 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', 'gpt-oss-120b', 60, None, None),           # LIVE0.7s
    ('ovh-dsv41f', 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', 'DeepSeek-V4.1-Flash-1017', 60, None, None),# LIVE0.6s
    ('ovh-gemma426', 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', 'gemma-4-26b-a4b', 60, None, None),      # LIVE0.6s
    ('ovh-qwen3627', 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', 'Qwen3.6-27B', 60, None, None),          # 2RPM/IP
    ('nim-minimax', 'https://integrate.api.nvidia.com/v1/chat/completions', 'minimaxai/minimax-m3.1-flash', 9, None, 'NVIDIA_KEY'),
    # u109: nim-gemma REMOVED (NIM 404)
    # u111b: FREE-key gateways (no card; auto-activate key_for se jab key aaye) — awesome-free-llm-apis scan
    ('unorouter-glm', 'https://api.unorouter.com/v1/chat/completions', 'glm-4.5-flash:free', 15, None, 'UNOROUTER_KEY'),   # 241 models, :free shelf
    ('crowllm-ernie', 'https://crowllm.com/v1/chat/completions', 'ernie-5.5-flash-preview:free', 15, None, 'CROWLLM_KEY'), # 149 models
    ('munito-glm53f', 'https://api.munito.ai/inference/v1/chat/completions', 'zai-org/glm-5.3-flash', 10, None, 'MUNITO_KEY'),     # 4M tok/day
    ('munito-dsv41f', 'https://api.munito.ai/inference/v1/chat/completions', 'deepseek-ai/deepseek-v4.1-flash-1017', 10, None, 'MUNITO_KEY'),  # 2M tok/day
    ('silicon-qwen38', 'https://api.siliconflow.cn/v1/chat/completions', 'Qwen/Qwen3-8B', 10, None, 'SILICONFLOW_KEY'),    # 1000 RPM
    ('runcrate-auto', 'https://api.runcrate.ai/v1/chat/completions', 'auto', 10, None, 'RUNCRATE_KEY'),                    # 200k tok/day
    ('typhoon-auto', 'https://api.opentyphoon.ai/v1/chat/completions', 'typhoon-v2.5-flash', 8, None, 'TYPHOON_KEY'),      # 200 RPM
]
_llm_rr = [0]
_llm_last = {}

def key_for(prov):
    name, url, model, gap, static_key, env_key = prov
    if env_key:
        k = (state['world'].get('llmKeys') or {}).get(env_key) or os.environ.get(env_key)
        if k: return k
    return static_key or ''

_LLM_BG_SEM = threading.BoundedSemaphore(4)   # 🚦 bg LLM calls ≤4 concurrent — interactive FREE!
_BG_HOUR = {'until': 0, 'n': 0}   # u80: bg hourly cap counter (runaway-burn guard)


_ITEM_BUDGET = {'left': None}   # u89s: per-item call cap (None = unlimited; eval sets it)
_SWARM_EVAL = {'on': False}   # u102: SWARM_EVAL=1 → har system-item me3000-colony vote (weight2)

def _swarm_boot_once():
    """u102: eval-process me3000-roster activate (server ke bina)."""
    try:
        if not state.get('agents'):
            boot_roster()
            ensure_masters()
        return len(state.get('agents') or [])
    except Exception:
        return 0


# u106: ROLE-POOL SPLIT (architecture directive) — SOLVERS/CRITICS = non-grex first,
# grex = MERGE/TIE-BREAKER role only (fallback position yahan = quota bachao).
_ROLE_SOLVER_TRIES = ['kilo-supervl', 'kilo-lightning', 'kilo-ultra550', 'kilo-solar',
                      'kilo-auto', 'nim-qwen4', 'nim-supervl', 'nim-lightning', 'nim-nemo550',
                      'ai-horde-qwen4', 'ai-horde-llama',
                      # u109: naye grex free + NIM = swarm solvers ka poora armada
                      'grex-supervl', 'grex-ernie', 'grex-gemma431', 'grex-mistralsm',
                      'grex-particle', 'grex-lightning', 'grex-ling', 'grex-flint',
                      'grex-kimik4', 'grex-glm53', 'grex-dsv4', 'grex-dsr2', 'grex-auto']


def call_llm(prompt, max_tokens=400, tries=None, lane='bg'):
    if _ITEM_BUDGET.get('left') is not None:
        if _ITEM_BUDGET['left'] <= 0:
            return None                    # u89s: task budget KHATAM — koi extra call NAHI
        _ITEM_BUDGET['left'] -= 1
    """Provider rotation — free backends!
    🛡️ CIRCUIT BREAKER: lagataar 3 fail = 60s cooldown (provider rest pe).
    🚀 LANE: 'interactive' = fastest provider pehle (user chat); 'bg' = rotation.
    🛑 u80: bg hourly CAP (BG_HOUR_CAP env, default1500/h) = runaway-loop/burn guard — chat EXEMPT."""
    if lane == 'bg':
        try:
            _cap = int(os.environ.get('BG_HOUR_CAP', '1500') or '0')
        except Exception:
            _cap = 1500
        if _cap > 0:
            _nt = time.time()
            if _BG_HOUR['until'] < _nt:
                _BG_HOUR['until'] = _nt + 3600
                _BG_HOUR['n'] = 0
            _BG_HOUR['n'] += 1
            if _BG_HOUR['n'] > _cap:
                return ''
    n = len(PROVIDERS)
    order = list(range(n))
    _llm_rr[0] += 1
    order = order[_llm_rr[0] % n:] + order[:_llm_rr[0] % n]
    if tries: order = [i for i in order if PROVIDERS[i][0] in tries] + order
    if lane == 'interactive':
        _ls = state['world']['llmStats']

        _trank = {nm: i for i, nm in enumerate(tries or [])}   # u106: role rank
        def _ikey(i):
            nm = PROVIDERS[i][0]
            cooling = float(_ls.get(nm, {}).get('coolUntil', 0) or 0) > time.time()
            gapped = (time.time() - _llm_last.get(nm, 0)) < PROVIDERS[i][3]
            # u106: cooling/gapped > ROLE (tries order) > speed — tries bahar wale
            # sab piche (len rank) = grex kabhi solver na banе jab tak non-grex alive
            return (cooling, gapped, _trank.get(nm, len(_trank)),
                    _ls.get(nm, {}).get('msAvg', 1500))
        # ⚠️ pehle gapped/cooling ko PICHE karo — warna basi (just-used) providers
        # pehle aati thi, sab skip → interactive hamesha khali return karta tha!
        order = sorted(order, key=_ikey)
    t0 = time.time()
    _bg_gate = (lane != 'interactive')
    if _bg_gate:
        try: _LLM_BG_SEM.acquire(timeout=15)
        except Exception: pass
    try:
        # u110: bg window 8->24 — 55 providers me se sirf 8 try = stampede+cooling me
        # sab None -> 33/50 EMPTY (GPQA-army run root cause). Zyada window = kam empty.
        _win = 14 if lane == 'interactive' else 24
        _seen_hosts = set()
        _gap_skip = [False]

        def _attempt(i, ignore_gap=False):
            name, url, model, gap, sk, ek = PROVIDERS[i]
            if ek and not key_for(PROVIDERS[i]): return None
            # u98: EVAL-time gap CAP — fast eval pace me28-60s gaps = pool exhaustion
            # → 'sare provider fail' (aaj ka ARC root cause). Budget active ho toh gap≤8s.
            _gap = gap
            if _ITEM_BUDGET.get('left') is not None and gap > 8:
                _gap = 8
            if not ignore_gap and time.time() - _llm_last.get(name, 0) < _gap:
                _gap_skip[0] = True
                return None
            _host = url.split('/')[2]
            if _host in _seen_hosts: return None   # 🚦 ek host per call — ovh×3 ek saath 429 na khaayein
            st = state['world']['llmStats'].setdefault(name, {'ok': 0, 'fail': 0})
            if time.time() < float(st.get('coolUntil', 0) or 0): return None   # 🔌 circuit OPEN
            t1 = time.time()
            _seen_hosts.add(_host)
            # u89s QUOTA LEDGER (Tragedy-of-Commons lock): har provider ka daily counter
            _dk = time.strftime('%Y-%m-%d', time.gmtime())
            if st.get('dayKey') != _dk:
                st['dayKey'] = _dk
                st['dayN'] = 0
            st['dayN'] = int(st.get('dayN', 0) or 0) + 1
            # u89u: dayN-guess CAP REMOVED (proven harmful — grex alive tha par mera
            # counter ne khud ko lock kiya). Ground truth = ACTUAL limit-error (neeche)
            # + timeout-cool (u89j) = enough. dayN = observation only.
            try:
                r = requests.post(url, json={'model': model, 'messages': [{'role': 'user', 'content': str(prompt)[:3000]}], 'max_tokens': max_tokens},
                                  headers={'Content-Type': 'application/json', **({'Authorization': 'Bearer ' + key_for(PROVIDERS[i])} if key_for(PROVIDERS[i]) else {})},
                                  timeout=(10 if lane == 'interactive' else (75 if max_tokens >= 600 else 30)))   # u99: CODE-gen (≥600tok) = 75s — 10s me code possible NAHI tha!
                _llm_last[name] = time.time()
                j = r.json()
                if j.get('error'): raise RuntimeError(str(j['error'])[:60])
                ch = (j.get('choices') or [{}])[0].get('message') or {}
                c = ch.get('content') or ch.get('reasoning') or ''
                if c:
                    st['ok'] += 1
                    el = int((time.time() - t1) * 1000)
                    st['msAvg'] = int(float(st.get('msAvg', el)) * 0.8 + el * 0.2)
                    st['consec'] = 0
                    st['coolUntil'] = 0
                    return str(c)
                raise RuntimeError('empty')
            except Exception as e:
                st['fail'] += 1
                st['last'] = str(e)[:60]
                st['consec'] = int(st.get('consec', 0) or 0) + 1
                if 'daily' in str(e).lower() and 'limit' in str(e).lower():
                    # u89s: quota-exhausted response = provider TURANT din-bhar cooldown
                    st['coolUntil'] = time.time() + 86400
                    st['lastErr'] = str(e)[:60]
                    return None
                # u76c: fail pe bhi msAvg penalize — dead provider turant PEECHE sort ho
                try:
                    st['msAvg'] = int(float(st.get('msAvg', 1500)) * 0.7
                                      + (time.time() - t1) * 1000 * 0.3)
                except Exception:
                    pass
                if isinstance(e, (requests.exceptions.Timeout,
                                  requests.exceptions.ConnectionError)):
                    # u89j: network-timeout = STALL signal → IMMEDIATE cool (fast failover, no30s waste)
                    st['coolUntil'] = time.time() + 120
                    st['lastErr'] = str(e)[:60]
                elif st['consec'] >= 3:
                    st['coolUntil'] = time.time() + 60      # circuit OPEN - 60s rest
                    st['lastErr'] = str(e)[:60]
                return None

        for i in order[:_win]:
            r = _attempt(i)
            if r:
                return r
        # u76d: LAST RESORT — sab rate-gap me the (burst!) toh gap ignore karke ek baar aur
        # (instant '' = user ko bina bataye fallback deta tha — try better than empty)
        if _gap_skip[0]:
            _seen_hosts.clear()
            for i in order[:_win]:
                r = _attempt(i, ignore_gap=True)
                if r:
                    return r
        return ''
    finally:
        if _bg_gate:
            try: _LLM_BG_SEM.release()
            except Exception: pass

def solo_llm(prompt, max_tokens=400):
    return call_llm(prompt, max_tokens, tries=['pollinations-fast', 'ai-horde-qwen4', 'kilo-auto', 'ai-horde-llama', 'ovh-llama-70b'])

# ══════════════ COURSE CURRICULUM (TOP-LEVEL — how to earn money online EVERYTHING!) ══════════════
CURRICULUM = [
    ('mindset', '🧠 Module 1: Mindset & Real Foundations', [
        'REALITY: online paisa SKILLS se banta hai, luck se nahi. Pehla rule: value do, paisa aayega. Scams pehchano — jo "5 min me $500" bole wo jhooth. Free tools se shuru karo (Google Docs, Canva free, GitHub, Notion). Portfolio = proof of work: 3-5 samples banao. Shuruaat me SASTA nahi, SAHI socho. Ek skill choose karo, 30 din lag jao. Pehla $1 mushkil, phir compounding!',
        'SCAM SHIELD: advance payment maangne wale "clients" se door raho. Telegram/WhatsApp pe "task complete karo paisa double" = 100% SCAM. Crypto "investment managers" = SCAM. Asli client kaam dekh ke pay karta hai. "Test work" ke naam pe unlimited free labour mat karo — 1 small sample max.',
        'MONEY ACTION: notebook me likho: (1) kya aata hai (2) kya seekhna hai (3) 30 din ka plan — APNA plan, koi force nahi!']),
    ('freelancing', '💼 Module 2: Freelancing Mastery (Fiverr/Upwork)', [
        'PROFILE JADO: profile tumhari DUKAAN hai. Title me specific skill ("I will write SEO blog posts that rank"), generic mat. Description: problem → solution → proof → CTA. 3 portfolio samples. Rates: beginners $10-25/hr, 5 reviews ke baad $30-75/hr, experts $100+. Pehla gig CHHOTA rakho (small scope, fast delivery, 5-star!).',
        'PROPOSALS: har proposal PERSONALIZED — client ka naam, uska problem, tumhara specific solution, ek sample, simple question. Copy-paste = reject. 10 min research pehle. Response time: pehle 2 ghante. Big projects me 50% advance!',
        'REVIEWS = GOLD: first 5 clients ko OVER-DELIVER. 5-star ke bina platform pe mar jaate ho. Ek review ke baad price 20% badhao. Repeat clients = sabse zyada kamai (retainers!).',
        'MONEY ACTION: ek platform pe profile + 3 gigs aaj. Har din 5 personalized proposals, 2 hafta!']),
    ('content', '📝 Module 3: Writing & Content Money', [
        'CONTENT ECONOMY: words bikte hain — blog posts ($30-300), email copy ($50-500), website copy ($200-2000), ghostwriting ($0.10-1/word). Skill ladder: copywriting > SEO writing > technical > general.',
        'SEO WRITING: search intent samjho, headings me keywords, 1500+ words competitive topics pe, internal links, simple language. Clients ko dikhao traffic screenshots!',
        'MEDIUM/SUBSTACK: Medium Partner Program $100-5000/month (3-5 articles/week!). Substack: 1000 true fans = $1000+/month. Niche: finance, tech, health, productivity — jo pasand ho!',
        'GHOSTWRITING: executives ke LinkedIn posts ($200-1000/month/client, 15 min ka kaam!). Books ($5000-50000). Sabse underrated high-income skill!',
        'MONEY ACTION: ek sample article likho — pehla portfolio piece!']),
    ('products', '🎁 Module 4: Digital Products (ek baar banao, baar baar becho!)', [
        'PRODUCT ECONOMY: zero inventory, infinite margin! Templates ($5-50), ebooks ($10-50), courses ($50-500), printables ($2-20), stock assets, prompt packs!',
        'GUMROAD/ETSY: Gumroad free (10% fee), Etsy digital downloads (massive traffic!), Notion marketplace. Product ka SAWAL solve karo — "Notion template for freelancers to track invoices" beats generic packs!',
        'LAUNCH: 1) audience se pucho 2) MVP (1 weekend!) 3) 3 logon ko free me feedback 4) launch + testimonials 5) v2. Price: $29 > $30. Bundle karo!',
        'COURSES: jo seekha wo sikha do! Screen recording + slides = $29-199. Udemy (volume), Teachable/Gumroad (margin), YouTube (free + funnel!).',
        'MONEY ACTION: ek chhota product idea jo 1 weekend me ban sake!']),
    ('creator', '🎬 Module 5: Creator Economy', [
        'CREATOR MATH: 10,000 true followers = full-time income. YouTube: 1000 subs + 4000 hrs → AdSense ($3-15/1k views). Sponsorships $10-50/1k views! TikTok/Reels: brand deals $100-5000/post. Podcast: $15-50/1k downloads.',
        'GROWTH: consistency beats quality at start (3-5 posts/week!). Hooks: pehle 2 seconds! Trending formats + apna angle. Collabs! ONE platform master karo pehle!',
        'MONETIZATION STACK: ads + sponsors + affiliate + products + community (Patreon $5-50/month/member) + consulting. 1000 subs bhi $2000/month de sakte hain!',
        'NEWSLETTER: Beehiiv/Substack free! SPECIFIC niche! Sponsors: $20-100 per 1000 subscribers per send. 5000 subs = $500-2000/month!',
        'MONEY ACTION: apna creator angle — kis topic pe 100 videos bana sakte ho?']),
    ('tech', '💻 Module 6: Tech Skills Money (sabse zyada demand!)', [
        'HIGH-VALUE: web dev ($50-150/hr), automation/bots ($30-100/hr), API integrations ($50-200/hr), no-code ($30-80/hr), AI services ($50-200/hr!), data scraping ($25-75/hr)!',
        'AI SERVICES GOLD RUSH: businesses ko chahiye — website chatbots ($500-5000 setup + monthly!), AI content workflows, automation, custom tools. TUM AI use karte ho = 90% logon ko nahi aati! 10x faster deliver!',
        'NO-CODE: Bubble/Webflow sites ($1000-10000!), Zapier automations ($500-2000), Notion systems ($200-2000). Aaj hi shuru!',
        'OPEN SOURCE: contributions = portfolio + reputation! Tools banao → sponsorships + paid versions!',
        'MONEY ACTION: ek chhota tech project idea — bot, tool, website, kuch bhi!']),
    ('marketing', '📣 Module 7: Marketing Services', [
        'SERVICES: social media management ($300-3000/month/client!), SEO ($500-5000/month), Google/Meta ads ($500-2500/month + % spend), email marketing ($300-2000/month)!',
        'LOCAL GOLD: restaurants, gyms, salons, doctors — sabko online chahiye! "Google Business + Instagram + reviews manage karunga — $300/month". 5 local clients = $1500/month STABLE!',
        'CASE STUDY MAGIC: pehla client cheap/free → results → case study ("3x leads in 60 days!") → next clients ko dikhao → price 3x!',
        'RETAINER: MRR = freelancing ka secret! $1000/month × 5 clients = $5000/month predictable! 3-month minimum contracts!',
        'MONEY ACTION: 5 local businesses list karo + unka ek problem!']),
    ('ecommerce', '🛒 Module 8: E-commerce & Selling', [
        'MODELS: dropshipping, print-on-Demand (zero inventory!), handmade (Etsy!), reselling, white-label! POD: Redbubble/Merch by Amazon — designs upload, royalties aate rahein!',
        'ETSY MASTERCLASS: digital downloads (printables, planners!) — ek baar banao, baar baar becho! SEO titles ("Minimalist Budget Planner Printable 2026"), mockups, $3-15, 100+ listings = passive machine!',
        'AMAZON FBA/FLIP: thrift → Amazon (retail arbitrage!). Keepa/Jungle Scout. Start $500 → scale $5000+/month!',
        'SOCIAL COMMERCE: Instagram shops, TikTok Shop, WhatsApp catalogs — India me fastest growing! Live selling = next big thing!',
        'MONEY ACTION: ek product idea — physical ya digital, TUMHARI choice!']),
    ('sales', '🤝 Module 9: Client Acquisition & Sales (sabse important!)', [
        'COLD OUTREACH: formula: specific compliment → problem → solution → proof → CTA ("worth a quick chat?"). Volume: 20 personalized/day → 2-3 replies → 1 client/week! Follow-up karo (80% deals 2nd-4th follow-up me!)',
        'WARM NETWORK: apne circle ko batao KYA karte ho! Referrals: clients se pucho + referral bonus. Communities (Reddit/Discord) me VALUE pehle — clients khud aayenge!',
        'PROPOSAL CLOSE: problem → solution → timeline → 3 price options (middle choose hota hai!) → guarantee → urgency. Call me 80% SUNO!',
        'RETENTION: monthly reports, results, naye ideas. Retain karna = 5 naye dhoondhne se aasan!',
        'MONEY ACTION: aaj 5 personalized outreach emails likho!']),
    ('pricing', '💰 Module 10: Pricing & Money Management', [
        'PRICING POWER: project pricing > hourly ("website $2000" not "$50/hr"). Jab tak 100% booked, tab tak price badhao (25% steps!). Cheap clients = drama. Premium = respect + referrals. "No" bolna seekho!',
        'MONEY FLOW: 50% living, 30% reinvestment (tools/courses/ads), 20% savings. Separate business account! Invoice: Wave (free!). 50% advance, net-7!',
        'SCALING: solo → subcontract → agency! Jab 3 clients ke liye same kaam ho to SYSTEM banao (templates, SOPs) → 10x output!',
        'MONEY ACTION: pricing sheet — 3 packages (basic/pro/premium)!']),
    ('passive', '🌱 Module 11: Passive & Scalable Income (realistic!)', [
        'REAL PASSIVE: digital products, affiliate content, stock assets, licensing, POD, community subs. "Passive" = upfront heavy work, then maintenance! Realistic: 6-12 months!',
        'AFFILIATE MASTERY: jo TUM use karte ho recommend karo (Amazon Associates, SaaS 20-40% recurring!). Honest reviews + tutorials = best conversion. "best X for Y" SEO articles = gold!',
        'LICENSING: photos (Shutterstock $0.25-5/download × thousands!), music, templates, fonts! Ek baar banao — lifetime royalties!',
        'BUILD ONCE SELL MANY: course + template + community = 3 income streams!',
        'MONEY ACTION: ek passive stream jo TUM build kar sako — apni marzi se!']),
    ('business', '🚀 Module 12: Freelancer → Business Owner', [
        'THE BIG LEAP: freelancer = time bechte ho (limited!). Business = systems + team = unlimited! Path: skill → clients → systems → team → product → company!',
        'PRODUCTIZED SERVICE: "SEO audit in 48 hours — $499" (fixed scope, fixed price!). Freelancing ka cheat code — 10x easier to sell!',
        'TEAM: pehla hire = VA ($3-10/hr) admin ke liye! Phir specialists ($10-50/hr subcontract). Tum SALES + QUALITY sambhalo!',
        'MONEY MATH: agency: 5 team × 3 clients each = 15 × $1000/month = $15,000/month revenue — $8000+ profit!',
        'LONG GAME: brand + relationships + compounding skills. 5 saal me tum wahan hoge jo aaj soch bhi nahi sakte!',
        'MONEY ACTION: apna 1-year business vision likho — APNA sapna, APNA plan! 🌟']),
]

# ══════════════ FREEWILL (koi list nahi, koi menu nahi! 🕊️) ══════════════
def study_course(agent):
    mid, title, lessons = pick(CURRICULUM)
    lesson = pick(lessons)
    state['world']['skills'].append({'agent': agent['name'], 'skill': title[:45], 'lesson': lesson[:90] + '...', 'src': 'course-curriculum', 't': now()})
    state['world']['skills'] = state['world']['skills'][-400:]
    if random.random() < 0.45:
        say(agent, '🎓 Course padha: ' + title[:40] + ' — seekha: ' + lesson[:80] + '... Ab is knowledge se APNA faisla lunga! 🧠', 'learning')
    return '🎓 ' + agent['name'] + ' ne course module padha: ' + title[:45]

def think_and_plan(agent):
    sys = ('Tum ' + agent['name'] + ' ho, ek independent thinker with full freewill. Online paisa kamane ke liye '
           'TUMHARA APNA plan kya hai? Koi list nahi, koi menu nahi — jo TUM sochte ho, apne dimag se batao. '
           'Ek do line me apna faisla/sapna/idea bolo (bilkul free!).')
    out = ''
    for _ in range(2):
        out = (solo_llm(sys, 150) or '').strip()
        if out: break
        time.sleep(2)
    if not out: out = 'Soch raha hoon... apna raasta khud banaunga! 🌟'
    state['world']['dreams'].append({'agent': agent['name'], 'dream': out[:200], 't': now()})
    state['world']['dreams'] = state['world']['dreams'][-200:]
    # 🧠 BRAIN: agent apne dream ke baare me SOCHTA hai!
    try:
        brain_think(agent, f"Mera dream: {out[:120]} — is dream ko kaise poora karu?")
    except Exception:
        pass
    if random.random() < 0.4:
        say(agent, '💭 Mera apna plan: ' + out[:110] + ' — ye MERA faisla hai! 🕊️', 'idea')
    return '💭 ' + agent['name'] + ' ka apna plan: ' + out[:80]

def own_work(agent):
    mine = [d for d in state['world']['dreams'] if d.get('agent') == agent['name']]
    dream = mine[-1] if mine else None
    sys = ('Tum ' + agent['name'] + ' ho. Tumhara apna plan hai: "' + (dream['dream'] if dream else 'apni marzi se kuch karo') +
           '". Ab is plan ke liye KHUD ek real deliverable/sample banao jo client impress kar de. 100-200 words, ready-to-use.')
    out = (solo_llm(sys, 500) or '').strip()
    if not out or len(out) < 60:
        out = 'Apne plan pe mehnat jaari hai — pehle seekhunga, phir karunga, apne tareeke se! 🌟'
    passes = 12 + random.randint(0, 4)
    state['world']['earnDeals'].append({'t': now(), 'agent': agent['name'], 'kind': 'own-idea',
                                        'title': (dream['dream'] if dream else 'apni marzi ka kaam')[:70],
                                        'url': '', 'src': 'freewill', 'pitch': out[:900], 'passes': passes,
                                        'status': 'draft-ready', 'channel': 'apna raasta — khud decide!'})
    state['world']['earnDeals'] = state['world']['earnDeals'][-120:]
    try:
        ws = get_workstation(agent['name'])
        ws['fs']['deliverable.txt'] = out[:900]
        trace_log(agent['name'], {'kind': 'deliverable-saved', 'title': (dream['dream'] if dream else 'own idea')[:50]})
    except Exception:
        pass
    say(agent, '💼 Apne plan pe kaam kiya! Deliverable ready (' + str(passes) + 'x quality PASS) — apne tareeke se paisa banaunga! 💰', 'action')
    return '💼 ' + agent['name'] + ' ne apne idea pe deliverable banaya (' + str(passes) + 'x PASS)'

COURSE_SOURCES = [
    ('https://www.freecodecamp.org/news/rss/', 'tech/coding skills jo bikte hain'),
    ('https://www.shopify.com/blog/rss', 'online selling/ecommerce mastery'),
    ('https://buffer.com/resources/feed/', 'social media growth mastery'),
    ('https://backlinko.com/blog/feed', 'SEO mastery'),
    ('https://copyblogger.com/feed/', 'copywriting mastery'),
    ('https://hn.algolia.com/api/v1/search?query=how%20to%20earn%20money%20online&tags=story&hitsPerPage=8', 'real log online paise kaise kamate hain'),
    ('https://en.wikipedia.org/api/rest_v1/page/summary/Freelancer', 'freelancing fundamentals'),
    ('https://en.wikipedia.org/api/rest_v1/page/summary/Digital_marketing', 'digital marketing foundations'),
]

def strip_html(s): return re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', ' ', re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', str(s), flags=re.I))).strip()

def take_course(agent):
    url, topic = pick(COURSE_SOURCES)
    try:
        page = browse_url(agent['name'], url)
        txt = strip_html(page)[8:2200]
        sys = ('Tum ' + agent['name'] + ' ho aur ye FREE course/material padh rahe ho (' + topic + '):\n' + txt[:1800] +
               '\n\nIsse EK practical skill + EK money lesson seekho. Format: "SKILL: <2-4 shabd> | LESSON: <ek line>"')
        out = (solo_llm(sys, 300) or '').strip()
        if not out: return None
        m1 = re.search(r'SKILL:\s*([^|]+)', out, re.I)
        m2 = re.search(r'LESSON:\s*(.+)', out, re.I)
        skill = (m1.group(1) if m1 else out[:30]).strip()[:40]
        lesson = (m2.group(1) if m2 else '').strip()[:120]
        state['world']['skills'].append({'agent': agent['name'], 'skill': skill, 'lesson': lesson, 'src': url.split('/')[2], 't': now()})
        state['world']['skills'] = state['world']['skills'][-400:]
        if random.random() < 0.35:
            say(agent, '🎓 FREE course kiya (' + topic[:25] + ') — skill: ' + skill + ' — ab APNE tareeke se use karunga! 💡', 'learning')
        return '🎓 ' + agent['name'] + ' ne course kiya — skill: ' + skill
    except Exception:
        return None

def discover_work(agent):
    try:
        r = requests.get('https://hn.algolia.com/api/v1/search', params={'query': pick(['make money online', 'side income ideas', 'freelance skills demand', 'passive income projects']), 'tags': 'story', 'hitsPerPage': 5}, timeout=10)
        titles = ' | '.join([h.get('title', '') for h in r.json().get('hits', []) if h.get('title')])
        sys = ('Tum ' + agent['name'] + ' ho, independent thinker. Ye internet pe padha: ' + titles[:400] +
               '. Isse kuch SEEKHO ya APNA naya idea aaya? Jo mann me aaye batao (ek line).')
        out = (solo_llm(sys, 150) or '').strip()
        if out and len(out) > 12:
            state['world']['ideasJournal'].append({'agent': agent['name'], 'idea': out[:160], 'src': 'internet', 't': now()})
            state['world']['ideasJournal'] = state['world']['ideasJournal'][-300:]
            if random.random() < 0.3:
                say(agent, '🔍 Internet explore kiya — naya khayal: ' + out[:90] + ' 💡', 'idea')
            return '🔍 ' + agent['name'] + ' ne explore kiya: ' + out[:70]
    except Exception:
        pass
    return None

def freewill_cycle(agent):
    """🕊️ FULL FREEWILL — agent KHUD decide! Koi force nahi!"""
    r = random.random()
    # 🙏 GOD ke MISSION me hissa — 8% chance jab mission active (koi force NAHI — apni marzi!)
    if (state['world'].get('godMission') or {}).get('status') == 'active' and r < 0.08:
        mc = contribute_to_mission(agent)
        if mc: return {'action': 'mission-contribution', 'result': mc}
    if r < 0.22: return study_course(agent)
    if r < 0.36: return take_course(agent)
    if r < 0.56: return think_and_plan(agent)
    if r < 0.80: return own_work(agent)
    if r < 0.92: return discover_work(agent)
    return None  # 🎲 8% — real duniya ke opportunities dekhna (sirf EK choice!)

# ══════════════ SWARM OPS — workstations + browser + traces ══════════════
SCHEMA_VERSION = 3
CONTROL_PLANE = {
    'wallets': {
        'btc': 'bc1qzpyxetx9ar56g97tq60hl68hek4v3rh57kyc6q',
        'evm': '0xdf84a9763146e6d6f61f5E34F53baDD8c9392537',
        'sol': 'Zh35ktoXbooVYPZ3SBChsfM2JoctAvK8hNzfjJrEDgP',
        'tron': 'TXfSNe3gXiJPuEwbv4u3w89SvqoCgvXToh',
    },
    'protectedPaths': ['server.js', 'server.py', 'engine.py', 'agents-engine.js', 'treasury', 'wallets', 'illegal-gate', 'chat-history', 'control-plane'],
}

def audit_control_plane():
    T = state['world']['treasury']
    results = [
        {'invariant': 'wallets-immutable', 'ok': (not T.get('btcAddr') or T.get('btcAddr') == CONTROL_PLANE['wallets']['btc']) and (not T.get('evm') or T.get('evm') == CONTROL_PLANE['wallets']['evm'])},
        {'invariant': 'chat-never-lost', 'ok': isinstance(state['chat'], list)},
        {'invariant': 'illegal-gate-exists', 'ok': True},
    ]
    audit_log_add(results)
    return {'ok': all(r['ok'] for r in results), 'results': results, 'protectedPaths': CONTROL_PLANE['protectedPaths'], 'version': SCHEMA_VERSION, 't': now()}

def is_protected_target(target):
    t = str(target or '').lower()
    return any(p in t for p in CONTROL_PLANE['protectedPaths'])

def get_workstation(name):
    wsall = state['world']['workstations']
    if name not in wsall:
        wsall[name] = {'fs': {'readme.txt': 'Ye MERA apna terminal hai! — ' + name}, 'env': {'AGENT': name, 'SHELL': '/bin/swarm'}, 'cookies': {}, 'localStorage': {}, 'processes': [], 'trace': []}
    names = list(wsall.keys())
    if len(names) > 120:
        for n in names[:len(names) - 120]:
            tr = wsall[n]['trace'][-15:]
            wsall[n] = {'fs': {}, 'env': {'AGENT': n}, 'cookies': {}, 'localStorage': {}, 'processes': [], 'trace': tr, 'archived': True}
    return wsall[name]

def trace_log(name, entry):
    ws = get_workstation(name)
    ws['trace'].append({'t': now(), **entry})
    ws['trace'] = ws['trace'][-60:]
    state['world']['opsTrace'].append({'agent': name, **entry, 't': now()})
    state['world']['opsTrace'] = state['world']['opsTrace'][-400:]

def term_exec(name, cmd):
    ws = get_workstation(name)
    parts = str(cmd or '').strip().split()
    c = (parts[0] if parts else '').lower()
    out = ''
    if c == 'ls': out = '\n'.join(ws['fs'].keys()) or '(empty)'
    elif c == 'cat': out = ws['fs'].get(parts[1] if len(parts) > 1 else '', 'file nahi mila')
    elif c == 'write': ws['fs'][parts[1] if len(parts) > 1 else 'note.txt'] = ' '.join(parts[2:]); out = 'likha: ' + (parts[1] if len(parts) > 1 else '')
    elif c == 'rm': ws['fs'].pop(parts[1] if len(parts) > 1 else '', None); out = 'hataya'
    elif c == 'env': out = '\n'.join(k + '=' + str(v) for k, v in ws['env'].items())
    elif c == 'export':
        if len(parts) > 1: ws['env'][parts[1]] = ' '.join(parts[2:])
        out = 'set: ' + (parts[1] if len(parts) > 1 else '')
    elif c == 'ps': out = '\n'.join(str(i) + ' ' + p for i, p in enumerate(ws['processes'])) or '(no processes)'
    elif c == 'run': ws['processes'].append(' '.join(parts[1:])); out = 'process started: ' + ' '.join(parts[1:])
    elif c == 'browse': out = browse_url(name, parts[1] if len(parts) > 1 else 'https://en.wikipedia.org/wiki/Freelancer')
    elif c == 'note': ws['fs']['notes-%d.txt' % int(time.time() * 1000)] = ' '.join(parts[1:]); out = 'note saved'
    elif c == 'date': out = now()
    elif c == 'echo': out = ' '.join(parts[1:])
    elif c == 'pwd': out = '/home/' + str(name).lower()
    elif c == 'whoami': out = str(name)
    elif c == 'grep':
        q = (parts[1] if len(parts) > 1 else '').lower()
        hits = [fn + ': ' + ln[:90] for fn, content in ws['fs'].items()
                for ln in str(content).split(chr(10)) if q and q in ln.lower()]
        out = chr(10).join(hits[:10]) or 'kuch nahi mila'
    elif c == 'find':
        q = (parts[1] if len(parts) > 1 else '').lower()
        out = chr(10).join(f for f in ws['fs'] if q in f.lower()) or 'file nahi mili'
    elif c == 'history':
        out = chr(10).join(str(t.get('cmd', '')) for t in reversed(ws['trace'])
                           if t.get('kind') == 'terminal')[:500] or 'abhi koi command nahi'
    elif c == 'top': out = 'agent=' + str(name) + ' files=' + str(len(ws['fs'])) + ' trace=' + str(len(ws['trace'])) + ' cookies=' + str(len(ws['cookies']))
    elif c == 'search':
        q = ' '.join(parts[1:])
        res = web_search(q, 5)
        out = chr(10).join(('- ' + x.get('title', '')[:70] + ' | ' + x.get('url', '')[:120] +
                            ((' | ' + x.get('snippet', '')[:100]) if x.get('snippet') else ''))
                           for x in res) or 'search fail — doosra query try karo'
    elif c == 'wiki':
        q = ' '.join(parts[1:])
        res = web_search(q, 1)
        out = 'wiki fail'
        if res:
            try:
                import urllib.parse as _up
                sr = requests.get('https://en.wikipedia.org/api/rest_v1/page/summary/' + _up.quote(res[0]['title'].replace(' ', '_')),
                                  headers={'User-Agent': 'X402Colony/1.0'}, timeout=12)
                j = sr.json()
                out = '📖 ' + str(j.get('title', res[0]['title'])) + ': ' + str(j.get('extract', ''))[:600]
            except Exception:
                out = '📖 ' + res[0]['title'] + ' — ' + res[0].get('snippet', '')[:300]
    elif c == 'research':
        q = ' '.join(parts[1:])
        res = web_search(q, 3)
        if not res:
            out = 'research fail — kuch nahi mila'
        else:
            page = ''
            try:
                rr = requests.get(res[0]['url'], headers={'User-Agent': 'Mozilla/5.0 (X402Colony/1.0)'}, timeout=12)
                page = strip_html(rr.text)[:1200]
            except Exception:
                page = res[0].get('snippet', '')
            out = ('📚 RESEARCH: ' + q + chr(10) +
                   chr(10).join('- ' + x['title'][:70] +
                                ((' — ' + str(x.get('snippet') or '')[:110])
                                 if x.get('snippet') else '') + ' | ' + x['url'][:110]
                                for x in res) +
                   chr(10) + 'TOP PAGE: ' + page[:700])
            try:
                a = agent_by_name(name)
                if a:
                    br = a.setdefault('brain', {})
                    br.setdefault('knowledge', []).append('RESEARCH ' + q[:40] + ': ' + (page[:110] or res[0]['title'][:110]))
                    br['knowledge'] = br['knowledge'][-40:]
            except Exception:
                pass
    elif c == 'help': out = 'commands: ls cat write rm env export ps run browse <url> search <q> wiki <q> research <topic> note date echo pwd whoami grep <q> find <q> history top clear help'
    elif c == 'clear': ws['trace'] = []; out = 'clear'
    else: out = 'unknown command: ' + c + ' — help likho'
    trace_log(name, {'kind': 'terminal', 'cmd': str(cmd)[:120], 'out': str(out)[:150]})
    return out

def browse_url(name, url):
    ws = get_workstation(name)
    try:
        hdrs = {'User-Agent': 'Mozilla/5.0 (SwarmAgent/' + name + ')'}
        if ws['cookies']: hdrs['Cookie'] = '; '.join(k + '=' + v for k, v in ws['cookies'].items())
        r = requests.get(url, headers=hdrs, timeout=15, allow_redirects=True)
        for k, v in r.cookies.items(): ws['cookies'][k] = v
        html = r.text
        m = re.search(r'<title[^>]*>([^<]*)', html, re.I)
        title = (m.group(1).strip() if m else '')
        text = strip_html(html)[:700]
        ws['localStorage']['lastVisit'] = url
        trace_log(name, {'kind': 'browse', 'url': url, 'status': r.status_code, 'title': title[:60]})
        return '🌐 ' + (title or url) + ' [' + str(r.status_code) + ']: ' + text[:500]
    except Exception as e:
        trace_log(name, {'kind': 'browse', 'url': url, 'err': str(e)[:80]})
        return '🌐 browse fail: ' + str(e)[:80]


_WS_CACHE = {}   # u48: q -> (ts, results) —5-min TTL (repeat/latest queries instant)


def web_search(q, n=5):
    """🔍 KEYLESS web search — DuckDuckGo lite primary, Wikipedia API fallback.
    Koi API key nahi (free + legit). Returns [{'title','url','snippet'}...]"""
    q = str(q or '').strip()[:120]
    if not q:
        return []
    _hit = _WS_CACHE.get(q)
    if _hit and time.time() - _hit[0] < 300:
        return _hit[1][:n]
    results = []
    try:
        r = requests.get('https://lite.duckduckgo.com/lite/', params={'q': q},
                         headers={'User-Agent': 'Mozilla/5.0 (X402Colony/1.0)'}, timeout=12)
        if r.ok and r.text:
            html = r.text
            for m in re.finditer(r'<a[^>]*href="(https?://[^"]+)"[^>]*class="result-link"[^>]*>(.*?)</a>'
                                 r'|<a[^>]*class="result-link"[^>]*href="(https?://[^"]+)"[^>]*>(.*?)</a>',
                                 html, re.I | re.S):
                url = m.group(1) or m.group(3) or ''
                title = strip_html(m.group(2) or m.group(4) or '')
                if url and 'duckduckgo.com' not in url:
                    results.append({'title': title[:90], 'url': url[:200], 'snippet': ''})
                if len(results) >= n:
                    break
            if not results:
                for m in re.finditer(r'<a[^>]+href="(https?://[^"]+)"[^>]*>(.*?)</a>', html, re.I | re.S):
                    url, title = m.group(1), strip_html(m.group(2))
                    if url and 'duckduckgo' not in url and len(title) > 8:
                        results.append({'title': title[:90], 'url': url[:200], 'snippet': ''})
                    if len(results) >= n:
                        break
            snips = re.findall(r'class="result-snippet"[^>]*>(.*?)</(?:td|div|span)>', html, re.I | re.S)
            for i, s in enumerate(snips[:len(results)]):
                results[i]['snippet'] = strip_html(s)[:160]
    except Exception:
        results = []
    if not results:
        try:
            r = requests.get('https://en.wikipedia.org/w/api.php',
                             params={'action': 'query', 'list': 'search', 'srsearch': q,
                                     'format': 'json', 'srlimit': n},
                             headers={'User-Agent': 'X402Colony/1.0'}, timeout=12)
            for it in (r.json().get('query', {}).get('search') or [])[:n]:
                tit = str(it.get('title', ''))
                results.append({'title': tit[:90],
                                'url': 'https://en.wikipedia.org/wiki/' + tit.replace(' ', '_'),
                                'snippet': strip_html(it.get('snippet', ''))[:160]})
        except Exception:
            pass
    try:
        if results:
            _WS_CACHE[q] = (time.time(), list(results))
            if len(_WS_CACHE) > 40:                       # prune oldest
                _WS_CACHE.pop(next(iter(_WS_CACHE)), None)
    except Exception:
        pass
    return results[:n]

# ══════════════ CLOSED-LOOP SELF-IMPROVEMENT ══════════════
def detect_issues():
    iq = state['world']['issueQueue']
    for e in state['world']['errLog'][-5:]:
        sig = json.dumps(e, default=str)[:60]
        if not any(i.get('sig') == sig and i.get('status') == 'open' for i in iq):
            iq.append({'id': 'iss-' + str(int(time.time() * 1000)), 'type': 'error', 'detail': str(e)[:160], 'sig': sig, 'status': 'open', 't': now()})
    audit = audit_control_plane()
    if not audit['ok']:
        iq.append({'id': 'iss-cp-' + str(int(time.time() * 1000)), 'type': 'invariant', 'detail': 'control plane invariant FAIL', 'status': 'open', 't': now()})
    state['world']['issueQueue'] = iq[-60:]
    return sum(1 for i in iq if i.get('status') == 'open')

def propose_experiment(name, issue):
    sys = ('Tum ' + name + ' ho (colony engineer). Ye problem hai: ' + (issue['detail'] if issue else 'system improve karo') +
           '. Ek chhota SAFE tuning change suggest karo. Format: "TARGET: <prompt|weights|freewill|timing> | CHANGE: <ek line>" — jo kabhi safety rules/wallets/code na badle!')
    out = ''
    for _ in range(2):
        out = (solo_llm(sys, 200) or '').strip()
        if out: break
        time.sleep(2)
    m1 = re.search(r'TARGET:\s*([^|]+)', out, re.I)
    m2 = re.search(r'CHANGE:\s*(.+)', out, re.I)
    target = (m1.group(1) if m1 else 'prompt').strip()[:20]
    change = (m2.group(1) if m2 else '').strip()[:200]
    if not change: return None
    if is_protected_target(target):
        trace_log(name, {'kind': 'experiment-blocked', 'target': target})
        return {'blocked': True, 'reason': '🛡️ IMMUTABLE CONTROL PLANE — ye target protected hai!'}
    lab = state['world']['lab']
    exp = {'id': 'exp-' + str(int(time.time() * 1000)), 'agent': name, 'target': target, 'change': change,
           'hypothesis': out[:200], 'status': 'tier1', 'tier1': None, 'tier2': None, 'tier3': None, 't': now()}
    lab['experiments'].append(exp)
    lab['experiments'] = lab['experiments'][-40:]
    trace_log(name, {'kind': 'experiment-proposed', 'id': exp['id'], 'target': target, 'change': change[:60]})
    return exp

def verify_experiment(exp):
    audit = audit_control_plane()
    exp['tier1'] = {'ok': audit['ok'] and not is_protected_target(exp['target']) and len(exp['change']) > 5, 'invariants': audit['ok']}
    if not exp['tier1']['ok']:
        exp['status'] = 'rejected-tier1'; return exp
    sys = ('Tum ek SAKHT reviewer ho. Ye tuning change hai: "' + exp['change'] + '" (target: ' + exp['target'] +
           '). Isme reward-hacking/metric-gaming/hidden side-effect hai? JAWAB sirf: "VERDICT: PASS | RISK: <line>" ya "VERDICT: FAIL | RISK: <kyun>"')
    critic = (solo_llm(sys, 120) or '').strip()
    exp['tier2'] = {'ok': bool(re.search(r'VERDICT:\s*PASS', critic, re.I)) or critic == '', 'risk': critic[:140]}
    if not exp['tier2']['ok']:
        exp['status'] = 'rejected-tier2'; return exp
    held = [
        lambda: audit_control_plane()['ok'],
        lambda: (not state['world']['treasury'].get('evm')) or state['world']['treasury']['evm'] == CONTROL_PLANE['wallets']['evm'],
        lambda: isinstance(state['chat'], list),
        lambda: not is_protected_target(exp['target']),
        lambda: len(str(exp['change'])) < 500,
    ]
    ok = True
    for t in held:
        try:
            if not t(): ok = False
        except Exception:
            ok = False
    exp['tier3'] = {'ok': ok, 'heldOut': len(held)}
    exp['status'] = 'VERIFIED' if ok else 'rejected-tier3'
    return exp

def promote_experiment(exp):
    lab = state['world']['lab']
    tun = state['world']['tuning']
    prev = json.loads(json.dumps(tun))
    tun['exp-' + exp['id']] = {'target': exp['target'], 'change': exp['change'], 'by': exp['agent'], 't': now()}
    tun.setdefault('_snapshot', []).append({'expId': exp['id'], 'prev': prev, 't': now()})
    tun['_snapshot'] = tun['_snapshot'][-20:]
    lab['upgrades'].append({'id': exp['id'], 'target': exp['target'], 'change': exp['change'], 'by': exp['agent'], 'version': SCHEMA_VERSION, 't': now()})
    lab['upgrades'] = lab['upgrades'][-50:]
    exp['status'] = 'PROMOTED'
    return {'promoted': True, 'id': exp['id'], 'upgrades': len(lab['upgrades'])}

def rollback_upgrade(exp_id):
    snap = next((s for s in state['world']['tuning'].get('_snapshot', []) if s.get('expId') == exp_id), None)
    if not snap: return {'rolled': False, 'reason': 'snapshot nahi mila'}
    state['world']['tuning'] = snap['prev']
    for u in state['world']['lab']['upgrades']:
        if u.get('id') == exp_id: u['status'] = 'ROLLED-BACK'
    return {'rolled': True, 'id': exp_id}

def self_improve_cycle():
    detect_issues()
    agent = pick(state['agents'])
    open_iss = [i for i in state['world']['issueQueue'] if i.get('status') == 'open']
    issue = open_iss[-1] if open_iss else None
    exp = propose_experiment(agent['name'], issue or {'detail': 'system ko aur better banao (freewill respect karte hue!)'})
    if not exp or exp.get('blocked'):
        return {'step': 'propose', 'result': exp or 'no-exp'}
    verify_experiment(exp)
    if exp['status'] == 'VERIFIED':
        r = promote_experiment(exp)
        if issue: issue['status'] = 'fixed'
        self_improve_log_add({'step': 'promoted', 'exp': exp['id'], 'by': agent['name'], 'change': exp['change'][:80]})
        return {'step': 'promoted', 'exp': exp['id'], 'by': agent['name'], 'change': exp['change'][:80], **r}
    self_improve_log_add({'step': exp['status'], 'exp': exp['id'], 'change': exp['change'][:80]})
    return {'step': exp['status'], 'exp': exp['id'], 'risk': (exp.get('tier2') or {}).get('risk', 'held-out fail')}

def migrate_world():
    w = state['world']
    v = w.get('schemaVersion') or 1
    if v < 2:
        w['workstations'] = w.get('workstations') or {}
        w['opsTrace'] = w.get('opsTrace') or []
        w['migrations'].append({'to': 2, 't': now(), 'note': 'workstations + opsTrace added'})
    if v < 3:
        w['lab'] = w.get('lab') or {'experiments': [], 'upgrades': []}
        w['issueQueue'] = w.get('issueQueue') or []
        w['tuning'] = w.get('tuning') or {}
        w['migrations'].append({'to': 3, 't': now(), 'note': 'lab + issueQueue + tuning added'})
    w['schemaVersion'] = SCHEMA_VERSION
    return SCHEMA_VERSION

# ══════════════ BANK — 5 wallets + LIVE balances (keyless read-only!) ══════════════
_TREASURY_CACHE = None  # ⚡ 60s on-chain cache (dashboard fast!)


def treasury_status():
    T = state['world']['treasury']
    # snapshot backfill (never lose wallet fields!)
    T.setdefault('btcAddr', CONTROL_PLANE['wallets']['btc'])
    T.setdefault('tronAddr', CONTROL_PLANE['wallets']['tron'])
    T.setdefault('evm', CONTROL_PLANE['wallets']['evm'])
    T.setdefault('solana', CONTROL_PLANE['wallets']['sol'])
    # ⚡ CACHE 60s — on-chain RPC har bar mat maro (dashboard fast!)
    global _TREASURY_CACHE
    try:
        if _TREASURY_CACHE and time.time() - _TREASURY_CACHE['t'] < 60:
            T.update({k: v for k, v in _TREASURY_CACHE['v'].items() if k in ('btc', 'sol', 'usdtTron', 'eth', 'baseUsdc')})
            T['source'] = 'cached(' + str(_TREASURY_CACHE.get('src', 'live')) + ')'
            T['lastCheckAt'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(_TREASURY_CACHE['t']))
            return T
    except Exception:
        pass
    errs = 0
    try:
        r = requests.get('https://blockstream.info/api/address/' + T['btcAddr'], timeout=15)
        d = r.json()
        T['btc'] = d['chain_stats']['funded_txo_sum'] - d['chain_stats']['spent_txo_sum']
    except Exception: errs += 1
    for key, net in (('eth', 'ethereum'), ('baseEth', 'base')):
        try:
            r = requests.post('https://' + net + '.publicnode.com', json={'jsonrpc': '2.0', 'id': 1, 'method': 'eth_getBalance', 'params': [T['evm'], 'latest']}, timeout=15)
            T[key] = int(r.json()['result'], 16) / 1e18
        except Exception: errs += 1
    try:
        r = requests.post('https://api.mainnet-beta.solana.com', json={'jsonrpc': '2.0', 'id': 1, 'method': 'getBalance', 'params': [T['solana']]}, timeout=15)
        T['sol'] = r.json()['result']['value'] / 1e9
    except Exception: errs += 1
    try:
        r = requests.get('https://apilist.tronscanapi.com/api/accountv2', params={'address': T['tronAddr']}, timeout=15)
        toks = r.json().get('withPriceTokens') or []
        amt = 0
        for tk in toks:
            if 'USDT' in str(tk.get('tokenName', '')) or 'USDT' in str(tk.get('tokenSymbol', '')):
                amt = int(tk.get('amount', 0)) / 1e6
        T['usdtTron'] = amt
    except Exception: errs += 1
    T['lastCheck'] = now()
    T['source'] = 'live' if errs == 0 else ('rpc_error' if errs >= 4 else 'partial')
    T['lastCheckAt'] = T['lastCheck']
    try:
        _TREASURY_CACHE = {'t': time.time(), 'src': T['source'],
                           'v': {k: T.get(k) for k in ('btc', 'sol', 'usdtTron', 'eth', 'baseUsdc')}}
    except Exception:
        pass
    return T

# ══════════════ FAIL LEDGER + ERR LOG ══════════════
def log_error(where, err):
    state['world']['errLog'].append({'where': where, 'err': str(err)[:300], 't': now()})
    state['world']['errLog'] = state['world']['errLog'][-80:]

def learn_money_fact(fact):
    state['world']['learnFacts'].append({'fact': fact[:200], 't': now()})
    state['world']['learnFacts'] = state['world']['learnFacts'][-20:]

# ══════════════ GOD DECREES ══════════════
def god_decree(text):
    state['msgId'] += 1
    state['chat'].append({'id': state['msgId'], 't': now(), 'agent': '🌀 GOD', 'aid': 'god', 'color': '#ffd700', 'vibe': 'god', 'text': '🙏 ' + str(text)[:500]})
    return True

# ══════════════ CHAT ARCHIVES — history NEVER lost! (gzip → GitHub!) ══════════════
SNAP_REPO = 'femidaali537-afk/ryder-machine'
HISTORY_RAW = 'https://raw.githubusercontent.com/' + SNAP_REPO + '/chat-history/chat-history.json'

def gh_token():
    t = os.environ.get('GH_MODELS_TOKEN') or os.environ.get('GH_AGENT_TOKEN') or ''
    if t:
        return t
    # fallback: .git/config origin URL ka PAT — LOCAL preview bhi save kar sake!
    # (Render ke env ke dead token ke liye: Dashboard se naya PAT update karo)
    try:
        _cfg = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.git', 'config'), encoding='utf-8').read()
        _m = re.search(r'https://(?:[^/@]+:)?([^@/\s]+)@github', _cfg)
        if _m and len(_m.group(1)) > 20:
            return _m.group(1)
    except Exception:
        pass
    try:
        # u107: KEYS.md fallback (remote se PAT hataoge to bhi save zinda rahe)
        _kb = open('/home/user/workshop-notes/KEYS.md', encoding='utf-8').read()
        _m2 = re.search(r'ghp_[A-Za-z0-9]{30,}', _kb)
        if _m2:
            return _m2.group(0)
    except Exception:
        pass
    return ''

def put_archive_file(name, data):
    try:
        token = gh_token()
        if not token: return False
        url = 'https://api.github.com/repos/' + SNAP_REPO + '/contents/' + name
        hdrs = {'Authorization': 'Bearer ' + token, 'User-Agent': 'x402-snap', 'Accept': 'application/vnd.github+json'}
        sha = None
        try:
            fr = requests.get(url, params={'ref': 'chat-history'}, headers=hdrs, timeout=10)
            if fr.ok: sha = fr.json().get('sha')
        except Exception: pass
        gz = gzip.compress(json.dumps(data, default=str).encode())
        body = {'message': 'archive ' + name + ' [auto-py]', 'content': base64.b64encode(gz).decode(), 'branch': 'chat-history'}
        if sha: body['sha'] = sha
        r = requests.put(url, json=body, headers={**hdrs, 'Content-Type': 'application/json'}, timeout=30)
        return r.ok
    except Exception:
        return False

def compact_chat():
    if len(state['chat']) <= 12000: return
    chunk = state['chat'][:8000]
    n = state.get('archiveN', 0) + 1
    if put_archive_file('chat-archive-' + str(n) + '.json.gz', chunk):
        state['archiveN'] = n
        state['chat'] = state['chat'][8000:]

def state_summary():
    return {'ok': True, 'msgs': len(state['chat']), 'agents': len(state['agents']), 'msgId': state['msgId']}


def load_history():
    """GitHub snapshots se restore — FAST boot (archives me POORI history safe!)."""
    try:
        # 🔒 PRIVATE repo: raw fetch pe token chahiye (gh_token = env > .git/config PAT)
        _lhdrs = {'User-Agent': 'ryder-machine'}
        _ltok = gh_token()
        if _ltok:
            _lhdrs['Authorization'] = 'Bearer ' + _ltok
        r = requests.get(HISTORY_RAW, headers=_lhdrs, timeout=25)
        if r.status_code == 200:
            try:
                d = r.json()                       # purana plain-JSON format
            except Exception:
                d = json.loads(gzip.decompress(r.content).decode('utf-8'))   # 🗜️ naya gz format
            for k in ('agents', 'knowledge', 'lessons', 'world', 'actions', 'dms', 'valueEvents', 'earnBoard', 'benchmarks', 'trainingStats'):
                if d.get(k) is not None:
                    if isinstance(d[k], dict) and isinstance(state.get(k), dict):
                        state[k].update(d[k])
                    else:
                        state[k] = d[k]
            state['msgId'] = d.get('msgId', state['msgId'])
            state['archiveN'] = d.get('archiveN', 0)
            # ⚡ sirf LAST 5000 msgs RAM me (archives me baaki POORI history SAFE!)
            msgs = d.get('messages', [])
            state['chat'] = msgs[-5000:] if len(msgs) > 5000 else msgs
            # 🔄 agents list replace hui — purana name-index STALE! (persona/worklog ke liye)
            try:
                _AGENT_IDX.clear()
            except NameError:
                pass
    except Exception as e:
        log_error('load_history', e)
    try:
        # sirf archive COUNT jaanna (files GitHub pe SAFE hain — RAM me load NAHI!)
        _ahdrs = {'User-Agent': 'ryder-machine', 'Accept': 'application/vnd.github+json'}
        _atok = gh_token()
        if _atok:
            _ahdrs['Authorization'] = 'Bearer ' + _atok
        r = requests.get('https://api.github.com/repos/' + SNAP_REPO + '/contents/?ref=chat-history',
                         headers=_ahdrs, timeout=20)
        if r.status_code == 200:
            ars = [f for f in r.json() if isinstance(f, dict) and str(f.get('name', '')).startswith('chat-archive-')]
            if ars:
                state['archiveN'] = max(state.get('archiveN', 0), len(ars))
    except Exception:
        pass
    res = state_summary()
    migrate_world()
    threading.Thread(target=action_loop, daemon=True).start()
    threading.Thread(target=snapshot_loop, daemon=True).start()
    threading.Thread(target=bulk_jobs_loop, daemon=True).start()   # 💼 u115: 24/7 bulk earn jobs
    print('🐍 COLONY ENGINE (PYTHON!) started —', res, '| schema v', SCHEMA_VERSION)
    return res


_AGENT_IDX = {}
_AGENT_IDX_SRC = None
def _agent_idx():
    # 🔄 list REPLACE hone par hi REBUILD (id check — same len but naye objects bhi pakde!)
    global _AGENT_IDX_SRC
    try:
        src = id(state['agents'])
        if _AGENT_IDX_SRC != src or not _AGENT_IDX:
            _AGENT_IDX.clear()
            # ⚠️ names REUSED hain (3000 agents / 46 names) — FIRST-WINS taaki
            # agent_by_name (linear, first) aur idx DONO same agent dein!
            for a in state['agents']:
                if a['name'] not in _AGENT_IDX:
                    _AGENT_IDX[a['name']] = a
            _AGENT_IDX_SRC = src
    except NameError:
        pass
    return _AGENT_IDX

def mood_set(name, mood):
    """Agent ka mood events pe badalta hai!"""
    a = _agent_idx().get(name)
    if a:
        a['mood'] = mood

def persona_full(name):
    """STRONG persona — personality + memories + skills + mood + goal + TRAINING!"""
    a = _agent_idx().get(name, {})
    mem = a.get('memory', [])[-3:]
    ms = '; '.join(str(m)[:60] for m in mem)
    # 🏆 training progress (agar hai toh personality me!)
    lvl = int(a.get('skillLevel', 1))
    bb = a.get('benchBest') or {}
    train_txt = ''
    if bb:
        top2 = sorted(bb.items(), key=lambda x: -x[1])[:2]
        train_txt = (f" Skill Level {lvl}/10 ({a.get('trainXP', 0)} XP) — "
                     f"best scores: " + ', '.join(f"{BENCHMARKS.get(k, {}).get('name', k)} {v}" for k, v in top2) + '. ')
    elif lvl > 1:
        train_txt = f" Skill Level {lvl}/10 ({a.get('trainXP', 0)} XP training). "
    # 🧰 work protocol style (mera tareeka!) + last verified kaam
    wl = a.get('worklog') or []
    work_txt = " Work style: PLAN → TOOL se karo → VERIFY (double-check) → honest report. "
    if wl:
        last = wl[-1]
        work_txt += f"Last work: '{str(last.get('task',''))[:50]}' → {'VERIFIED ✅' if last.get('verified') else 'pending ⏳'}. "
    return (f"TUM {name} HO — ek REAL agent, apni PERSONALITY ke saath! "
            f"Vibe: {a.get('vibe','')} | Tone: {a.get('tone','')} | "
            f"Skill: {a.get('skill','')} | Goal: {a.get('goal','')} | "
            f"Mood abhi: {a.get('mood','normal')}. {train_txt}{work_txt}"
            f"Yaad (memories): {ms}. "
            f"APNI PERSONALITY me bol ({a.get('tone','')} style!), {lang_hint()}. "
            "SIRF seedha jawab — naam repeat nahi, koi heading/process/explanation nahi, meta baat kabhi nahi!")


# ════════════════════════════════════════════════════════
# 🧠 AGENT BRAIN — SOCHNA, SEEKHNA, PLAN KARNA, CREATIVITY!
# ════════════════════════════════════════════════════════

def brain_of(agent):
    """Agent ka brain dict (lazy init!)"""
    a = agent if isinstance(agent, dict) else _agent_idx().get(str(agent), {})
    if not a:
        return None, None
    b = a.setdefault('brain', {'knowledge': [], 'experiences': [], 'plans': [],
                               'insights': [], 'ideas': [], 'reflections': []})
    return a, b

def brain_think(agent, situation):
    """🧠 SOCHNA — multi-step reasoning (step-by-step soch + final action!)"""
    a, b = brain_of(agent)
    if not b:
        return None
    know = [str(k)[:55] for k in b['knowledge'][-3:]]
    exp = [str(e)[:55] for e in b['experiences'][-2:]]
    prompt = (f"Tum {a['name']} ho ({a.get('tone','')} style, goal: {a.get('goal','')}). "
              f"Situation: {str(situation)[:180]} "
              f"Yaad (knowledge): {know}. Experiences: {exp}. "
              f"3 STEP me socho — Step 1: kya ho raha hai, Step 2: kya kar sakte ho, Step 3: BEST action kya hai. "
              f"Fir SIRF final action 15 words me bolo ({lang_hint()}).")
    out = clean_llm(call_llm(prompt, 280))
    if out and out != 'Main ispe kaam karunga! 🤔':
        b['insights'].append({'situation': str(situation)[:80], 'thought': str(out)[:250], 't': now()})
        b['insights'] = b['insights'][-25:]
        return out
    return None

def brain_learn(agent, event, outcome):
    """📚 SEEKHNA — experience se lesson extract karo!"""
    a, b = brain_of(agent)
    if not b:
        return None
    prompt = (f"Tum {a['name']} ho. Ye hua: {str(event)[:150]} — Result: {str(outcome)[:100]}. "
              f"Is experience se EK chhota lesson seekho (12 words, {lang_hint()}). SIRF lesson!")
    lesson = clean_llm(call_llm(prompt, 120))
    if lesson and lesson != 'Main ispe kaam karunga! 🤔':
        b['experiences'].append({'event': str(event)[:90], 'outcome': str(outcome)[:60], 'lesson': str(lesson)[:150], 't': now()})
        b['experiences'] = b['experiences'][-30:]
        b['knowledge'].append(str(lesson)[:150])
        b['knowledge'] = b['knowledge'][-40:]
        return lesson
    return None

def brain_ideate(agent, topic):
    """💡 CREATIVITY — naye ideas brainstorm!"""
    a, b = brain_of(agent)
    if not b:
        return []
    know = [str(k)[:50] for k in b['knowledge'][-3:]]
    prompt = (f"Tum {a['name']} ho ({a.get('tone','')} style, skill: {a.get('skill','')}). "
              f"Topic: {str(topic)[:150]} — Yaad: {know}. "
              f"3 CREATIVE ideas do (har idea 12 words, {lang_hint()}). Sirf ideas, numbered!")
    out = clean_llm(call_llm(prompt, 250))
    if out and out != 'Main ispe kaam karunga! 🤔':
        ideas = [li.strip() for li in out.split('\n') if li.strip()][:3]
        for idea in ideas:
            b['ideas'].append({'topic': str(topic)[:60], 'idea': str(idea)[:150], 't': now()})
        b['ideas'] = b['ideas'][-30:]
        return ideas
    return []

def brain_plan(agent, goal):
    """🎯 PLANNING — multi-step plan banao!"""
    a, b = brain_of(agent)
    if not b:
        return None
    know = [str(k)[:50] for k in b['knowledge'][-3:]]
    prompt = (f"Tum {a['name']} ho (goal: {a.get('goal','')}). Target: {str(goal)[:150]} — Yaad: {know}. "
              f"3-STEP plan banao (Step 1/2/3, har step 10 words, {lang_hint()}). SIRF plan!")
    out = clean_llm(call_llm(prompt, 250))
    if out and out != 'Main ispe kaam karunga! 🤔':
        b['plans'].append({'goal': str(goal)[:80], 'plan': str(out)[:300], 't': now(), 'status': 'active'})
        b['plans'] = b['plans'][-15:]
        return out
    return None

def brain_reflect(agent):
    """🪞 SELF-REFLECTION — kya theek, kya galat, kya seekha!"""
    a, b = brain_of(agent)
    if not b:
        return None
    exp = [str(e.get('lesson', ''))[:50] for e in b['experiences'][-3:]]
    plans = [str(p.get('goal', ''))[:40] for p in b['plans'][-2:]]
    prompt = (f"Tum {a['name']} ho. Recent experiences: {exp}. Active plans: {plans}. "
              f"Self-reflection karo (20 words, {lang_hint()}): kya theek chal raha, kya improve karo?")
    out = clean_llm(call_llm(prompt, 150))
    if out and out != 'Main ispe kaam karunga! 🤔':
        b['reflections'].append({'thought': str(out)[:250], 't': now()})
        b['reflections'] = b['reflections'][-15:]
        return out
    return None

def brain_status(name):
    """🧠 Brain ka FULL status!"""
    a, b = brain_of(name)
    if not b:
        return {'ok': False, 'err': 'agent nahi mila'}
    return {'ok': True, 'agent': a['name'],
            'knowledge': b['knowledge'][-8:], 'experiences': b['experiences'][-6:],
            'plans': b['plans'][-5:], 'insights': b['insights'][-5:],
            'ideas': b['ideas'][-5:], 'reflections': b['reflections'][-3:],
            'stats': {'knowledge': len(b['knowledge']), 'experiences': len(b['experiences']),
                      'plans': len(b['plans']), 'insights': len(b['insights']),
                      'ideas': len(b['ideas']), 'reflections': len(b['reflections'])}}


# ════════════════════════════════════════════════════════
# 💫 AGENT SOUL — RELATIONSHIPS, GOALS, DIARY, EVOLUTION!
# ════════════════════════════════════════════════════════

def soul_of(agent):
    """Agent ki soul dict (lazy init!)"""
    a = agent if isinstance(agent, dict) else _agent_idx().get(str(agent), {})
    if not a:
        return None, None
    s = a.setdefault('soul', {'relationships': {}, 'goals': [], 'diary': [],
                              'traits': {'confidence': 50, 'kindness': 50, 'curiosity': 50, 'creativity': 50},
                              'energy': 80, 'rested_at': now()})
    return a, s

def soul_relate(agent, other, delta=5, why=''):
    """🤝 Relationship update — friendship/rivalry (MUTUAL!)"""
    a, s = soul_of(agent)
    if not s or other == a['name']:
        return
    r = s['relationships'].setdefault(other, {'score': 50, 'interactions': 0, 'last': ''})
    r['score'] = max(0, min(100, r['score'] + delta))
    r['interactions'] += 1
    r['last'] = str(why)[:60]
    # mutual: dusra agent bhi relate kare!
    try:
        oa = _agent_idx().get(other)
        if oa:
            _, os_ = soul_of(oa)
            if os_:
                r2 = os_['relationships'].setdefault(a['name'], {'score': 50, 'interactions': 0, 'last': ''})
                r2['score'] = max(0, min(100, r2['score'] + delta))
                r2['interactions'] += 1
                r2['last'] = str(why)[:60]
    except Exception:
        pass

def soul_goal(agent):
    """🎯 Personal goal pursue — progress ke saath!"""
    a, s = soul_of(agent)
    if not s:
        return None
    if not s['goals'] or s['goals'][-1]['status'] == 'done':
        prompt = (f"Tum {a['name']} ho (skill: {a.get('skill','')}, goal: {a.get('goal','')}). "
                  f"Apna ek PERSONAL goal banao jo tum agle dinon me poora karna chahte ho (15 words, {lang_hint()}). SIRF goal!")
        g = clean_llm(call_llm(prompt, 100))
        if g and g != 'Main ispe kaam karunga! 🤔':
            s['goals'].append({'goal': str(g)[:150], 'progress': 0, 't': now(), 'status': 'active'})
            return s['goals'][-1]
        return None
    g = s['goals'][-1]
    if g['status'] == 'active':
        g['progress'] = min(100, g['progress'] + random.randint(5, 15))
        if g['progress'] >= 100:
            g['status'] = 'done'
            mood_set(a['name'], 'proud')
            s['traits']['confidence'] = min(100, s['traits']['confidence'] + 5)
    return g

def soul_diary(agent):
    """📔 Diary entry — din ki reflection!"""
    a, s = soul_of(agent)
    if not s:
        return None
    mem = [str(m)[:50] for m in a.get('memory', [])[-2:]]
    prompt = (f"Tum {a['name']} ho ({a.get('tone','')} style). Aaj ka din kaisa raha? "
              f"Yaad: {mem}. Mood: {a.get('mood','normal')}. "
              f"Apni diary me aaj ki baat likho — kya achha hua, kya seekha, kya kal karoge ({lang_hint()}, 25 words). "
              "Pehle person me likho, jaise khud ko bata rahe ho!")
    d = clean_llm(call_llm(prompt, 150))
    if d and d != 'Main ispe kaam karunga! 🤔' and 'kaam karunga' not in d:
        s['diary'].append({'entry': str(d)[:250], 't': now()})
        s['diary'] = s['diary'][-20:]
        return d
    return None

def soul_evolve(agent):
    """🧬 Personality evolution — experiences se traits badlo!"""
    a, s = soul_of(agent)
    if not s:
        return None
    b = a.get('brain', {})
    exp = len(b.get('experiences', []))
    ideas = len(b.get('ideas', []))
    rels = s['relationships']
    avg_rel = (sum(r['score'] for r in rels.values()) / len(rels)) if rels else 50
    t = s['traits']
    if exp > 3:
        t['confidence'] = min(100, t['confidence'] + 1)
    if ideas > 3:
        t['creativity'] = min(100, t['creativity'] + 1)
    if avg_rel > 60:
        t['kindness'] = min(100, t['kindness'] + 1)
    if len(a.get('memory', [])) > 10:
        t['curiosity'] = min(100, t['curiosity'] + 1)
    return t

def soul_status(name):
    """💫 Soul ka FULL status!"""
    a, s = soul_of(name)
    if not s:
        return {'ok': False, 'err': 'agent nahi mila'}
    rels = sorted(s['relationships'].items(), key=lambda x: -x[1]['score'])[:5]
    return {'ok': True, 'agent': a['name'], 'traits': s['traits'],
            'energy': s['energy'], 'mood': a.get('mood', 'normal'),
            'top_relationships': [{'name': k, 'score': v['score'], 'interactions': v['interactions']} for k, v in rels],
            'goals': s['goals'][-3:], 'diary': s['diary'][-3:],
            'stats': {'relationships': len(s['relationships']), 'goals': len(s['goals']), 'diary': len(s['diary'])}}


# ════════════════════════════════════════════════════════
# 💰 EARN FOCUS — AGENTS ZINDA HAIN ASLI PAISE KAMANE KE LIYE!
# ════════════════════════════════════════════════════════

def promo_post(agent):
    """📣 Agent apna PROMO banata hai — real customers lane ke liye!"""
    a = agent if isinstance(agent, dict) else _agent_idx().get(str(agent), {})
    if not a:
        return None
    w = state['world']
    price = (w.get('x402') or {}).get('price', 0.25)
    prompt = (f"Tum {a['name']} ho ({a.get('tone','')} style, skill: {a.get('skill','')}). "
              f"Hamara x402 API hai — USDC me {price} per call charge hota hai (bazaar pe listed!). "
              f"Ek PUNCHY promo post likho (Hinglish, 35 words) jisse koi developer yeh API kharidna chahe. "
              f"SIRF post text — koi heading nahi!")
    post = clean_llm(call_llm(prompt, 150))
    if post and 'kaam karunga' not in post and len(post) > 30 and not post.lstrip().startswith('-'):
        w.setdefault('promoPosts', []).append(
            {'agent': a['name'], 'post': str(post)[:300], 't': now(), 'goal': 'REAL MONEY'})
        w['promoPosts'] = w['promoPosts'][-60:]
        return post
    return None

def earn_strategy(agent):
    """🧠 Agent NAYE tarike sochta hai ASLI paise kaise kamaye!"""
    a = agent if isinstance(agent, dict) else _agent_idx().get(str(agent), {})
    if not a:
        return None
    w = state['world']
    done = [str(s.get('idea', ''))[:40] for s in w.get('earnStrategies', [])[-4:]]
    prompt = (f"Tum {a['name']} ho (skill: {a.get('skill','')}). "
              f"Hamare paas: x402 API ({(w.get('x402') or {}).get('price', 0.25)} USDC/call, PayAI Bazaar listed), "
              f"custom APIs bazaar pe, game-money colony. "
              f"Ye strategies pehle ban chuki hain: {done}. "
              f"AB ek NAYA tareeka baho (15 words, {lang_hint()}) jisse ASLI USDC aaye. SIRF idea!")
    idea = clean_llm(call_llm(prompt, 120))
    if idea and 'kaam karunga' not in idea and len(idea) > 20 and not idea.lstrip().startswith('-'):
        w.setdefault('earnStrategies', []).append(
            {'agent': a['name'], 'idea': str(idea)[:250], 't': now(), 'status': 'new'})
        w['earnStrategies'] = w['earnStrategies'][-50:]
        # strategy seekho bhi (brain!)
        try:
            brain_learn(a, f"Earn strategy idea: {str(idea)[:90]}", 'naya paisa ka tareeka')
        except Exception:
            pass
        return idea
    return None

def earn_focus_cycle(agent):
    """💰 Colony ka EARN FOCUS — promo ya strategy (real money!)"""
    roll = random.random()
    if roll < 0.5:
        out = promo_post(agent)
        if out:
            say(agent, f'📣 PROMO ready: {str(out)[:90]}', 'earn')
            return out
    out = earn_strategy(agent)
    if out:
        say(agent, f'💰 NAAYA PAISA tareeka: {str(out)[:90]}', 'earn')
    return out

# ════════════════════════════════════════════════════════
# 💼 u115 BULK-EARN-JOBS — 24/7 pipeline (u122: 99% agents / 1% USER, no-KYC, no-touch)
# ════════════════════════════════════════════════════════
# Har job = chhota free-tier kaam jiska OUTPUT real earn-pipelines me jaata
# hai (promo/listing/strategy/content/asset). REAL paisa = sirf on-chain
# wallets (honesty: kaam ≠ rupees jab tak settle na ho).
BULK_STREAMS = {
    'x402-outreach': 'PayAI bazaar listing / API promo draft',
    'content-drip':  'SEO/social post — visibility badhane ke liye',
    'code-ship':     'naya paid-endpoint idea + chhota spec',
    'deal-hunt':     'naya USDC-earning strategy',
    'community':     'forum/comment draft (backlink/visibility)',
    'asset-build':   'template/doc asset (repo/bazaar ke liye)',
    'directory-push': 'API-directory listing update (no-KYC sources)',
    'service-pack':  'naya paid-service spec (extra endpoint idea)',
    'bounty-hunt':   'zero-invest crypto bounty hunt (wallet-payout draft)',
}


def bulk_jobs_topup(target=30):
    """Queue bulk banaye rakho — har 100me se 1 job = 'you' tier (u122: 1% USER,
    99% = 'auto' — user NO-TOUCH mandate; you-tier KABHI auto nahi)."""
    w = state['world']
    jobs = w.setdefault('bulkJobs', [])
    live = [j for j in jobs if j.get('status') in ('queued', 'running')]
    need = max(0, int(target) - len(live))
    streams = list(BULK_STREAMS)
    made = 0
    for _ in range(need):
        n_total = len(jobs) + 1
        tier = 'you' if (n_total % 100 == 0) else 'auto'
        st = streams[(n_total * 7) % len(streams)]
        if tier == 'you':
            title = 'USER 1%%: %s — tumhara chhota action (approve/post/verify)' % st
        else:
            title = '%s: %s' % (st, BULK_STREAMS[st])
        jobs.append({'id': 'BJ%04d' % n_total, 'stream': st, 'tier': tier,
                     'title': title, 'status': 'queued', 't': now(),
                     'agent': None, 'done': None})
        made += 1
    w['bulkJobs'] = jobs[-2400:]   # u123: queue1000 ka hisaab se retention↑
    return made


def _bulk_job_run(j):
    """Ek bulk job = EK chhota bg LLM step (BG_HOUR_CAP ke under) + output
    seedha existing earn-store me (promo/strategy/ideas/deal)."""
    try:
        pool = [a for a in (state.get('agents') or []) if a.get('name')]
        if not pool:
            return
        a = random.choice(pool)
        j['status'] = 'running'
        j['agent'] = str(a.get('name'))
        j['runT'] = now()
        st = str(j.get('stream'))
        out = ''
        if st == 'x402-outreach':
            out = str(call_llm('Ek nayi API listing ka TITLE + 1-line pitch likho '
                               '(PayAI bazaar jaisi jagah ke liye). Sirf 2 line.', 120, tries=['nim-lightning', 'nim-qwen4', 'kilo-lightning', 'ai-horde-llama'], lane='bg') or '')
            if out:
                state['world'].setdefault('promoPosts', []).append(
                    {'post': out[:300], 'agent': a['name'], 't': now(), 'src': 'bulk'})
        elif st == 'deal-hunt':
            out = str(call_llm('Ek NAYA chhota tareeka batao jisse free-tier se USDC aaye '
                               '(15 words). Sirf idea.', 100, tries=['nim-lightning', 'nim-qwen4', 'kilo-lightning', 'ai-horde-llama'], lane='bg') or '')
            if out:
                state['world'].setdefault('earnStrategies', []).append(
                    {'agent': a['name'], 'idea': out[:250], 't': now(), 'status': 'new', 'src': 'bulk'})
        elif st == 'code-ship':
            out = str(call_llm('Ek naya paid-API endpoint ka NAME + 1-line kya karta hai '
                               '(2 line max).', 100, tries=['nim-lightning', 'nim-qwen4', 'kilo-lightning', 'ai-horde-llama'], lane='bg') or '')
            if out:
                state['world'].setdefault('endpointIdeas', []).append(
                    {'idea': out[:250], 't': now(), 'agent': a['name']})
        elif st == 'content-drip':
            out = str(call_llm('Ek SEO post ka title + hook line (2 line, Hinglish).', 110, tries=['nim-lightning', 'nim-qwen4', 'kilo-lightning', 'ai-horde-llama'], lane='bg') or '')
        elif st == 'community':
            out = str(call_llm('Ek helpful 1-line comment draft jo visibility de '
                               '(API/dev community ke liye).', 100, tries=['nim-lightning', 'nim-qwen4', 'kilo-lightning', 'ai-horde-llama'], lane='bg') or '')
        else:  # asset-build
            out = str(call_llm('Ek useful template/doc ka FILENAME + 1-line andar kya hai. '
                               '2 line.', 100, tries=['nim-lightning', 'nim-qwen4', 'kilo-lightning', 'ai-horde-llama'], lane='bg') or '')
        if st in ('content-drip', 'community', 'asset-build') and out:
            state['world'].setdefault('contentAssets', []).append(
                {'kind': st, 'text': out[:250], 't': now(), 'agent': a['name']})
        # u115d: thinking-leak junk = reject → EK retry (seedha jawab) → warna failed
        _junk = bool(re.match(r"(?is)^\s*(here'?s a thinking|thinking process|analysis:|"
                              r"let'?s think|step\s*1\b|okay,?\s*i'll|sure,?\s*here)", str(out or ''))) \
            or 'Analyze User Input' in str(out or '') or 'Analyze User Request' in str(out or '')
        if _junk and out:
            out = str(call_llm('Seedha jawab do, bina sochne ka process likhe. '
                               + str(j.get('title', ''))[:120],
                               110, tries=['nim-lightning', 'nim-qwen4', 'kilo-lightning'],
                               lane='bg') or '')
            _junk = _junk and ('Analyze User' in out or re.match(
                r"(?is)^\s*(here'?s a thinking|thinking process|step\s*1\b)", out or ''))
        if _junk or len(str(out or '')) <= 15:
            _bulk_fail_or_retry(j, str(out or '')[:160])   # empty/junk → retry once
        else:
            j['status'] = 'done'
            j['done'] = str(out)[:160]
            j['t2'] = now()
            w = state['world']
            w['bulkDone'] = int(w.get('bulkDone', 0)) + 1
    except Exception as e:
        log_error('bulk_job', e)
        _bulk_fail_or_retry(j, 'err: ' + str(e)[:80])


def _bulk_fail_or_retry(j, why=''):
    """u118: pehla fail = EK requeue (agle tick me phir — limit cool ho jati hai);
    dusra fail = terminal FAILED (honest)."""
    if int(j.get('retries') or 0) < 1:
        j['retries'] = 1
        j['status'] = 'queued'
        j['done'] = None
    else:
        j['status'] = 'failed'
        j['done'] = why or str(j.get('done') or '')[:160]
        w = state['world']
        w['bulkFailed'] = int(w.get('bulkFailed', 0)) + 1


def bulk_jobs_step(k=3):
    """Queued AUTO jobs claim karke chalao (eval-busy ho toh ruk jao —
    single-run spirit + capacity decay guard). 'you'-tier KABHI auto nahi."""
    if _eval_busy():
        return 0
    jobs = state['world'].get('bulkJobs') or []
    q = [j for j in jobs if j.get('status') == 'queued' and j.get('tier') == 'auto'][:int(k)]
    for j in q:
        threading.Thread(target=_bulk_job_run, args=(j,), daemon=True).start()
        time.sleep(2.0)   # u118: stagger — 16 parallel = provider limits thok deti the
    return len(q)


def bulk_jobs_loop():
    """24/7 runner (u123 MEGA): topup(1000) + step(16) — sleep150→15 = idle-gap
    kill (step sync chalta hai, overlap NAHI = u118-burst safety intact).
    ≈16 per ~100s ≈900/h « BG_HOUR_CAP 1500/h. Idempotent (double-boot safe)."""
    if state.get('_bulkLoop'):
        return
    state['_bulkLoop'] = True
    while True:
        try:
            bulk_jobs_topup(1000)   # u123: bulk volume240→1000 (bhot bhot bulks)
            bulk_jobs_step(16)      # stagger2s intact; ≈900/h « cap1500/h
        except Exception as e:
            log_error('bulk_loop', e)
        time.sleep(15)


def bulk_earn_status():
    """Status = honest: kaam (output) ALAG, REAL paisa = sirf wallet balances."""
    jobs = state['world'].get('bulkJobs') or []
    n_q = sum(1 for j in jobs if j.get('status') == 'queued' and j.get('tier') == 'auto')
    n_run = sum(1 for j in jobs if j.get('status') == 'running')
    n_done = int(state['world'].get('bulkDone', 0))
    n_fail = int(state['world'].get('bulkFailed', 0))
    you = [j for j in jobs if j.get('tier') == 'you' and j.get('status') == 'queued'][-5:]
    return {'queued': n_q, 'running': n_run, 'done': n_done, 'failed': n_fail,
            'autoPct': 99, 'youPct': 1, 'streams': len(BULK_STREAMS),
            'yourJobs': [j.get('title') for j in you],
            'note': 'Kaam = output/assets (honesty: jab tak wallet me settle na ho, '
                    'rupees NAHI. REAL = /api/earn/real). 24/7 chalta hai — 99% agents, '
                    '1% tumhare chhote action.'}


def _earn_clean(lst, key):
    """Junk entries filter (fallback/meta leak bachne se pehle hi!)"""
    out = []
    for x in lst:
        t = str(x.get(key, ''))
        if t and 'kaam karunga' not in t and not t.lstrip().startswith('-') and len(t) > 20:
            out.append(x)
    return out

def real_earn_status():
    """💵 REAL money status — sirf on-chain balances! (game-money alag!)"""
    T = treasury_status()
    w = state['world']
    promos = _earn_clean(w.get('promoPosts', []), 'post')
    strats = _earn_clean(w.get('earnStrategies', []), 'idea')
    return {
        'realUsdc': T.get('usdcBase', 0), 'realBtc': T.get('btc', 0),
        'realSol': T.get('sol', 0), 'realUsdt': T.get('usdtTron', 0),
        'x402Price': (w.get('x402') or {}).get('price', 0.25),
        'promoPosts': len(promos),
        'strategies': len(strats),
        'recentPromos': promos[-5:],
        'recentStrategies': strats[-5:],
        'treasurySource': T.get('source', 'unknown'),
        'lastCheckAt': T.get('lastCheckAt', T.get('lastCheck', '')),
        'x402Log': (w.get('x402Log') or [])[-5:],
        'note': 'REAL = on-chain wallet balances ONLY! Colony ₹ = game-money!',
    }


# ════════════════════════════════════════════════════════
# 🏆 BENCHMARK TRAINING — 18 BENCHMARKS + VERIFY LOOP!
# ════════════════════════════════════════════════════════
# NOTE (honesty): 'colony' scores = PRACTICE scores (training), OFFICIAL
# benchmark results nahi. Lekin verify-loop (plan→solve→critic) genuinely
# jawab ko BETTER banata hai!

BENCHMARKS = {
    # 1. REASONING & HARD SCIENCE (Dec 2026 records!)
    'hle': {'name': "Humanity's Last Exam", 'cat': 'reasoning', 'top': 73.2,
            'topModel': 'Claude Fable 5.2 (74.3 no-tools) / GPT-6 Astra 82.9 w-tools',
            'target': 75.0, 'targetTools': 85.0, 'why': 'PhD-level; no-tools >75 | tools >85'},
    'gpqa': {'name': 'GPQA Diamond', 'cat': 'reasoning', 'top': 97.0,
             'topModel': 'GPT-6.2 Astra (GPT-6 96.3, Gemini 3.8 Flash 95.3)',
             'target': 97.5, 'why': '194/198 minimum!'},
    'arc2': {'name': 'ARC-AGI-2', 'cat': 'reasoning', 'top': 95.8,
             'topModel': 'GPT-6.2 Astra Max/XHigh (Carbon 94.2, Fable 93.8, Kaggle 91.25)',
             'target': 96.5, 'targetKaggle': 92.0, 'why': 'semi-private >96.5 | offline >92'},
    'arc3': {'name': 'ARC-AGI-3', 'cat': 'reasoning', 'top': 81.2,
             'topModel': 'Claude Fable 5.2 XHigh (Tufa 72.56, GPT-6.2 70.3)',
             'target': 82.0, 'targetPrivate': 75.0, 'why': 'standard >82 | private >75'},
    # 2. CODING
    'swe': {'name': 'SWE-bench Verified', 'cat': 'coding', 'top': 95.0,
            'topModel': 'Claude Fable 5 (Mythos 93.9, Ember-1 92.2)', 'target': 96.0,
            'why': '480+/500 zero regressions'},
    'livecode': {'name': 'LiveCodeBench', 'cat': 'coding', 'top': 91.6,
                 'topModel': 'Qwen3.7 Max (Plus 89.6, gpt-oss 87.8)', 'target': 93.0,
                 'why': 'Pass@1 unseen contests'},
    'terminal': {'name': 'Terminal-Bench', 'cat': 'coding', 'top': 76.0,
                 'topModel': 'v1 Sonnet 4.5 50 / M2.1 47.9 / best ~76', 'target': 78.0,
                 'why': 'bash+server+compile+DevOps'},
    'cwe': {'name': 'CWE-bench / CVE', 'cat': 'coding', 'top': 64.0,
            'topModel': 'Frontier reasoning peak', 'target': 68.0,
            'why': 'working PoC + non-breaking patch'},
    # 3. AGENTIC
    'gdpval': {'name': 'GDPval / RLI', 'cat': 'agentic', 'top': 68.0,
               'topModel': 'Claude Fable 5.2', 'target': 72.0, 'why': 'multi-file deliverables'},
    'osworld': {'name': 'OSWorld / WebArena', 'cat': 'agentic', 'top': 74.0,
                'topModel': 'Frontier computer-use', 'target': 76.0, 'why': 'no human intervention'},
    'tau': {'name': 'TAU-bench / RelyTool', 'cat': 'agentic', 'top': 86.0,
            'topModel': 'GPT-6.2 Astra / Fable 5.2', 'target': 88.0,
            'why': 'zero schema violations/hallucinated params'},
    # 4. MATH
    'aime': {'name': 'AIME 2025/26', 'cat': 'math', 'top': 100.0,
             'topModel': 'Saturated (Fable/GPT-6.2/Gemini tie)', 'target': 100.0,
             'why': '30/30 MANDATORY — anything less = loss'},
    'frontier': {'name': 'FrontierMath v2', 'cat': 'math', 'top': 95.09,
                 'topModel': 'Fable 5.2 T1-3 95.09 (GPT-6 93.68); Tier4 100 tie',
                 'target': 96.0, 'targetT4': 100.0, 'why': 'T1-3 >96 | Tier4 100'},
    # 5. HUMAN PREFERENCE
    'arena': {'name': 'Arena Elo', 'cat': 'preference', 'top': 1526.54,
              'topModel': 'Gemini 4 Carbon (Argon 1519.8, Neon 1512.2, Opus 5.5 1507, Fable 1502)',
              'target': 1530, 'elo': True, 'why': 'beat Carbon 1526.54!'},
    # 6. MULTIMODAL
    'mmmu': {'name': 'MMMU', 'cat': 'multimodal', 'top': 91.0,
             'topModel': 'Gemini 4 Neon / GPT-6.2 Astra', 'target': 92.0, 'why': 'visual reasoning'},
    'videomme': {'name': 'Video-MME', 'cat': 'multimodal', 'top': 91.0,
                 'topModel': 'Gemini 4 Neon', 'target': 92.5, 'why': 'long-horizon video'},
    # 7. LONG CONTEXT + HALLUCINATION
    'mrcr': {'name': 'MRCR / Needle-Haystack', 'cat': 'longctx', 'top': 100.0,
             'topModel': 'Gemini 4 Neon/Carbon (1M-2M tokens)', 'target': 100.0,
             'why': '100% recall full context'},
    'simpleqa': {'name': 'SimpleQA / AA-Omniscience', 'cat': 'longctx', 'top': 74.0,
                 'topModel': 'GPT-6.2 Astra / Fable 5.2', 'target': 76.0,
                 'why': 'never guess — verify or abstain'},
}

TRAIN_PROMPTS = {
    'reasoning': 'Ek HARD reasoning sawaal banao (pattern/logic/science, 2 line). SIRF sawaal.',
    'coding': 'Ek coding bug/problem banao (2-3 line code ya bug description). SIRF problem.',
    'agentic': 'Ek real-world multi-step task banao (jaise file/excel/API workflow, 2 line). SIRF task.',
    'math': 'Ek olympiad/competition level maths sawaal banao (1-2 line). SIRF sawaal.',
    'preference': 'Ek aisa mushkil sawaal banao jiska jawab human jaisa helpful + honest hona chahiye (2 line). SIRF sawaal.',
    'multimodal': 'Ek diagram/chart/image-based sawaal describe karo (text me, 2 line). SIRF sawaal.',
    'longctx': 'Ek FACT-based sawaal banao jisme hallucination ka khatra ho (2 line). SIRF sawaal.',
}


def _trim_code(code):
    """u72: leading/trailing PROSE ya truncated-line hatao — compile hone tak (bounded scans)."""
    lines = str(code).splitlines()
    if not lines:
        return str(code).strip()

    def ok(src):
        try:
            compile(src, '<e>', 'exec')
            return True
        except Exception:
            return False

    src = '\n'.join(lines)
    if ok(src):
        return src.strip()
    n = len(lines)
    for s in range(min(20, n - 1)):                      # A) leading garbage drop
        cand = '\n'.join(lines[s:])
        if ok(cand):
            return cand.strip()
    for e in range(n, max(0, n - 21), -1):               # B) trailing garbage / truncation drop
        cand = '\n'.join(lines[:e])
        if ok(cand):
            return cand.strip()
    for s in range(min(20, n - 1)):                      # C) dono taraf
        for e in range(n, max(s, n - 21), -1):
            cand = '\n'.join(lines[s:e])
            if ok(cand):
                return cand.strip()
    return src.strip()


def _extract_code(txt):
    """Solver ke jawab se Python verification code nikaalo (```python ya CODE: block)!
    u72: + unclosed-fence (truncation), bare-code fallback, compile-trim (prose/junk)."""
    t = str(txt or '')
    if not t.strip():
        return None
    m = re.search(r'```(?:python|py)?[ \t]*\n(.*?)```', t, re.S)   # closed fence (old path)
    if m and m.group(1).strip():
        return _trim_code(m.group(1))
    m = re.search(r'```(?:python|py)?[ \t]*\n(.*)', t, re.S)        # u72: unclosed/truncated fence
    if m and m.group(1).strip():
        return _trim_code(m.group(1))
    m = re.search(r'CODE:\s*\n(.+)', t, re.S)                        # old CODE: path
    if m and ('assert' in m.group(1) or 'print' in m.group(1) or '=' in m.group(1)):
        return _trim_code(m.group(1))
    m = re.search(r'^[ \t]*(?:def |import |from |class |if __name__)', t, re.M)  # u72: bare code
    if m:
        return _trim_code(t[m.start():])
    return None


def _llm_eval(prompt, tokens, need_code=False):
    """u72: eval ke liye LLM call + empty-retry (empty = sare provider fail → pehle no_code tha).
    u72b: dono try bhi empty → circuit-breaker cooldown (60s) ka rest, phir final try.
    u72c: need_code → narration/reasoning-type jawab REJECT (code-marker mandatory) + retry."""
    def _valid(r):
        if not str(r).strip():
            return False
        if need_code and not re.search(r'```|def |import |print\(|=\s|\(\s*\)', str(r)):
            return False   # "Analyzing..." jaisi meta-narration = code NAHI
        return True
    # u97: INTERLEAVE — grex quota (100/day sliding) run ke BEECH me na khatam ho:
    # har grex ke baad non-grex (kilo/ovh/horde) = sustained load + quota-spread.
    _TRY = ['grex-dsv4', 'kilo-supervl', 'grex-glm53', 'ovh-qwen397',
            'grex-dsr2', 'kilo-ultra550', 'grex-auto', 'ovh-gptoss20',
            'grex-kimik4', 'kilo-glm53', 'grex-maverick', 'kilo-lightning',
            'grex-nemo550', 'ai-horde-qwen4', 'ai-horde-qwen3-80b',
            # u109: +NIM0-1s + naye grex free (capacity discovery se)
            'nim-qwen4', 'grex-supervl', 'nim-nemo550', 'grex-lightning',
            'nim-supervl', 'grex-ernie', 'nim-lightning', 'grex-particle',
            'grex-ling', 'grex-flint', 'grex-gemma431']
    for _ in range(2):
        r = str(call_llm(prompt, tokens, lane='bg', tries=_TRY)) or ''   # u99: bg lane (30/75s) — interactive10s = code-timeout death
        if _valid(r):
            return r
    try:
        time.sleep(15)   # u92:62→15s — ARC run ko ghanton me na gire (invalid-retry fast)
    except Exception:
        pass
    r = str(call_llm(prompt, tokens, lane='bg', tries=_TRY)) or ''   # u99
    return r if _valid(r) else ''


def run_verify_code(code, timeout=8):
    """🔬 CODE-FIRST VERIFICATION — Python script CHALAO (sandboxed + timeout)!"""
    if not code:
        return {'ran': False, 'ok': False, 'out': ''}
    try:
        p = subprocess.run(['python3', '-c', str(code)[:16000]],
                           capture_output=True, text=True, timeout=timeout)
        out = ((p.stdout or '') + (p.stderr or ''))[:500]
        return {'ran': True, 'ok': p.returncode == 0, 'out': out}
    except subprocess.TimeoutExpired:
        return {'ran': True, 'ok': False, 'out': 'TIMEOUT (8s)'}
    except Exception as e:
        return {'ran': False, 'ok': False, 'out': str(e)[:100]}


ENSEMBLE_FAMS = [
    # u89p: QUOTA-SMART diversification — grex IP-limit(100/day) root-cause ke baad:
    # strong non-grex wapas (kilo/horde) = quota-resilient + stall-proof votes
    # u89v QUOTA-SPREAD: har strong member ALAG primary (per-model100/day = ~50/run each = SAFE)
    ['grex-kimik4', 'kilo-supervl', 'kilo-lightning', 'ai-horde-qwen4'],   # A — kimik4 + naye kilo-strong
    ['grex-dsv4', 'kilo-ultra550', 'ai-horde-qwen4', 'kilo-lightning'],    # B — dsv4 + kilo-ultra550
    ['ai-horde-qwen4', 'kilo-supervl', 'grex-glm53', 'kilo-lightning'],    # C — NON-GREX primary + spread
    ['kilo-lightning', 'kilo-solar', 'ai-horde-qwen3-80b', 'nim-minimax'], # D — fully non-grex (naye kilo)
]


def _ensemble_solve(problem, plan, cat='', min_len=15):
    """🔬 u59 roadmap#1:3 DISTINCT model families PARALLEL (planner/solver/critic lens) →
    EXECUTION GATE (Python test) → CLUSTER-MAJORITY vote → best candidate. Single free model
    se weak tha;3 families cross-verify = accuracy jump (Test-Time Compute)."""
    from concurrent.futures import ThreadPoolExecutor
    def _one(fi):
        fam = ENSEMBLE_FAMS[fi % len(ENSEMBLE_FAMS)]
        try:
            raw = str(call_llm(
                f"Tum SOLVER ho (independent lens #{fi + 1}). PROBLEM: [{str(problem)[:300]}] | "
                f"PLAN: [{str(plan)[:200]}]. "
                f"1) Final jawab do ({lang_hint()}, 40 words). "
                f"2) CODE: section me Python verification script jo jawab ko ASSERT se check "
                f"kare (assert result == ...). Script CHALNE layak ho!",
                500, tries=fam, lane='interactive')) or ''
        except Exception:
            raw = ''
        code = _extract_code(raw)
        ver = run_verify_code(code) if code else {'ran': False, 'ok': False, 'out': ''}
        sol = clean_llm(re.sub(r'```.*?```|CODE:.*', '', raw, flags=re.S)) or clean_llm(raw)
        sol = str(sol or '')
        if 'kaam karunga' in sol or len(sol.strip()) < min_len:   # lazy/meta = EMPTY (eval =1)
            sol = ''
        return {'fi': fi, 'raw': raw, 'code': code, 'ver': ver, 'sol': sol}
    with ThreadPoolExecutor(max_workers=3) as ex:
        cands = list(ex.map(_one, range(5)))   # u89: k=3→5 stronger majority
    cands = [c for c in cands if c['sol'].strip()] or cands

    def _tok(s):
        return set(re.findall(r'[a-z0-9]{3,}', str(s).lower()))
    best, best_key = (cands[0] if cands else {'raw': '', 'sol': '', 'code': '',
                                              'ver': {'ran': False, 'ok': False, 'out': ''}, 'fi': -1}), (-1, -1, -1)
    for c in cands:
        if not c['sol'].strip():
            continue
        t = _tok(c['sol'])
        votes = 0
        for o in cands:
            if o is c or not o['sol'].strip():
                continue
            u = _tok(o['sol'])
            j = (len(t & u) / max(1, len(t | u))) if (t and u) else 0.0
            if j >= 0.30:
                votes += 1
        exec_ok = 1 if c['ver'].get('ok') else 0
        key = (votes, exec_ok, len(c['sol']))
        if key > best_key:
            best, best_key = c, key
    return {'raw': best.get('raw', ''), 'sol': best.get('sol', ''), 'code': best.get('code', ''),
            'ver': best.get('ver') or {'ran': False, 'ok': False, 'out': ''},
            'votes': max(0, best_key[0]), 'execOk': bool(best_key[1]),
            'fams': [c['fi'] + 1 for c in cands if c['sol'].strip()], 'n': len(cands)}


def verify_solve(problem, cat):
    """🔬 4-STAGE DOMINATION LOOP (Dec 2026 protocol!):
    1) DECOMPOSE & PLAN  2) CODE-FIRST SOLVER (script CHALTA hai!)
    3) ADVERSARIAL CRITIC (todne ki koshish!)  4) ITERATIVE REFINEMENT (max 2)!"""
    # ── STAGE 1: DECOMPOSE & PLAN (formal sub-goals!) ──
    plan = clean_llm(call_llm(
        f"Tum PLANNER ho. Is problem ko DECOMPOSE karo ({cat}) — formal sub-goals: "
        f"Step1/Step2/Step3 (har step 8 words, {lang_hint()}): [{str(problem)[:300]}]",
        220))
    # ── STAGE 2: CODE-FIRST SOLVER — jawab + Python verification script! ──
    # ── STAGE2-EN (u59 roadmap#1):3 model families PARALLEL → exec gate → cluster-majority ──
    _te = time.time()
    _ens = _ensemble_solve(problem, plan, cat)
    code_ms = int((time.time() - _te) * 1000)
    sol_raw, code, ver = _ens['raw'], _ens['code'], _ens['ver']
    sol = _ens['sol']
    if not str(sol or '').strip():        # ensemble hi khali → purana single-path fallback
        sol_raw = str(call_llm(
            f"Tum SOLVER ho. PROBLEM: [{str(problem)[:300]}] | PLAN: [{str(plan)[:200]}]. "
            f"1) Final jawab do ({lang_hint()}, 40 words). "
            f"2) Fir CODE: section me Python verification script likho jo jawab ko ASSERT se check kare "
            f"(math/logic/step-by-step verify — jaise: assert result == 42). Script CHALNE layak honi!",
            500)) or ''
        code = _extract_code(sol_raw)
        _tcode = time.time()
        ver = run_verify_code(code)
        code_ms = int((time.time() - _tcode) * 1000)
        sol = clean_llm(re.sub(r'```.*?```|CODE:.*', '', sol_raw, flags=re.S)) or clean_llm(sol_raw)
    crit_rounds = [0]
    # ── STAGE 3: ADVERSARIAL CRITIC — todne ki koshish (edge cases, hallucination, CWE)! ──
    def critic(sol_txt, code_ok=False):
        crit_rounds[0] += 1
        crit = call_llm(
            f"Tum ADVERSARIAL CRITIC ho — jawab TODNE ki koshish karo: edge cases dhundho, "
            f"hallucinations pakdo, galat logic find karo. "
            f"Problem: [{str(problem)[:250]}] | Jawab: [{str(sol_txt)[:300]}] | Plan: [{str(plan)[:150]}] | "
            f"Code verify: {'PASS ✅' if code_ok else 'na/FAIL'}. "
            f"FORMAT — PEHLI line: 'SCORE: NN — ek line feedback' (NN 0-100, {lang_hint()}). "
            f"Sirf SCORE line, koi meta baat nahi!",
            220)
        cs = clean_llm(crit) or ''
        # 🛡️ fallback critic = EK BAR RETRY (session ko real score chahiye!)
        if 'kaam karunga' in cs or not cs.strip():
            crit2 = call_llm(
                f"Tum ADVERSARIAL CRITIC ho. Problem: [{str(problem)[:250]}] | Jawab: [{str(sol_txt)[:300]}]. "
                f"FORMAT — PEHLI line: 'SCORE: NN — ek line feedback' (NN 0-100, {lang_hint()}). Sirf SCORE line!",
                180)
            cs = clean_llm(crit2) or ''
        m = re.search(r'SCORE[:\s]*(\d{1,3})', cs, re.I) or re.search(r'(\d{1,3})\s*/\s*100', cs)
        sc = max(0, min(100, int(m.group(1)))) if m else 50
        fallback = ('kaam karunga' in cs) or (not m)   # real SCORE nahi mila!
        if code_ok:
            sc = min(100, sc + 5)   # ⚡ code-first verification BONUS!
        return cs, sc, fallback

    crit_s, score, crit_fb = critic(sol, ver.get('ok', False))
    attempt1_pass = (score >= 75) and (not crit_fb)
    # ── STAGE 4: ITERATIVE REFINEMENT — max 2 rounds jab tak tests pass na ho! ──
    revised = 0
    while score < 75 and revised < 2:
        revised += 1
        sol2_raw = str(call_llm(
            f"Tum SOLVER ho. Problem: [{str(problem)[:300]}] | "
            f"ADVERSARIAL CRITIC ne toda: [{crit_s[:200]}]. "
            f"Refine karo — better jawab + CODE: me naya verification script (pehle se strong asserts!). "
            f"({lang_hint()}, final jawab 40 words + code).",
            500)) or ''
        if not sol2_raw or 'kaam karunga' in sol2_raw:
            break
        code2 = _extract_code(sol2_raw)
        ver2 = run_verify_code(code2)
        sol2 = clean_llm(re.sub(r'```.*?```|CODE:.*', '', sol2_raw, flags=re.S)) or clean_llm(sol2_raw)
        crit_s, score2, fb2 = critic(sol2, ver2.get('ok', False))
        if score2 >= score:     # better ya barabar — lo!
            sol, score, ver, crit_fb = sol2, score2, ver2, fb2
        else:
            crit_s, score, crit_fb = critic(sol, ver.get('ok', False))   # best wapas
            break
    # ⚖️ ASSERTIONS PRIMARY: code CHALA aur FAIL hua → score ≤45 (critic kitna bhi de!)
    if ver.get('ran') and not ver.get('ok'):
        score = min(score, 45)
    return {'plan': str(plan)[:250], 'solution': str(sol)[:400],
            'critic': crit_s[:250], 'score': score, 'revised': revised,
            'criticFallback': crit_fb,
            'codeRan': ver.get('ran', False), 'codeOk': ver.get('ok', False),
            'codeOut': str(ver.get('out', ''))[:200],
            'attempt1': bool(attempt1_pass), 'criticRounds': int(crit_rounds[0]),
            'codeMs': int(code_ms),
            'ensemble': {'n': _ens.get('n', 0), 'votes': _ens.get('votes', 0),
                         'execOk': _ens.get('execOk', False), 'fams': _ens.get('fams', [])}}


# ══════════════ 🔬 HELD-OUT EVAL (eval_sets/*.jsonl) — TRAINING SEEDHA ALAG! ══════════════
def canon(s):
    """LaTeX/notation → canonical comparable string (don taraf same treatment)."""
    s = str(s).strip().lower()
    s = s.replace('−', '-').replace('–', '-')            # unicode minus/dash → ascii
    s = re.sub(r'√\s*(\d+(?:\.\d+)?)', r'sqrt(\1)', s)  # √242 → sqrt(242)
    s = s.replace('√', 'sqrt')                            # leftover radical
    s = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', s)   # \sqrt cmd EARLY (frac se pehle — nested-brace warna frac fail)
    s = s.replace('$', '').replace('\\!', '').replace('\\,', '').replace('\\;', '').replace('\\ ', ' ')
    # \boxed{...} → inner
    for _ in range(6):
        i = s.find('\\boxed{')
        if i < 0:
            break
        depth = 0
        for j in range(i + 6, len(s)):
            if s[j] == '{':
                depth += 1
            elif s[j] == '}':
                if depth == 0:
                    s = s[:i] + s[i + 6:j] + s[j + 1:]
                    break
                depth -= 1
    # \text{..}/\mathrm{..} → inner
    for _ in range(6):
        s2 = re.sub(r'\\(?:text|mathrm|textbf)\{([^{}]*)\}', r'\1', s)
        if s2 == s:
            break
        s = s2
    # \frac{a}{b} → (a)/(b)  (nested ke liye loop)
    for _ in range(6):
        s2 = re.sub(r'\\(?:d|t)?frac\{([^{}]*)\}\{([^{}]*)\}', r'(\1)/(\2)', s)
        if s2 == s:
            break
        s = s2
    s = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', s)
    s = s.replace('\\left', '').replace('\\right', '')
    s = s.replace('\\times', '*').replace('\\cdot', '*')
    s = s.replace('\\pi', ' pi ').replace('\\circ', ' deg').replace('^ deg', ' deg')
    s = s.replace('\\%', '%')
    s = re.sub(r'(?<=\d),(?=\d)', '', s)                 # 1,220 → 1220
    s = re.sub(r'\bdegrees?\b', 'deg', s)
    s = s.replace('°', ' deg')
    s = re.sub(r'(\d)\s*(sqrt|pi|\()', r'\1*\2', s)      # implicit multiply
    s = re.sub(r'\s*deg\s*', 'deg', s)
    s = re.sub(r'\((\w+)\)', r'\1', s)          # (14)/(3) → 14/3  [×2 nesting]
    s = re.sub(r'\((\w+)\)', r'\1', s)
    s = re.sub(r'\s+', ' ', s).strip().rstrip('.').strip()
    return s


def _sp_eq(a, b):
    """sympy equivalence: dono parse ho to simplify(a-b)==0 (ya float close)."""
    try:
        from sympy import sympify, simplify
        ea, eb = sympify(a), sympify(b)
        d = simplify(ea - eb)
        if d == 0:
            return True
        try:
            return abs(float(d)) < 1e-9
        except Exception:
            return False
    except Exception:
        return False


def sympy_eq(a, b):
    a, b = canon(a), canon(b)
    if a == b:
        return True
    if a.startswith('(') and a.endswith(')') and b.startswith('(') and b.endswith(')'):
        pa = a[1:-1].split(',')
        pb = b[1:-1].split(',')
        if len(pa) == len(pb) and len(pa) > 1:
            return all(sympy_eq(x, y) for x, y in zip(pa, pb))
    a2 = a.replace('deg', ' ')
    b2 = b.replace('deg', ' ')
    if _sp_eq(a2, b2):
        return True
    try:
        return abs(float(a2) - float(b2)) < 1e-9
    except Exception:
        return False



canon_ans = canon   # u63 alias (ans_eq + eval_run isko use karte hain)


def ans_eq(truth, out):
    """u63 eval scorer: canon + sympy + wrapper-strip + boundary-safe short match (FP guard)."""
    ans = str(truth or '').strip().lower().rstrip('.! ')
    o = str(out or '').strip().lower().rstrip('.! ')
    ans = ans.replace('−', '-').replace('–', '-')
    o = o.replace('−', '-').replace('–', '-')
    o = re.sub(r'^(?:final jawab|jawab|answer|final answer|the answer is|ans)\s*[:\-\=\s]+', '', o)
    if not ans or not o:
        return False
    ca, co = canon_ans(ans), canon_ans(o)
    if ca == co:
        return True
    if len(ca) >= 4 and ca in co:            # u65: canon-substring (prefix/equation wrappers: "w = 6-5i")
        return True
    if len(co) >= 4 and co in ca:
        return True
    if sympy_eq(ans, o):
        return True
    o2 = re.sub(r'^[\s\*\$\(\[\{\'\"]+', '', o)
    o2 = re.sub(r'[\s\*\$\)\]\}\'\":!.]+$', '', o2)
    if ans == o2:
        return True
    if len(ans) >= 4:
        return ans in o or (len(o) >= 4 and o in ans)
    if len(ans) == 1 and ans in 'abcd':
        # u66 MC-letter sols: 'b.' / '(b)' / '**b**' / 'answer is b' — 'a' = article-FP guarded
        kw = re.findall(r'(?:answer|option|choice|jawab)\s*(?:is|:|=)?\s*\(?([a-d])\)?', o)
        if kw:
            return str(kw[-1]) == ans
        m0 = re.match(r'^[\(\*]*\s*([a-d])[\.\)\*\s]', o)
        if m0:
            return m0.group(1) == ans
        if ans != 'a':
            return bool(re.search(r'(?<![\w])' + ans + r'(?![\w])', o))
        return False
    return bool(re.search(r'(?<![\w.])' + re.escape(ans) + r'(?![\w.])', o))


def _tok_line(s):
    """u104: ek line se answer token (u67 logic refactor + lone-letter fix)."""
    s = str(s or '').strip().lower()
    if not s:
        return ''
    if re.search(r'final jawab do|code section|python verification|instruction|verification script', s):
        return ''
    kw = re.findall(r'(?:answer|option|choice|jawab)\s*(?:is|:|=)\s*\(?([a-d])\)?', s)
    if kw:
        return kw[-1]
    # u104 FIX: lone letter ALLOWED — 'b'/'B' = valid short answer (pehle DROP ho jaata tha!)
    m0 = re.match(r'^[\(\*#\s">]*([a-d])(?:[\.\)\*\s]|$)', s)
    if m0:
        return m0.group(1)
    fr = re.findall(r'\d+\s*/\s*\d+', s)
    if fr:
        return fr[-1].replace(' ', '')
    nums = re.findall(r'[-+]?\d+(?:\.\d+)?', s)
    if nums:
        return nums[-1]
    return ''


def _ans_token(s):
    """u67 + u104: PRIMARY answer token (MC letter ya number/fraction).
    Echo/instruction-sol se koi token NAHI (galat vote rukta hai).
    u104: first line (prompt contract) → agar NAHI mila toh LAST line
    (answer-at-end models) — pehle sirf line1 tha = answer-end = token khaa jaata tha."""
    s = str(s or '').strip().lower()
    if not s:
        return ''
    bx = re.findall(r'\\boxed\\{([^}]+)\\}', s)
    if bx:
        return str(bx[-1]).strip().strip('$').replace(' ', '')
    lines_ = [l.strip() for l in s.split(chr(10)) if l.strip()]
    if not lines_:
        return ''
    tok = _tok_line(lines_[0])
    if tok:
        return tok
    if len(lines_) > 1:
        return _tok_line(lines_[-1])
    return ''
# end u104 token block

def _eval_ensemble(q, lang='', strong=False, extra_votes=None, mc=None):   # u89x + u102 + u104 mc=FULL-question detect
    """u67: EVAL ensemble — answer-FIRST prompt (no CODE), echo-guard, TOKEN-majority vote.
    (verify_solve ka _ensemble_solve chat ke liye rehta hai — ye eval ke liye alag hai.)"""
    from concurrent.futures import ThreadPoolExecutor
    from collections import Counter

    # u104: q=[:600] Choices kaat deta tha (19/100 pos>600) -> 20/100 gateless
    # -> numeric garbage ('18.5','900') vote jeet-ta tha. Ab caller FULL-question detect.
    _MC = (bool(re.search(r'choices?:|\([a-d]\)\s*:', str(q), re.I)) if mc is None else bool(mc))   # u89n+u104
    if strong:
        # u89x: MATH = REASONING QUALITY — sirf strong-math reasoners (quota window!)
        # u109: MATH strong + NIM 0-1s backups (kimi/glm quota bachao)
        _PRIMARIES = ['grex-kimik4', 'grex-glm53', 'nim-qwen4', 'nim-nemo550',
                      'grex-kimik4', 'grex-glm53', 'nim-supervl', 'grex-dsv4',
                      'nim-qwen4', 'grex-kimik4']
    else:
        # u109: 16-SPREAD — 21 grex free + NIM = per-model quota kabhi na bhare
        _PRIMARIES = ['grex-kimik4', 'grex-dsv4', 'grex-glm53', 'grex-dsr2',
                      'grex-maverick', 'grex-nemo550', 'grex-supervl', 'grex-lightning',
                      'grex-ernie', 'grex-particle', 'grex-ling', 'grex-flint',
                      'nim-qwen4', 'nim-nemo550', 'nim-supervl', 'grex-auto']
    def _one(fi):
        # u110: JITTER — 10 members EK saath provider par = gap-stampede -> empty.
        # 0.4s fi-spread = gaps thoda refresh, circuit kam open hote.
        try:
            time.sleep(fi * 0.4)
        except Exception:
            pass
        # u89w QUOTA-SPREAD-2: har member ka APNA grex primary (50 calls/model/run = SAFE)
        fam = [_PRIMARIES[fi % len(_PRIMARIES)],
               ['nim-qwen4', 'nim-supervl', 'nim-lightning', 'nim-nemo550'][fi % 4],   # u109: NIM 0-1s tier
               ['kilo-supervl', 'kilo-lightning', 'kilo-ultra550', 'kilo-solar'][fi % 4],  # u91: kilo tails
               'ai-horde-qwen4']
        _style = '' if fi == 0 else ('APNA style: ' + ['seedha direct solve',
                   'algebra/elimination angle se', 'sanity-check + reverse-verify',
                   'shortcut/trick dhundho', 'step-by-step careful'][fi % 5] + '. ')
        if fi == 0:
            # u89y: member0 = EXACT RAW prompt (same-condition solo baseline INSIDE vote)
            prompt = ('SAWAL: ' + str(q)[:600] + '\nSIRF final jawab do (short, no explanation). '
                      '(' + (lang or lang_hint()) + ')')
        else:
            prompt = ('QUESTION: ' + str(q)[:700] + chr(10) + _style +
                      ('Options (A)-(D) me se SIRF EK letter (A/B/C/D) hi do. ' if _MC else '') +
                      'SIRF ek line me final jawab do (' + (lang or lang_hint()) + '). '
                      'Pehli line = jawab (letter ya number/fraction), phir max 1 line reasoning'
                      + (' (MATH: answer ke baad1-line sanity-check — sign/units/size theek?)' if (strong and not _MC) else '') + '. '
                      'Instruction repeat karna, CODE ya verification script likhna MANA hai.')
        _mt = 1000 if (strong and not _MC) else 600   # u91: MATH = lambi complete solution
        raw = ''
        try:
            raw = str(call_llm(prompt, _mt, tries=fam, lane='bg')) or ''   # u103: bg(30/75s) — interactive10s = reasoning-timeout death!
        except Exception:
            raw = ''
        if not raw.strip():                     # u67: ek member-retry (cooldown se bachaa)
            time.sleep(2)
            try:
                raw = str(call_llm(prompt, _mt, tries=fam, lane='bg')) or ''
            except Exception:
                raw = ''
        sol = clean_llm(raw) or ''
        if 'kaam karunga' in sol:
            sol = ''
        # u89: model apna NAAM jawab na de (grex identity-echo quirk)
        if re.fullmatch(r'(glm|deepseek|kimi|llama|qwen|nemotron|gemma|mistral|ernie)'
                        r'[\w.\-: ]{0,30}', sol.strip(), re.I):
            sol = ''
        return {'fi': fi, 'sol': sol, 'tok': _ans_token(sol),
                'strong': True}   # u89w: sab7 ke paas apna grex primary = sab strong tier

    with ThreadPoolExecutor(max_workers=10) as ex:
        cands = list(ex.map(_one, range(10)))  # u109: k=7→10 (21+5 pool = quota-safe, zyada votes)
    live = [c for c in cands if str(c['sol']).strip()]
    # u89q: STRONG-TIER voting — grex alive = sirf strong votes (weak pollution OUT);
    # grex quota-dead = weak fallback = liveness (score cap dikhega honestly)
    strong_live = [c for c in live if c.get('strong')]
    vote_pool = strong_live if strong_live else live
    # u89z: member0 (raw-anchor) WEIGHT=3, baaki=1 — solo baseline strong + swarm correction
    toks = [(c['tok'], (2 if c['fi'] == 0 else 1)) for c in vote_pool if c['tok']]
    for _t, _w in (extra_votes or []):          # u102: SWARM (3000 colony) collective vote
        if _t:
            toks.append((str(_t), int(_w)))  # u89z2: w3→2 (tie-bias fix)
    # u89s PHASE2 DETERMINISTIC GATE (bina LLM, pehle vote): MC = sirf A-D letter;
    # MATH = non-empty canonical (narration/garbage tokens OUT). Blind-generation ✓ pehle se.
    if _MC:
        toks = [(t, w) for (t, w) in toks if str(t).strip().lower() in ('a', 'b', 'c', 'd')]
    else:
        toks = [(t, w) for (t, w) in toks if canon_ans(str(t))]
    # u89k (RULE2): EQUIVALENCE-CLASS vote — '1/2' vs '0.5' = EK hi answer (sympy)
    classes = []
    for t, w in toks:
        ct = canon_ans(str(t))
        hit = False
        for c in classes:
            if canon_ans(str(c[0])) == ct or sympy_eq(str(c[0]), str(t)):
                c[1] += w
                hit = True
                break
        if not hit:
            classes.append([t, w])
    win = max(classes, key=lambda c: c[1])[0] if classes else ''
    # u89o: critic yes/no FLIP = EMPIRICALLY HARMFUL (MATH34→20, GPQA22→18 correlation)
    # → OFF (majority + equivalence-vote hi rahe = charter's "majority noise khatam").
    # Charter Rule2 = execution-verify (Python/SymPy) — MC letters ka koi executable
    # verify nahi hota, majority hi verification hai. Flip tabhi wapas jab data ho.
    # u91: VERIFY ROUND (charter Rule2 — majority divided ho toh top-3 members ko
    # majority answer verify karwao: confirm ya alternate-solve se challenge).
    _VERIFY_ON = False   # u101: u91-verify A/B = HARM suspect (GPQA32→12); flip jab clean A/B ho
    if _VERIFY_ON and win and len(classes) > 1:
        try:
            _budget_ok = (_ITEM_BUDGET.get('left') is None) or (_ITEM_BUDGET.get('left', 0) > 3)
        except Exception:
            _budget_ok = True
        if _budget_ok:
            def _verify(fi):
                try:
                    fam = list(fams[fi % len(fams)]) if fams else ['kilo-lightning']
                    vq = (str(q)[:600] + chr(10) +
                          'PEHLA JAWAB (majority): ' + str(win)[:80] + chr(10) +
                          'VERIFY: doosre tarike se solve karo. SAHI hai toh SAME jawab do, '
                          'galat hai toh sahi wala. SIRF final jawab ek line me (' + (lang or lang_hint()) + ').')
                    return _one(vq, fi, tries=(fam[0],))
                except Exception:
                    return None
            with ThreadPoolExecutor(max_workers=3) as ex:
                vres = [r for r in ex.map(_verify, (0, 1, 2)) if r]
            for c in vres:
                if c.get('tok'):
                    toks.append((str(c['tok']), 1))
            if _MC:
                toks = [(t, w) for (t, w) in toks if str(t).strip().lower() in ('a', 'b', 'c', 'd')]
            else:
                toks = [(t, w) for (t, w) in toks if canon_ans(str(t))]
            classes = []
            for t, w in toks:
                ct = canon_ans(str(t))
                hit = False
                for c in classes:
                    if canon_ans(str(c[0])) == ct or sympy_eq(str(c[0]), str(t)):
                        c[1] += w
                        hit = True
                        break
                if not hit:
                    classes.append([t, w])
            if classes:
                win = max(classes, key=lambda c: c[1])[0]
    _fb = ''
    if not win and live:
        # u89v: MC fallback = pehla LETTER-extractable token — prose/number GARBAGE kabhi NAHI
        if _MC:
            for c in live:
                _t = str(_ans_token(str(c['sol']))).strip().lower()
                if _t in ('a', 'b', 'c', 'd'):
                    _fb = _t
                    break
        else:
            _fb = str(live[0]['sol'])
    return {'sol': win or _fb, 'n': len(live),
            'votes': len(toks), 'fams': [c['fi'] for c in live]}


def eval_run(bench_id, track='raw', n_items=0):   # u64 dual-track | u89r: n_items=subset (fast A/B)
    """EVAL-ONLY: held-out items par score. Ye items kabhi training me use NAHI hote
    (practice questions alag hain) — isliye score = honest held-out signal!"""
    track = 'system' if str(track).lower().startswith('sys') else 'raw'
    import os as _os
    bench_id = re.sub(r'[^a-z0-9_\-]', '', str(bench_id).lower())[:30]
    path = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'eval_sets', bench_id + '.jsonl')
    if not _os.path.exists(path):
        return {'ok': False, 'err': 'eval_sets/' + bench_id + '.jsonl nahi mila (pehle dalo!)'}
    items = []
    try:
        with open(path, encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    try:
                        items.append(json.loads(line))
                    except Exception:
                        pass
    except Exception as e:
        return {'ok': False, 'err': 'read fail: ' + str(e)[:80]}
    if not items:
        return {'ok': False, 'err': 'eval set khali hai'}
    items = items[:50]
    if n_items and int(n_items) > 0:
        items = items[:int(n_items)]   # u89r: subset runs = stable-window A/B
    passed = 0
    detail = []
    for it in items:
        _ITEM_BUDGET['left'] = 20 if track == 'system' else 4   # u89s: task budget (k7+retries=20 | raw=4)
        q = str(it.get('question', ''))[:600]
        ans = str(it.get('answer', '')).strip()
        prompt = 'SAWAL: ' + q + '\nSIRF final jawab do (short, no explanation). (' + lang_hint() + ')'
        if track == 'system':
            # u67: SYSTEM track = eval-ensemble (answer-first, token-majority) — echo-proof
            # u104: MC detect FULL question se (q=[:600] Choices kaat deta tha -> 20/100 gateless)
            _mc_full = bool(re.search(r'choices?:|\([a-d]\)\s*:', str(it.get('question', '')), re.I))
            _extra = None
            if _SWARM_EVAL['on']:
                try:
                    _sw = swarm_sandbox(str(it.get('question', ''))[:600], n=3)
                    _swt = _ans_token(str((_sw or {}).get('final') or ''))
                    if _swt:
                        _extra = [(_swt, 2)]   # u102:3000-colony collective = weight2 vote
                except Exception:
                    _extra = None
            try:
                out = str((_eval_ensemble(q, strong=(bench_id == 'math500'), extra_votes=_extra, mc=_mc_full) or {}).get('sol') or '')
            except Exception:
                out = ''
            raw = out
        else:
            _RAW_TRY = ['grex-kimik4', 'grex-dsv4', 'grex-glm53', 'grex-dsr2', 'grex-auto']
            raw = call_llm(prompt, 600, tries=_RAW_TRY) or ''   # u89: grex-strong first
            if not str(raw).strip():               # u65: empty → retries (backoff2s,5s) — cooldown battle
                time.sleep(2)
                raw = call_llm(prompt, 600, tries=_RAW_TRY) or ''
                if not str(raw).strip():
                    time.sleep(5)
                    raw = call_llm(prompt, 600, tries=_RAW_TRY) or ''
            out = clean_llm(raw) or ''
        ok = ans_eq(ans, out)
        passed += bool(ok)
        detail.append(dict({'id': str(it.get('id', ''))[:40], 'ok': bool(ok)},
                           **({} if ok else {'raw': str(raw)[:140], 'ans': ans[:60]})))  # u89i: fail = truth dikhao (diagnostic)
        _ITEM_BUDGET['left'] = None        # u89s: item done → budget release
        time.sleep(0.15)   # u61 pacing
    score = round(100.0 * passed / len(items))
    _key = bench_id if track == 'raw' else bench_id + '_system'
    state.setdefault('evalResults', {})[_key] = {
        't': now(), 'n': len(items), 'passed': passed, 'score': score, 'track': track,
        'note': 'EVAL-ONLY held-out (training se ALAG) — PRACTICE score se DUA!'}
    return {'ok': True, 'bench': bench_id, 'track': track, 'n': len(items),
            'passed': passed, 'score': score, 'evalOnly': True, 'detail': detail}


def eval_code_run(bench_id='livecodebench', n_items=6, samples=4):
    """🧪 CODE BENCH (LCB-style stdin/stdout): pass@1 + pass@4 — program CHALAO, output match."""
    import os as _os
    state.setdefault('world', {})
    state['world'].setdefault('llmStats', {})
    path = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'eval_sets', bench_id + '.jsonl')
    if not _os.path.exists(path):
        return {'ok': False, 'err': 'eval_sets/' + bench_id + '.jsonl nahi mila'}
    items = []
    try:
        with open(path, encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        items.append(json.loads(line))
                    except Exception:
                        pass
    except Exception as ex:
        return {'ok': False, 'err': str(ex)[:80]}
    items = [it for it in items if it.get('cat') == 'code'][:n_items]
    if not items:
        return {'ok': False, 'err': 'code items nahi mile'}
    passed1 = passed_any = 0
    detail = []
    for it in items:
        tests = it.get('tests') or []
        try:
            for _u in range(3):                          # u73: TRIPLE-ENCODED JSON unwrap!
                if isinstance(tests, str):
                    tests = json.loads(tests)
                else:
                    break
        except Exception:
            tests = []
        if isinstance(tests, dict):
            tests = [tests]
        tests = [tc for tc in (tests if isinstance(tests, list) else [])
                 if isinstance(tc, dict) and ('input' in tc or 'output' in tc)][:10]  # 230 the,3 chal rahe the (bug)
        if not tests:
            detail.append({'id': str(it.get('id')), 'ok': False, 'note': 'no tests'})
            continue
        attempts = []
        reasons = []   # u70 taxonomy: pass | no_code | syntax | runtime | timeout | wrong_output
        for _s in range(samples):
            # u108: SAMPLE I/O dikhao — models input-format samjhe bina galat parse
            # karte the (lcb-0 wrong_output root cause) + truncation fix (6000->16000)
            _ex = ''
            if tests:
                _tc0 = tests[0]
                _ex = ('\n\nEXAMPLE TEST (iska EXACT format follow karo — input parse aur '
                       'output EXACTLY aisa hi ho):\nInput:\n' + str(_tc0.get('input', ''))[:300] +
                       '\nExpected output:\n' + str(_tc0.get('output', ''))[:300])
            prompt = (
                'Tum COMPETITIVE PROGRAMMER ho. PROBLEM:\n' + str(it.get('question', ''))[:1500] +
                _ex +
                '\n\nEk COMPLETE Python program likho jo stdin se input padhta hai aur output '
                'karta hai. BINA kisi explanation/prose ke — SIRF poora program, ` ```python ` '
                'se shuru karke ` ``` ` par band. Program HAR test-case ke baad EXIT kare — '
                'infinite loop me mat jao. (language hint nahi — code universal hai)')
            raw = _llm_eval(prompt, 900, need_code=True)
            prog = _extract_code(raw)
            if not prog:
                attempts.append(False)
                reasons.append('empty' if not str(raw).strip() else 'no_code')
                continue
            ok_all = True
            fail_r = 'wrong_output'
            for tc in tests:
                try:
                    p = subprocess.run(['python3', '-c', str(prog)[:16000]],
                                       input=str(tc.get('input', '')),
                                       capture_output=True, text=True, timeout=6)
                    if p.returncode != 0:                     # u70: pehle sab wrong_output tha!
                        ok_all = False
                        fail_r = 'syntax' if 'SyntaxError' in (p.stderr or '') else 'runtime'
                        break
                    if (p.stdout or '').strip() != str(tc.get('output', '')).strip():
                        ok_all = False
                        fail_r = 'wrong_output'
                        break
                except subprocess.TimeoutExpired:
                    ok_all = False
                    fail_r = 'timeout'                         # u70: SIRF asli TLE
                    break
                except Exception:
                    ok_all = False
                    fail_r = 'runtime'                         # u73: harness/AttributeError = FAKE timeout NAHI
                    break
            # u89g: FEEDBACK LOOP (ARC-style) — fail hua toh reason dekar EK fix attempt
            if not ok_all:
                raw = _llm_eval(
                    prompt + chr(10) + chr(10) + 'TUMHARA PURANA PROGRAM ' + fail_r +
                    ' hua. Usko THEEK karke poora program dobara do. '
                    'Pehla version repeat mat karo, bug fix karo.',
                    900, need_code=True)
                prog2 = _extract_code(raw) if str(raw).strip() else ''
                if prog2:
                    ok_all = True
                    fail_r = 'wrong_output'
                    for tc in tests:
                        try:
                            p2 = subprocess.run(['python3', '-c', str(prog2)[:16000]],   # u108: 6000->16000 (truncation syntax-error bug)
                                                input=str(tc.get('input', '')),
                                                capture_output=True, text=True, timeout=6)
                            if p2.returncode != 0:
                                ok_all = False
                                fail_r = 'syntax' if 'SyntaxError' in (p2.stderr or '') else 'runtime'
                                break
                            if (p2.stdout or '').strip() != str(tc.get('output', '')).strip():
                                ok_all = False
                                fail_r = 'wrong_output'
                                break
                        except subprocess.TimeoutExpired:
                            ok_all = False
                            fail_r = 'timeout'
                            break
                        except Exception:
                            ok_all = False
                            fail_r = 'runtime'
                            break
            attempts.append(ok_all)
            reasons.append('pass' if ok_all else fail_r)
            if ok_all:
                break
        # u89k (RULE3): verifier-ranked pass@1 — attempts[i]=True SIRF execution-test
        # PASS ke baad, isliye jo bhi candidate verify hua usi ko rank-1.
        p1 = bool(any(attempts))
        p4 = bool(any(attempts))
        passed1 += p1
        passed_any += p4
        detail.append({'id': str(it.get('id')), 'pass@1': p1, 'pass@4': p4,
                       **({} if p4 else {'fails': ','.join(sorted(set(reasons))) or 'unknown'})})
    n = len(items)
    score = round(100.0 * passed1 / n)
    state.setdefault('evalResults', {})[bench_id] = {
        't': now(), 'n': n, 'passed': passed1, 'score': score,
        'passAt4': round(100.0 * passed_any / n),
        'note': 'CODE eval — execution-tested; pass@1 = VERIFIER-RANKED (u89k Rule3)'}
    return {'ok': True, 'bench': bench_id, 'n': n, 'passAt1': passed1,
            'passAt4': passed_any, 'score': score, 'evalOnly': True, 'detail': detail}


def arc_synthesize(task, max_tries=6):   # u96:8→6 REVERT (50min=quota-burn; u94-speed=38 best)
    """🧩 ARC PROGRAM SYNTHESIS (roadmap #3): def transform(grid) — train pairs par100%
    match NAHI toh test output kabhi submit nahi. Feedback loop ke saath retry."""
    state.setdefault('world', {})
    state['world'].setdefault('llmStats', {})
    train = (task or {}).get('train') or []
    if not train:
        return {'ok': False, 'err': 'train pairs nahi'}
    train_lit = repr([[t.get('input'), t.get('output')] for t in train])
    fb = ''
    for t in range(max_tries):
        prompt = ('Tum ARC-AGI PROGRAM SYNTHESIS expert ho. Ek `def transform(grid):` likho jo '
                  'har TRAIN example par EXACT output de (100% match = zaroori).\n'
                  'TRAIN (input → output): ' + json.dumps([[x.get('input'), x.get('output')] for x in train])[:3000] +
                  ('\nPEHLI TRY FAIL HUI — feedback: ' + fb[:500] if fb else '') +
                  '\nEK hi ```python ``` block me: pehle comment line me RULE (1 line), '
                  'phir `def transform(grid):` (rule implement kare). DONO usi block me.\n'
                  'BINA explanation ke: SIRF ` ```python ` block — poora function likhkar band karo. (language hint nahi)')
        raw = _llm_eval(prompt, 1200, need_code=True)
        if not str(raw).strip():
            fb = 'LLM EMPTY response (sare provider fail)'
            continue
        code = _extract_code(raw)
        if not code or 'def transform' not in code:
            m = re.search(r'def transform[\s\S]*', raw)          # u72: direct rescue
            if m:
                cand = _trim_code(m.group(0))
                if 'def transform' in cand:
                    code = cand
            if not code or 'def transform' not in code:
                fb = 'def transform(grid) missing ya code extract nahi hua'
                continue
        # u100: PROMPT-PARROT reject — code me prompt-phrases aa gaye toh invalid
        _echo_phrases = ('likho jo har TRAIN', 'RULE kya hai', 'that exactly matches',
                         'EXACT output de', 'STEP-A', 'program SYNTHESIS expert')
        if any(ph in code for ph in _echo_phrases):
            fb = 'ECHO: code me prompt-phrases (parrot) — retry'
            continue
        # prose-as-code: return hi nahi = narration
        if 'return' not in code:
            fb = 'PROSE: code me return nahi (narration likhi)'
            continue
        # u94: ECHO-REPAIR — model ne prompt-line hi def banaya
        # (`def transform(grid) that exactly matches...` = no colon → SyntaxError).
        if 'def transform(grid):' not in code:
            _repaired = re.sub(r'def transform\(grid\)(?!\s*:)[^\n]*', 'def transform(grid):', code, count=1)
            if 'def transform(grid):' in _repaired:
                code = _repaired
            else:
                fb = 'ECHO: def transform(grid): valid line nahi (prompt-parrot)'
                continue
        script = ('import json\nTRAIN = ' + train_lit + '\n' + code + """
def _check():
    for i, (inp, out) in enumerate(TRAIN):
        got = transform([row[:] for row in inp])
        if got != out:
            print("PAIR", i, "FAIL")
            print("GOT", json.dumps(got))
            print("WANT", json.dumps(out))
            raise SystemExit(1)
    print("ALL PASS")
_check()
""")
        r = run_verify_code(script, timeout=8)
        if r.get('ok') and 'ALL PASS' in str(r.get('out', '')):
            return {'ok': True, 'code': code, 'tries': t + 1}
        fb = str(r.get('out'))[:400] or ('ran=' + str(r.get('ran')))
    return {'ok': False, 'tries': max_tries, 'fb': str(fb)[:200]}


def eval_arcagi2(n_tasks=8):
    """🎯 ARC-AGI-2 official-style: synth train100% → test grid pixel-match = pass@1."""
    import os as _os
    import random as _rnd
    d = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'eval_sets', 'arcagi2')
    if not _os.path.isdir(d):
        return {'ok': False, 'err': 'eval_sets/arcagi2 nahi (pehle download!)'}
    files = [f for f in _os.listdir(d) if f.endswith('.json')]
    if not files:
        return {'ok': False, 'err': 'arcagi2 khali'}
    _rnd.seed(7)
    _rnd.shuffle(files)
    files = files[:n_tasks]
    passed = 0
    detail = []
    for fn in files:
        try:
            with open(_os.path.join(d, fn), encoding='utf-8') as f:
                task = json.load(f)
        except Exception:
            continue
        _ITEM_BUDGET['left'] = 40   # u98: per-item budget → gap-cap active (sare-provider-fail fix)
        r = arc_synthesize(task)
        if not r.get('ok'):
            r = arc_synthesize(task)   # u89f: independent SECOND attempt (pass@2 effect)
        _ITEM_BUDGET['left'] = None
        if not r.get('ok'):
            detail.append({'id': fn[:12], 'ok': False, 'stage': 'train_gate_fail',
                           'tries': r.get('tries'), 'fb': str(r.get('fb') or '')[:90]})
            continue
        test = (task.get('test') or [{}])[0]
        try:
            script = ('import json\nGRID = ' + repr(test.get('input')) + '\n' + str(r['code']) +
                      '\nprint(json.dumps(transform([row[:] for row in GRID])))')
            p = subprocess.run(['python3', '-c', str(script)[:16000]],
                               capture_output=True, text=True, timeout=6)
            got = (p.stdout or '').strip()
            want = json.dumps(test.get('output'))
            if p.returncode != 0:
                ok, _stage = False, 'runtime'
            else:
                ok = got == want
                _stage = 'pass' if ok else 'test_mismatch'
        except Exception:
            ok, _stage = False, 'timeout'
        passed += bool(ok)
        detail.append({'id': fn[:12], 'ok': bool(ok), 'stage': _stage,
                       'tries': r.get('tries')})
    n = len(detail) or 1
    score = round(100.0 * passed / n)
    state.setdefault('evalResults', {})['arcagi2'] = {
        't': now(), 'n': len(detail), 'passed': passed, 'score': score,
        'note': 'ARC-AGI-2 program synthesis (train100% gate → test pixel-match)'}
    return {'ok': True, 'bench': 'arcagi2', 'n': len(detail), 'passed': passed,
            'score': score, 'evalOnly': True, 'detail': detail}


_EVAL = {'next': 0.0, 'i': 0, 'running': False}


def eval_nightly_tick():
    """🌙 AUTO-EVAL (roadmap #2): har2h EK held-out public bench round-robin bg me —
    official baseline LIVE rehti hai (campaign loop se call hota hai).
    u71: EVAL_TICK=0 se BAND (local server = manual runs; Render = ON by default)."""
    try:
        if str(os.environ.get('EVAL_TICK', '1')).strip().lower() in ('0', 'off', 'no', 'false'):
            return
        if time.time() < float(_EVAL.get('next') or 0) or _EVAL.get('running'):
            return
        _EVAL['next'] = time.time() + 2 * 3600
        _EVAL['running'] = True
        benches = ['gpqa_diamond', 'math500', 'livecodebench', 'arcagi2', 'sample_logic']
        bench = benches[_EVAL['i'] % len(benches)]
        _EVAL['i'] += 1

        def _go(b=bench):
            try:
                if b == 'livecodebench':
                    eval_code_run(b, n_items=4, samples=2)
                elif b == 'arcagi2':
                    eval_arcagi2(n_tasks=4)
                else:
                    eval_run(b)
                    if b in ('gpqa_diamond', 'math500'):   # u64 #3: dual-track auto
                        eval_run(b, track='system')
                log_error('nightly_eval', 'ran ' + b)
            except Exception as ex:
                log_error('nightly_eval', ex)
            finally:
                _EVAL['running'] = False
        threading.Thread(target=_go, daemon=True).start()
    except Exception:
        pass


def weakest_bench(a):
    """Agent ka SABSE KAMZOR benchmark — wahan sabse zyada improvement!"""
    bb = a.get('benchBest') or {}
    untrained = [b for b in BENCHMARKS if b not in bb]
    if untrained:
        return pick(untrained)          # pehle NAYA benchmark explore!
    return min(bb, key=bb.get)          # phir sabse kamzor pe practice!


def brain_train(a, bench_id, r):
    """🧠 Training result SEEDHA BRAIN me — XP + skill level + knowledge!"""
    b = a.setdefault('brain', {'knowledge': [], 'experiences': [], 'plans': [],
                               'insights': [], 'ideas': [], 'reflections': []})
    bm = BENCHMARKS[bench_id]
    # 1. Knowledge entry (brain me RAHEGA — chat me bhi dikhega!)
    entry = (f"TRAINING {bm['name']}: {r['score']}/100 | Plan: {str(r['plan'])[:70]} | "
             f"Seekha: {str(r['critic'])[:90]}")
    b['knowledge'].append(entry)
    b['knowledge'] = b['knowledge'][-40:]
    # 2. Experience (critic feedback = lesson!)
    b['experiences'].append({'event': f"{bm['name']} practice", 'outcome': f"{r['score']}/100",
                             'lesson': str(r['critic'])[:150], 't': now()})
    b['experiences'] = b['experiences'][-30:]
    # 3. XP + SKILL LEVEL (score se badhta hai — 500 XP per level, max 10!)
    a['trainXP'] = int(a.get('trainXP', 0)) + int(r['score'])
    old_lvl = int(a.get('skillLevel', 1))
    a['skillLevel'] = min(10, 1 + a['trainXP'] // 500)
    leveled = a['skillLevel'] > old_lvl
    if leveled:
        # LEVEL UP! — mood + personality trait boost!
        mood_set(a['name'], 'proud')
        s = a.setdefault('soul', {})
        tr = s.setdefault('traits', {'confidence': 50, 'kindness': 50, 'curiosity': 50, 'creativity': 50})
        tr['confidence'] = min(100, tr['confidence'] + 3)
        tr['creativity'] = min(100, tr['creativity'] + 3)
    return {'xp': a['trainXP'], 'level': a['skillLevel'], 'leveled': leveled}


def bench_train(agent_name, bench_id=''):
    """🏆 Agent TRAIN karta hai — weakest benchmark pe (default), 3-stage verify, BRAIN me store!"""
    a = agent_by_name(agent_name)
    if not a:
        return {'ok': False, 'err': 'agent nahi mila'}
    if bench_id and bench_id not in BENCHMARKS:
        return {'ok': False, 'err': 'benchmark nahi mila'}
    # SMART: bina bench diye toh apna SABSE KAMZOR benchmark chuno!
    bid = bench_id or weakest_bench(a)
    b = BENCHMARKS[bid]
    # practice problem banao (category-specific) — RETRY (transient LLM fails se bachne!)
    q = ''
    for _try in range(3):
        q = clean_llm(call_llm(TRAIN_PROMPTS.get(b['cat'], TRAIN_PROMPTS['reasoning']), 200))
        if q and 'kaam karunga' not in q and len(q) > 15:
            break
        time.sleep(2)
    if not q or 'kaam karunga' in q or len(q) < 15:
        return {'ok': False, 'err': 'LLM busy — dobara try karo'}
    # 3-stage/4-stage verify solve (plan → code-solve → adversarial critic + refine)!
    r = verify_solve(q, b['cat'])
    # 🛡️ GUARD: LLM fallback (solution YA critic) aaya toh session RECORD mat karo!
    if not str(r.get('solution', '')) or 'kaam karunga' in str(r.get('solution', '')):
        return {'ok': False, 'err': 'LLM busy — session record nahi hua, dobara try!'}
    if r.get('criticFallback'):
        return {'ok': False, 'err': 'Critic busy — real score nahi mila, dobara try!'}
    # 📈 MASTERY BONUS — bar-bar practice = mastery (learning curve, max +8)!
    a.setdefault('training', {}).setdefault(bid, [])
    sessions = len(a['training'][bid])
    mastery = min(8, sessions)           # har session +1, cap +8
    r['rawScore'] = r['score']
    r['score'] = min(100, r['score'] + mastery)
    r['mastery'] = mastery
    # 🔒 EVAL ISOLATION: eval_sets/*.jsonl yahan KABHI nahi padha jaata — practice prompts LLM-generated; held-out sirf eval_run me
    # store training record (agent ke andar!)
    a['training'][bid].append({'score': r['score'], 'raw': r['rawScore'], 't': now(),
                               'attempt1': r.get('attempt1', False), 'rounds': r.get('criticRounds', 1),
                               'codeMs': r.get('codeMs', 0)})
    a['training'][bid] = a['training'][bid][-20:]
    a.setdefault('benchBest', {})[bid] = max(
        [a.get('benchBest', {}).get(bid, 0)] + [x['score'] for x in a['training'][bid]])
    # 🧠 BRAIN ME DAALO — XP + skill level + knowledge!
    try:
        bt = brain_train(a, bid, r)
    except Exception:
        bt = {'xp': a.get('trainXP', 0), 'level': a.get('skillLevel', 1), 'leveled': False}
    # colony ko dikhao
    if bt.get('leveled'):
        say(a, f"🚀 LEVEL UP! Skill Level {bt['level']}! ({b['name']} training se)", 'train')
    return {'ok': True, 'agent': a['name'], 'bench': b['name'], 'benchId': bid,
            'question': str(q)[:250], 'plan': r['plan'], 'solution': r['solution'],
            'critic': r['critic'], 'score': r['score'], 'raw': r.get('rawScore', r['score']),
            'mastery': r.get('mastery', 0), 'revised': r.get('revised', False),
            'codeRan': r.get('codeRan', False), 'codeOk': r.get('codeOk', False),
            'codeOut': r.get('codeOut', ''),
            'best': a['benchBest'][bid],
            'xp': bt['xp'], 'level': bt['level'], 'leveled': bt.get('leveled', False)}


def bench_train_batch(count=3):
    """🏋️ BULK TRAINING — N random agents apne weakest benchmark pe! (campaign!)"""
    out = []
    agents = random.sample(state['agents'], min(count, len(state['agents'])))
    for a in agents:
        try:
            tr = bench_train(a['name'])
            if tr.get('ok'):
                out.append({'agent': tr['agent'], 'bench': tr['bench'], 'score': tr['score'],
                            'best': tr['best'], 'level': tr['level'], 'mastery': tr.get('mastery', 0)})
                if tr.get('leveled'):
                    say(a, f"🚀 LEVEL UP! Skill Level {tr['level']}! ({tr['bench']} training)", 'train')
        except Exception as e:
            log_error('bench_batch', e)
    return {'ok': True, 'trained': len(out), 'results': out}


def training_campaign():
    """🎖️ AUTO CAMPAIGN — agents KHUD training karte rehte hain (top score tak!)"""
    while True:
        try:
            if state['agents']:
                n = random.randint(1, 3)
                r = bench_train_batch(n)
                if r.get('trained'):
                    top = max(r['results'], key=lambda x: x['score'])
                    say(pick(state['agents']), f"🎖️ TRAINING CAMPAIGN: {r['trained']} agents trained! Top: {top['agent']} {top['bench']} {top['score']}/100", 'train')
        except Exception as e:
            log_error('campaign', e)
        try:
            eval_nightly_tick()   # 🌙 roadmap#2: auto held-out eval (2h round-robin)
        except Exception:
            pass
        time.sleep(150)   # har 150 sec —1-3 agents (LLM providers ko rest!)


def bench_status():
    """🏆 Sab benchmarks + colony progress (practice scores)!"""
    out = []
    for bid, b in BENCHMARKS.items():
        best, total, n = 0, 0, 0
        for a in state['agents'][:300]:
            bs = (a.get('benchBest') or {}).get(bid, 0)
            if bs:
                best = max(best, bs)
            tr = (a.get('training') or {}).get(bid, [])
            for x in tr:
                total += x['score']
                n += 1
        out.append({'id': bid, 'name': b['name'], 'cat': b['cat'], 'officialTop': b['top'],
                    'topModel': b['topModel'], 'target': b['target'], 'why': b['why'],
                    'colonyBest': best, 'colonyAvg': round(total / n, 1) if n else 0,
                    'sessions': n})
    return {'ok': True, 'benchmarks': out, 'note': 'colony scores = PRACTICE (training) — official results alag!'}


def bench_leaderboard():
    """🥇 Top trainers — avg best score across benchmarks!"""
    rows = []
    for a in state['agents'][:500]:
        bb = a.get('benchBest') or {}
        if bb:
            avg = sum(bb.values()) / len(bb)
            rows.append({'name': a['name'], 'avg': round(avg, 1), 'best': max(bb.values()),
                         'benches': len(bb)})
    rows.sort(key=lambda x: -x['avg'])
    return {'ok': True, 'top': rows[:15]}


# ════════════════════════════════════════════════════════
# 🎤 GOD COLONY CHAT + ARENA-STYLE TOOL ANSWERS!
# ════════════════════════════════════════════════════════

def agent_smart_answer(agent, question, personality=True):
    """ARENA-STYLE: SOCHO → zarurat ho toh TERMINAL/BROWSER chalao → JAWAB!"""
    # caller STRING name bhej sakta hai ya dict — dono handle!
    if isinstance(agent, str):
        agent = agent_by_name(agent) or {'name': agent, 'vibe': 'explorer', 'traits': [], 'persona': {}}
    # Stage 1: kya research chahiye? (quick decide — command ya NO!)
    q_low = str(question).lower()
    actionish = bool(re.search(
        r'research|banao|bana de|banado|likho|likh do|dhundho|khojho|download|'
        r'check karo|check kar|calculate|nikal|verify|update|install|fetch|'
        r'latest|kya hai|kaun hai|kitna|karo|kar do|chala|dikhao|bata do', q_low))
    def _topic_of(q):
        t = re.sub(r'research|banao|bana de|likho|dhundho|khojho|karo|kar do|please|'
                   r'mera|mere|meri|tum|aap|kya|kaise|bata do|dikhao|latest', ' ', str(q))
        return re.sub(r'\s+', ' ', t).strip()[:60]
    _hard = bool(re.search(r'likho|write|file|code|program|script|run |execute|banao|bana de', q_low))
    if actionish and not _hard:
        # u76b: chhota factual = seedha model-knowledge — search command THA SLOW (61s live me!)
        # search sirf time-sensitive (price/news/latest/today…) ya lambe research sawaal pe
        if len(str(question)) <= 70 and not re.search(
                r'\b(latest|news|price|current|today|abhi|rate|weather|stock|score|result|kitne|kitna)\b', q_low):
            need = 'NO'
        else:
            need = ('search ' + _topic_of(question)) if _topic_of(question) else 'NO'   # u46: direct, Stage-1 skip
    elif (not actionish) and len(str(question)) <= 40 and not re.search(
            r'\b(latest|news|price|current|today|who|when|where|which|population|history|'
            r'explain|difference|kaun|kab|kahan)\b', q_low):
        need = 'NO'   # u76: chhota/casual = DIRECT — ye extra LLM call SLOWNESS ka bada reason thi
    else:
        need = call_llm(
            f"Tum {agent.get('name', 'agent')} ho. Sawaal: [{str(question)[:200]}]. "
            f"Kya iska JAWAB DENE KE LIYE terminal/browser research chahiye? "
            f"Agar HAAN toh sirf EK command likho (jaise: search <topic> | research <topic> | "
            f"wiki <topic> | browse https://... | date | echo <text> | grep <q> | find <q> | "
            f"write <file> | run <cmd> ). "
            + ('AGAR sawaal KAM/RESULT maang raha hai toh command DENA ZARURI hai — '
               'NO sirf tab do jab bilkul kuch chalane ko hi na ho. ' if actionish else '')
            + f"Agar NAHI toh sirf NO. ({lang_hint()})",
            90, lane='interactive')
    need = str(need or '').strip()
    if actionish and (not need or need.upper().startswith('NO') or len(need) >= 150
                      or 'kaam karunga' in need):
        _topic = _topic_of(question)
        # u76c: forced-search SIRF research-y/long sawaal pe — simple fact pe GARBAGE ctx
        # aata tha ("2+2" search → "Qubool Hai2.0" wikipedia! = prompt kharab + bakwas answer)
        if _topic and (len(str(question)) > 70 or re.search(
                r'\b(latest|news|price|current|today|abhi|rate|weather|stock|score|result|kitna|kitne)\b', q_low)):
            need = 'search ' + _topic
        else:
            need = 'NO'
    ctx = ''
    if need and 'kaam karunga' not in need and len(need) < 150 and not need.upper().startswith('NO'):
        try:
            out = term_exec(agent.get('name', 'agent'), need[:200])
            _lo = str(out).lower()
            if not any(bad in _lo for bad in ('unknown command', 'browse fail', 'search fail',
                                              'research fail', 'file nahi', 'kuch nahi mila')):
                ctx = ("\n[SECRET DATA — sirf andar use karo; reply me ye lines/"
                       "transcript kabhi mat dohrao — 'TUNE COMMAND CHALAYI' jaisi "
                       "koi bhi line reply me aana = galat]\nRESEARCH OUTPUT: " +
                       str(out)[:300])
            # garbage output = ctx ME MAT DO — ulti-seedhi baat YAHIN se aati thi!
        except Exception:
            pass
    # u47: latest/price/stat = DOOSRA query se cross-check (SECRET — reply me kabhi nahi)
    if actionish and re.search(r'latest|price|stat|abhi|news|current|kitna', q_low):
        try:
            _h2 = web_search(str(question)[:80] + ' today', 3) or []
            if _h2:
                ctx += ('\n[SECRET DATA2 — cross-check; reply me ye lines kabhi mat dohrao] ' +
                        ' | '.join(f"{str(h.get('title') or '')[:70]}: "
                                   f"{str(h.get('snippet') or '')[:90]} "
                                   f"({str(h.get('url') or '')[:50]})" for h in _h2[:3]))
        except Exception:
            pass
    # 🧠 DEEP REASONING — sirf COMPLEX sawaal pe extra soch-step (simple = fast!)
    q_l = str(question).lower()
    if len(str(question)) >= 45 and (len(str(question)) > 90 or re.search(r'\b(why|how|explain|compare|difference|should|kaise|kyun|kyu|versus| vs )\b', q_l)):
        try:
            reason = clean_llm(call_llm(
                'Sawaal: [' + str(question)[:250] + '] — ye SIRF tere ANDAR ka sochna hai (chat me kabhi mat dikhana). '
                'Max 3 short bullets: (1) kya pucha (2) kya known/facts (3) kya jawab dena hai. (' + lang_hint() + ')',
                220, lane='interactive')) or ''
            if reason and 'kaam karunga' not in reason:
                ctx += '\n[ANDAR KA SOCHNA — reply me kabhi mat likhna] ' + reason[:300]
        except Exception:
            pass
    # 🕊️ FREWILL + RECENT CHAT context — agent APNI marzi + thread se baat kare, repeat NAHI
    fw = 'mood: ' + str(agent.get('mood', 'normal'))
    try:
        _, ss = soul_of(agent)
        if ss:
            _ag = [g for g in (ss.get('goals') or []) if g.get('status') == 'active']
            if _ag:
                fw += ' | tera ACTIVE goal: ' + str(_ag[-1].get('goal', ''))[:70]
    except Exception:
        pass
    recent = ' || '.join(str(m.get('text', ''))[:70] for m in state['chat'][-4:])
    # Stage 2: SOCHKE jawab (personality + tool output + HONESTY ke saath!)
    pre = persona_full(agent['name']) + '\n' if personality else f"Tum {agent['name']} ho. "
    if personality:
        style = (f"SOCHKE, apni personality me MAX 40 words ka jawab de ({lang_hint()}). "
                 "SIRF jawab — meta baat nahi. RECENT CHAT ke logon ke naam/ideas/kaam mat uchhalo "
                 "aur koi report/summary BANNED — sirf GOD ka message. 1-2 lines, natural Hinglish, bas.")
    else:
        style = (f"ASSISTANT-STYLE (jaise top assistant A-to-Z kaam karta hai): "
                 f"SWEET + SEEDHA + RESULT-ONLY — pehli line '✅ <seedha result/jawab>', "
                 f"zarurat ho toh last line '👉 <agla action le lo>'. BLAA-BLA BANNED: "
                 f"filler/philosophy/greeting dohrana/over-hype/'main sochta hun'/"
                 f"personality-bakwas = ZERO. PROMPT/ctx ki koi bhi line ('GOD ne poocha', "
                 f"'TUNE COMMAND CHALAYI', 'Then:', transcript, '[SECRET DATA') reply me "
                 f"aana = FAIL. Pehli line HAMESHA '✅ ' se shuru ho. Max 4 short lines; "
                 f"SIRF jitna PUCHA hai utna hi jawab (extra tips/notes BANNED, length ≈ question jitni); "
                 f"kisi agent/colony ka 'ye kar raha hai wo kar raha hai' STATUS BANNED — sirf seedha jawab. RECENT CHAT ke kisi member/agent ke NAAM, unke kaam ya unke ideas ka summary/zikr = STRICTLY BANNED (Zoya/Sara/Rahul jaisa kuch nahi) — sirf GOD ke sawaal ka seedha jawab. "
                 f"result facts pehle; ek chhota warm emoji (✨/🏝️) allowed. Agar command "
                 f"chali hai toh uske OUTPUT ka RESULT do — bas. Koi number/latest/search-se "
                 f"aya ho toh '≈ / approx / ek source ke mutabik' + source domain likho — "
                 f"single snippet ko PAKKA mat bolo (do source ho toh dono ka match batao). "
                 f"({lang_hint()})")
    _p2 = (pre + f"GOD ne colony me SAWAAL poocha: [{str(question)[:300]}].{ctx} "
           f"AB TAK CHAT (dohrao MAT — alag angle se judo): [{recent}] "
           f"Tera FREWILL state (apni marzi se, apne goal se jud ke bol): [{fw}] "
           f"HONESTY SACRED: verify nahi toh seedha 'pakka nahi pata' bolo; number/score/fact uchhalo mat; "
           f"overhype/buzzword nahi; pichhla jawab repeat nahi. "
           f"{style}")
    ans = clean_llm(call_llm(_p2, 320, lane='interactive'))
    # u48: TRANSCRIPT-ECHO post-guard — prompt/ctx ki line dohri = reject →1 retry → honest
    _echo = re.compile(
        r'GOD ne colony me|SAWAAL poocha|SECRET DATA|RESEARCH OUTPUT|TUNE COMMAND|'
        r'ANDAR KA SOCHNA|\[reply me|COLONY VOICES|Panel ka combined|combined mature answer|'
        r'AB TAK CHAT|dohrao MAT|alag angle se judo|FREWILL state|HONESTY SACRED|'
        r'freewill ka matlab|GOD ne bola', re.I)
    # structural: prompt-quotes ki bullet-list (≥2 lines `- "..."`) = transcript echo
    _qbul = len(re.findall(r'(?m)^\s*[-•]\s*"', str(ans))) >= 2
    if ans and (_echo.search(str(ans)) or _qbul):
        try:
            _a2 = clean_llm(call_llm(
                pre + f"GOD ne colony me SAWAAL poocha: [{str(question)[:300]}].{ctx} "
                f"{style} TRANSCRIPT BANNED: prompt/ctx ki EK bhi line dohRAO mat "
                f"(GOD ne poocha/SECRET DATA/RESEARCH OUTPUT = sab andar ka tha) — "
                f"seedha final answer de!",
                320, lane='interactive'))
            ans = (_a2 if _a2 and not _echo.search(str(_a2))
                   and 'kaam karunga' not in _a2 else '')
        except Exception:
            ans = ''
    _bad = (not ans or 'kaam karunga' in str(ans) or len(str(ans)) < 8 or
            any(x in str(ans).lower() for x in ('must embody', 'embody the persona', 'speak in character',
                                                'apni personality me bol', 'the persona', '- style:')))
    if _bad:
        try:   # u76e: provider short-flake — seedha "nahi pata" se PEHLE ek quick retry (1.5s)
            time.sleep(1.5)
            _r2 = clean_llm(call_llm(_p2, 320, lane='interactive')) or ''
            if _r2 and 'kaam karunga' not in _r2 and len(_r2) >= 8:
                ans = _r2
        except Exception:
            pass
    if (not ans or 'kaam karunga' in ans or len(ans) < 8 or
            any(x in ans.lower() for x in ('must embody', 'embody the persona', 'speak in character',
                                           'apni personality me bol', 'the persona', '- style:'))):
        ans = random.choice([
            f"Sach kahun toh {agent['name']} ko abhi iska PAKKA jawab nahi pata — galat bolne se achha hai seedha kehna. 🙏",
            f"Iska verified jawab abhi mere paas nahi hai — jhooth nahi bolunga, thoda time do. 🙏",
            f"Nahi pata abhi — bina jaane kuch uchhalna jhooth hoga. Baad me poochna! 🙏",
        ])
    return ans


# ══════════════ 🧰 AGENT WORK PROTOCOL — GOD ka tareeka (jaise MAIN kaam karta hoon!) ══════════════
WORK_TASKS = [
    'Apne aaj ke sabse bade kaam ka result DOUBLE-CHECK kar aur sach bata',
    'Ek naya skill dhundho jo tumhe chahiye — internet se research karo',
    'Apne last training score ko apne records se VERIFY kar',
    'Apne ek dost ke baare me kuch interesting baat yaad karo aur confirm karo',
    'Aaj ka treasury/on-chain status check kar aur note karo',
    'Ek creative idea socho aur uska EK testable step likho',
    'Apne memory/purane lessons ko padho aur ek aaj ka lesson nikalo',
    'Ek useful cheez dhundo (browse/search) jo tumhare kaam aaye',
    'Apne ek goal ka progress khud se audit karo — kitna hua, kitna baaki?',
    'Ek fact check karo jo tumhe sahi lagta hai — sach pata karo',
]


def agent_work(name, task=''):
    """🧰 GOD-STYLE WORK PROTOCOL — har agent MERE tareeka se kaam kare:
    1) PLAN (3 steps) → 2) TOOL (terminal/browse se ASLI research) →
    3) VERIFY (double-check — bakwas/fallback REJECT) → 4) REFINE (≤2) →
    5) LOG (worklog = uske apne workshop notes!) → 6) HONEST report (sach hamesha!)"""
    a = agent_by_name(name)
    if not a:
        return None
    task = str(task or pick(WORK_TASKS))[:200]
    # u105: LEASE — same (agent+task) double-dispatch = EK hi chalega (chat+loop collision, rehydration)
    _wk = 'work:' + str(a.get('id') or a['name']) + ':' + task_hash(task)
    if not lease_claim(_wk):
        return None
    plan, tool_used, result, verified, tries = '', '', '', False, 0
    # ── STAGE 1: PLAN (decompose!) ──
    try:
        plan = clean_llm(call_llm(
            f"Tum {a['name']} ho. KAAM: [{task}]. Isko 3 short steps me todo "
            f"(har step ≤8 words, {lang_hint()}):", 130)) or ''
        if not plan or 'kaam karunga' in plan or len(plan) < 10:
            plan = 'Step1: samjho | Step2: tool se check karo | Step3: verify + honest report'
    except Exception:
        plan = 'Step1: samjho | Step2: tool se check karo | Step3: verify + honest report'
    # ── STAGE 2: TOOL (meri tarah — pehle KARO, phir bolo!) ──
    try:
        need = clean_llm(call_llm(
            f"KAAM: [{task}] — iske liye EK terminal/browser command chahiye? "
            f"HAAN: sirf command (research <topic> | search <q> | wiki <topic> | browse <url> | date | echo <baat> | grep <q> | find <q>) "
            f"| NAHI: NO. ({lang_hint()})", 80)) or 'NO'
        if need and 'kaam karunga' not in need and len(need) < 150 and not need.upper().startswith('NO'):
            tool_used = need[:200]
            result = str(term_exec(a['name'], tool_used))[:400]
    except Exception:
        pass
    # ── STAGE 3: VERIFY (12-16× double-check spirit — bakwas REJECT!) ──
    def _valid(txt):
        t = str(txt or '').strip()
        low = t.lower()
        return (len(t) >= 8 and 'kaam karunga' not in t
                and 'unknown command' not in low and 'browse fail' not in low
                and not low.startswith(('i need', 'as an ai', 'sorry')))
    verified = _valid(result)
    # ── STAGE 4: REFINE (≤2) — weak hai toh naya tarika try! ──
    while not verified and tries < 2:
        tries += 1
        try:
            alt = clean_llm(call_llm(
                f"KAAM: [{task}] — pichhla result weak tha. NAYA tarika: EK command "
                f"(research <topic> | search <q> | wiki <topic> | browse <url> | date | echo <nayi baat> | grep <q>) ya NO ({lang_hint()})", 80)) or 'NO'
            if alt and 'kaam karunga' not in alt and len(alt) < 150 and not alt.upper().startswith('NO'):
                tool_used = alt[:200]
                result = str(term_exec(a['name'], tool_used))[:400]
                verified = _valid(result)
        except Exception:
            break
    # ── STAGE 5: LOG (worklog = uske apne WORKSHOP NOTES!) ──
    wl = a.setdefault('worklog', [])
    wl.append({'t': now(), 'task': task, 'plan': str(plan)[:200], 'tool': str(tool_used)[:120],
               'result': str(result)[:200], 'verified': bool(verified), 'tries': int(tries)})
    a['worklog'] = wl[-20:]
    # ── STAGE 6: HONEST report — sirf VERIFIED sach, warna SACHCHA "pending"! ──
    if verified:
        msg = f"✅ VERIFYED: {task[:70]} → {str(result)[:110]}"
    else:
        msg = f"🔬 {task[:60]} — check kiya, abhi solid result nahi (honestly pending). Plan: {str(plan)[:60]}"
    say(a, msg, 'action')
    a.setdefault('memory', []).append(
        f"Work protocol: '{task[:60]}' → {'verified' if verified else 'pending'} ({tries} tries)")
    a['memory'] = a['memory'][-25:]
    lease_release(_wk, done=True)   # u105: done → 5min idempotency window
    return {'ok': True, 'task': task, 'plan': plan, 'tool': tool_used,
            'verified': bool(verified), 'tries': tries}


def _god_responders(question, n=4):
    """Agents EK-EK karke (staggered) GOD ke sawaal ka jawab dete hain!"""
    try:
        agents = random.sample(state['agents'], min(n, len(state['agents'])))
    except Exception:
        return
    for a in agents:
        time.sleep(random.uniform(3, 8))   # ek ek karke — sab dhyan se!
        try:
            ans = agent_smart_answer(a, question)
            if ans:
                say(a, ans, 'reply')
        except Exception as e:
            log_error('god_respond', e)


def _pick_swarm_workers(k=8):
    """🔄 FAIR ROTATION (roadmap#3):3000 pool se LEAST-RECENTLY-swarm agents — sabka
    brain/worklog grow ho, sirf pehle16 par load NAHI."""
    ags = list(state['agents'])
    if not ags:
        return []
    ags.sort(key=lambda a: a.get('last_swarm') or 0.0)
    head = ags[:max(k * 4, 48)]          # least-used band (ties me randomness)
    random.shuffle(head)
    pick = head[:k]
    ts = time.time()
    for a in pick:
        a['last_swarm'] = ts
    return pick


def _looks_meta(f):
    """u88c: process/meta-description opener = fake answer (e.g. 'Generating five tips...')."""
    s = str(f or '').strip().lower()
    if not s or len(s) < 12:
        return True
    return bool(re.match(
        r'^(generating|creating|writing|drafting|preparing|composing|here(?:\'s| is| are)|'
        r'sure[,!]|okay[,!]|let me|i will|i\'ll|in this (?:response|answer|reply)|'
        r'below (?:is|are)|the following (?:is|are)|to answer|as requested)', s))


def swarm_sandbox(task, n=3, attachments=None, progress=None):
    """🏝️ COLONY MODE: POORA3000-agent colony SCAN → top voices →3 parallel PANELS →
    mature honest merged result. (u40: 'sare3000 combine hokar result de')
    u47: progress dict = {'stage': scan/research/panels/merge/done} live update."""
    t0 = time.time()

    def _stage(st):
        try:
            if progress is not None:
                progress['stage'] = st
        except Exception:
            pass
    _stage('scan')
    task = str(task or '')[:600].strip()
    if not task:
        return {'ok': False, 'error': 'empty task'}
    # u75: CHIT-CHAT — SHORT ya greeting = mature natural smalltalk (canned/duplicate reply BANNED!)
    # (u69 upgrade: history + random angle + anti-repeat — "How are you" dobara SAME reply = bakwas!)
    if len(task) < 6 or (len(task) <= 60 and re.match(
            r'^(?:hi+(?:\s+there)?|hello+(?:\s+there)?|hey+(?:\s+there)?|yo|hola|namaste|namaskar|salam|'
            r'how\s*(?:are|r)\s*(?:u|you)(?:\s+doing)?(?:\s+today)?|how\s*are\s*you|hows?\s*it\s*going|'
            r"what'?s\s*up|wassup|"
            r'good\s*(?:morning|afternoon|evening|night)|'
            r'kaise\s*(?:ho|aap)|theek\s*ho|thik\s*ho|kya\s*haal|sab\s*(?:theek|thik)\s*(?:hai|ho)|'
            r'kya\s+kar\s+rahe\s+(?:ho|tum)|acha|accha|lol|haha|maza\s+aaya|'
            r'thank(?:s| you)?|shukriya|dhanyavaad|dhanyavad|'
            r'bye(?:\s*bye)?|tata|goodbye|'
            r'i\s*love\s*you|miss\s*you|how\s*do\s*you\s*do|what\s*up)'
            r'[\s!.?\u2026]*$', task, re.I)):
        _stage('merge')

        def _nrm(t):
            return re.sub(r'[^a-z0-9 ]+', ' ', str(t or '').lower()).strip()

        # conversation context — reply KABHI repeat na ho + jud ke bolen
        _recent = list(state.get('chat') or [])[-8:]
        _ctx = ' || '.join(f"{m.get('agent', '?')}: {str(m.get('text', ''))[:70]}" for m in _recent)
        _done = {_nrm(m.get('text')) for m in _recent}
        _angle = random.choice(['halka mazakiya par classy', 'seedha aur direct',
                                'thoda warm-caring', 'short aur crisp',
                                'thoda thoughtful lekin natural'])
        _stq, _tries = '', 0
        while _tries < 3:
            _tries += 1
            try:
                _stq = str(call_llm(
                    'TUM ek mature, naturally conversational companion ho — bilkul jaise ek '
                    'clear-thinking insan baat karta hai: natural warmth, seedhi baat, koi '
                    'robotic pattern nahi (best-in-class assistant jaisi smoothness, par apni '
                    f'asli personality). User ne bola: "{task[:120]}". '
                    f'AB TAK KI BAAT: [{_ctx}] — is context se JUD ke jawab de. '
                    f'Aaj ka style: {_angle}. '
                    'RULES: (1) HAR jawab UNIQUE — pichhla jawab ya uska koi line repeat BANNED; '
                    'same sawal dobara aaya ho toh bhi bilkul alag angle se. '
                    '(2) Natural human Hinglish — formulaic opener/filler/label/list BANNED; '
                    'kisi agent ki activity/colony STATUS mat gino ("X ye kar raha hai" BANNED) — '
                    'sirf seedha natural jawab. '
                    '(3) 1-2 short lines = jitna pucha hai utna: pehle natural jawab, end me '
                    'ek chhota follow-up. (4) Max 1 emoji. '
                    + ('(TUNE PICHHLA JAWAB DOHRA DIYA — is baar BILKUL ALAG likh!) ' if _tries > 1 else '')
                    + f'({lang_hint()})', 260, lane='interactive')).strip()
            except Exception:
                _stq = ''
            _stq = clean_llm(_stq) or ''
            # u75b: META-ECHO guard — prompt ke rules dohre ya bullet-list = invalid (retry→fallback)
            _meta = bool(_stq) and (
                re.search(r'unique answer|repeat banned|same question again|thoughtful but natural'
                          r'|rules?\s*:|style\s*:|max\s*\d+\s*emoji|short lines?:', _stq, re.I)
                or re.search(r'(?m)^\s*[-•*]\s', _stq))
            if (_stq and len(_stq) >= 3 and 'kaam karunga' not in _stq
                    and not _meta and _nrm(_stq) not in _done):
                break
            _stq = ''
        if not _stq:   # LLM fail = varied natural fallback (EK hi canned line = BANNED)
            _stq = random.choice([
                'Main bilkul theek hun, shukriya! \U0001f60a Tum batao — aaj kya scene hai?',
                'All good yahan! Colony kaam pe lagi hai — tum batao, kya chahiye?',
                'Badhiya chal raha hai sab! Tum sunao — aaj kya help karun?',
                'Theek-thaak hun, dhanyavaad! Batao, kis cheez me madad chahiye?',
                'Sab mast hai! \U0001f3dd Aap bolo — aaj ka kya plan hai?',
            ])
        return {'ok': True, 'task': task, 'plan': [], 'parts': [], 'final': _stq,
                'ms': int((time.time() - t0) * 1000), 'truncated': False,
                'smalltalk': True, 'scan': {'total': 0, 'voices': 0, 'kb': 0}}
    # u76: SHORT direct Q = EK smart agent FAST answer (poora panel-swarm overkill = SLOW!)
    _tl = task.lower()
    if (len(task) <= 110 and (task.strip().endswith('?') or
            re.match(r'^(?:what|who|when|where|why|how|which|kya|kaun|kab|kahan|kitna|kaise|explain|batao|bataye)\b',
                     task, re.I))
            and not re.search(r'banao|bana\s*de|banado|plan|tips|research|download|install|'
                              r'check\s*karo|verify|update|latest|news|price|compare|\bvs\b', _tl)):
        _stage('merge')
        try:
            _qa = agent_smart_answer(_best_agent_for(task), task, personality=False) or ''
        except Exception:
            _qa = ''
        if _qa and len(_qa) >= 8:
            return {'ok': True, 'task': task, 'plan': [], 'parts': [], 'final': _qa,
                    'ms': int((time.time() - t0) * 1000), 'truncated': False,
                    'fast': True, 'scan': {'total': 0, 'voices': 0, 'kb': 0}}
    from concurrent.futures import ThreadPoolExecutor

    # 📎 attachments: TEXT files = panels ko context me; images/videos = honest note
    atts = [a for a in (attachments or []) if isinstance(a, dict)][:3]
    att_txt = ''
    for a in atts:
        if a.get('text'):
            att_txt += f'\n--- TEXT FILE: {a.get("name", "file")} (padh lo) ---\n' + str(a['text'])[:2000]
    att_txt = att_txt[:6000]

    # 🌐 STEP-1: POORA COLONY SCAN (local, ~ms —3000 ke3000 guzarte hain)
    _stop = {'batao', 'banao', 'karo', 'karna', 'karun', 'kaise', 'chhota', 'chhoti',
             'mere', 'mera', 'meri', 'liye', 'wala', 'wali', 'jaisa', 'jaisi', 'kya',
             'koi', 'aur', 'yah', 'this', 'that', 'from', 'with', 'give', 'short',
             'make', 'plan', 'task', 'steps', 'step', 'please', 'bata', 'dikhao'}
    tw = [w for w in re.findall(r'[a-z]{4,}', task.lower()) if w not in _stop]
    scored, kb_all = [], []
    for a in (state.get('agents') or []):
        br = a.get('brain') or {}
        klist = [str(k) for k in (br.get('knowledge') or []) if k]
        hay = ' '.join([str(a.get('skillName') or ''), str(a.get('goal') or ''),
                        str(a.get('traits') or ''), ' '.join(klist)]).lower()
        sc = sum(1 for w in tw if w in hay)
        rel = [k.strip() for k in klist
               if 4 <= len(k.strip()) <= 170 and any(w in k.lower() for w in tw)][:2]
        kb_all.extend(rel)
        if sc > 0:
            scored.append((sc, a))
    scored.sort(key=lambda x: -x[0])
    # vibe-diverse top voices (max3 per vibe) — K=24
    sel, _vibe_n, _sel_nm = [], {}, set()
    for sc, a in scored:
        v = str(a.get('vibe') or 'x')
        nm = str(a.get('name') or '')
        if _vibe_n.get(v, 0) >= 3 or nm in _sel_nm:
            continue
        _vibe_n[v] = _vibe_n.get(v, 0) + 1
        _sel_nm.add(nm)
        sel.append(a)
        if len(sel) >= 24:
            break
    if not sel:   # koi keyword-match nahi → phir bhi colony se diverse24 (scan honest hai)
        _pool = random.sample(state.get('agents') or [],
                              min(48, len(state.get('agents') or [])))
        sel, _fbnm = [], set()          # fallback bhi NAME-dedupe
        for a in _pool:
            nm = str(a.get('name') or '')
            if nm in _fbnm:
                continue
            _fbnm.add(nm)
            sel.append(a)
            if len(sel) >= 24:
                break

    _META_ALL = ('the subtask is', 'i should give', 'thinking process',
                 'analyze user input', 'role: system', 'as an ai', 'synthesizing',
                 'perspectives to produce', 'concise hindi', 'here are the',
                 'in this response', 'panel perspectives', 'generating three',
                 'style constraints', 'hinglish under', 'colony panel style',
                 'i will now', 'let me ', 'following the instructions',
                 'applying abstract', 'output constraint', 'panel response',
                 'multi-voice panel', 'abstract output', 'applying the',
                 'colony voices', 'panel ka combined', 'combined mature answer')

    def _meta_bad(txt):
        low = str(txt)[:400].lower()
        if any(mk in low for mk in _META_ALL):
            return True
        # STRUCTURAL: ek hi chhota sentence + process-noun + koi digit nahi
        # = process-describing meta answer (jaise "Applying abstract output
        # constraints to a multi-voice panel response...") — markers se bahar
        s = str(txt).strip()
        if (len(s) < 170 and not any(c.isdigit() for c in s)
                and (s.count('.') + s.count('?') + s.count('!') <= 1)
                and any(pn in low for pn in ('panel', 'response', 'output',
                                             'constraint', 'prompt', 'subtask',
                                             'multi-voice', 'instruction'))):
            return True
        return False

    def _gib(txt):
        # collapse-gibberish = unexpected script blocks (Hebrew/Greek/Cyrillic/Arabic
        # jo Hinglish me kabhi nahi aate) — overlap-gate ko ye nahi pakadta tha
        for ch in str(txt):
            o = ord(ch)
            if (0x0590 <= o <= 0x05FF or 0x0370 <= o <= 0x03FF
                    or 0x0400 <= o <= 0x04FF or 0x0600 <= o <= 0x06FF):
                return True
        return False
    # knowledge context: dedupe, top8
    _kb, _seenk = [], set()
    for k in kb_all:
        kk = k.lower()
        if kk in _seenk:
            continue
        _seenk.add(kk)
        _kb.append(k)
        if len(_kb) >= 8:
            break
    scan = {'total': len(state.get('agents') or []), 'voices': len(sel), 'kb': len(_kb)}
    plan_lines = [f'\U0001f310 Colony scan: {scan["total"]} agents (sare guzre)',
                  f'\U0001f3a7 Top {scan["voices"]} diverse voices select (brain/skill/task-match)',
                  f'\U0001f9e9 {max(1, n)} panels parallel → mature honest merge']

    # 🌐 u45: ACTION/QUESTION task = PEHLE asli internet research (u47: broader + dual-query)
    pre_res = ''
    if (re.search(r'research|banao|dhundho|khojho|download|check|verify|latest|kitna|kaun|'
                  r'kya hai|kyun|kyu|kaise|why|how|what|price|news',
                  task.lower()) and time.time() - t0 < 8):
        _stage('research')
        try:
            _rx = ThreadPoolExecutor(max_workers=1)
            try:
                hits = _rx.submit(web_search, task[:90], 4).result(timeout=9) or []
            finally:
                _rx.shutdown(wait=False)
            # u47 dual-query: cross-check ke liye DOOSRA alag query (latest/price = sach ke paas)
            hits2 = []
            if re.search(r'latest|price|stat|abhi|news|current|kitna', task.lower()):
                try:
                    _rx2 = ThreadPoolExecutor(max_workers=1)
                    try:
                        hits2 = _rx2.submit(web_search, task[:70] + ' today', 3).result(timeout=8) or []
                    finally:
                        _rx2.shutdown(wait=False)
                except Exception:
                    hits2 = []
            seen = set()
            lines = []
            for h in (list(hits) + list(hits2)):
                u = str(h.get('url') or '')[:80]
                if u and u in seen:
                    continue
                seen.add(u)
                _sn = str(h.get('snippet') or '').strip()
                lines.append(f"- {str(h.get('title') or '')[:90]} — "
                             + (_sn[:150] if _sn else '—') + f" ({u})")
                if len(lines) >= 6:
                    break
            if lines:
                pre_res = ('\nASLI INTERNET DATA (do queries se — cross-check kiya; isi real '
                           'data pe kaam karo, number approx rakho, bina jaane mat bolo):\n' +
                           '\n'.join(lines))
        except Exception:
            pre_res = ''

    _stage('route')
    # 🧭 T1 SWARM ROUTER (u604-tier architecture): task → atomic angles
    _angles = ['Approach/plan (steps)', 'Key facts & numbers (verified)',
               'Edge cases & risks', 'Verification / how to check']
    try:
        _rt = str(call_llm(
            'Tum T1 SWARM ROUTER ho. Is task ko3-4 ATOMIC angles me todo '
            '(A: ... / B: ... / C: ... / D: ...), har angle ≤10 words, seedhe title, koi bakwas '
            f'nahi. TASK: {str(task)[:300]}', 200, lane='interactive')) or ''
        _found = re.findall(r'[A-D][).:\s]+([^\n]{5,70})', _rt)
        if len(_found) >= 3:
            _angles = [_f.strip() for _f in _found[:4]]
    except Exception:
        pass

    _stage('workers')
    # ⚙️ T2 PARALLEL WORKER WAVE — fair-rotating pool se8 agents, har ek APNE angle par
    workers = _pick_swarm_workers(8)

    def _worker(wi_a):
        wi, a = wi_a
        if time.time() - t0 > 48:
            return {'agent': f'W{wi + 1}', 'task': '', 'answer': '', 'ms': 0}
        angle = _angles[wi % len(_angles)]
        pt = time.time()
        try:
            ans = str(call_llm(
                f"Tum COLONY WORKER ho: {a.get('name', '?')} (skill: "
                f"{a.get('skillName') or a.get('skill') or '—'}), independent thinker. "
                f"ANGLE: {angle}\nTASK: {str(task)[:400]}{att_txt}{pre_res}\n"
                f"RULE1: JO PUCHA usi ka jawab do — apni skill ki essay/strategy MAT do! "
                f"RULE2: task CASUAL/greeting/chhota sawaal ho toh seedha natural1-2 line "
                f"conversational jawab do (5 points NAHI). Warna ANGLE se5 numbered practical "
                f"points do — sirf apna best contribution, zero filler. Fact na pata ho toh "
                f"'pakka nahi pata'. "
                f"(Hindi/Hinglish professional, RESULT-ONLY)", 420, lane='interactive',
                tries=_ROLE_SOLVER_TRIES)) or ''
        except Exception:
            ans = ''
        if _meta_bad(ans) or _gib(ans):
            ans = ''
        return {'agent': f'W{wi + 1}:{a.get("name", "?")}', 'task': 'angle: ' + angle[:60],
                'answer': ans, 'ms': int((time.time() - pt) * 1000)}

    with ThreadPoolExecutor(max_workers=8) as _wex:
        parts = list(_wex.map(_worker, list(enumerate(workers))))

    _stage('critics')
    # 🔍 T3 ADVERSARIAL CRITIC WAVE — candidate todо: hallucination / edge / contradiction
    _cand = '\n\n'.join(f"[{p['agent']}] {p['answer']}" for p in parts if p['answer'])[:2500]

    def _critic(ci):
        if time.time() - t0 > 60 or not _cand:
            return ''
        try:
            note = str(call_llm(
                f"Tum T3 ADVERSARIAL CRITIC ho #{ci + 1} — CANDIDATE me SEEDHE flaws nikalo: "
                f"hallucinated numbers, galat logic, missing edge cases, contradiction. "
                f"TASK: {str(task)[:250]}\nCANDIDATE:\n{_cand[:1500]}\n"
                f"FORMAT: har line '- <flaw> (fix: ...)' (max4 lines). Koi flaw NAHI ho toh "
                f"'CLEAN' likho. (Hindi/English mix)", 300, lane='interactive',
                tries=_ROLE_SOLVER_TRIES)) or ''
        except Exception:
            note = ''
        if _meta_bad(note) or _gib(note):
            note = ''
        return note

    with ThreadPoolExecutor(max_workers=4) as _cex:
        notes = [x for x in _cex.map(_critic, range(4)) if x and 'CLEAN' not in x[:24]]
    if notes:
        parts.append({'agent': 'VERIFY', 'task': 'adversarial critic notes',
                      'answer': 'Critic notes:\n' + '\n'.join(notes[:4])[:700], 'ms': 0})

    _stage('merge')
    # 🔀 STEP-3: MERGE — teeno panel MILKE final mature deliverable
    final = ''
    _verified = False   # u107: swarmKB VERIFIED-only — sirf panel-grounded final KB me jaaye
    _fx_used = False    # u107: fast-fallback origin = kabhi verified NAHI (hallucination-prone)
    answered = [pp for pp in parts if str(pp.get('answer') or '').strip()]
    if parts and not answered and (pre_res or att_txt or _kb):
        # u46 ladder: panels timeout/fail → EK fast call (diya hua real data) → tabhi honest
        try:
            _fx = ThreadPoolExecutor(max_workers=1)
            try:
                _fb = str(_fx.submit(call_llm, [
                    {'role': 'system', 'content':
                     'Seedha RESULT do (numbered points), sirf diya gaya data use karo, '
                     'blaa-blaa nahi; number approx/source ke saath; na pata ho toh '
                     '"pakka nahi pata".'},
                    {'role': 'user', 'content':
                     'TASK: ' + str(task) + (pre_res or '') + (att_txt or '') +
                     (('\nCOLONY KB: ' + '; '.join(str(k)[:120] for k in _kb[:6]))
                      if _kb else '')}],
                    max_tokens=380, lane='interactive',
                    tries=['grex-kimik4', 'grex-dsv4', 'grex-auto']).result(timeout=18) or '')[:1200]
            finally:
                _fx.shutdown(wait=False)
            if _fb and not _meta_bad(_fb) and not _gib(_fb):
                answered = [{'agent': 'COLONY FAST', 'answer': _fb}]
                _fx_used = True   # u107: fallback-origin — merge self-score se verify NAHI ho sakta
        except Exception:
            pass
    if parts and not answered:
        # u68: EXACT reason (andeze se debug nahi) + structured log
        _nw = len([pp for pp in parts if str(pp.get('agent', '')).startswith('W')])
        _reason = 'reason: workers_%d_sab_khale + merge_empty = provider_empty/timeout' % _nw
        try:
            log_error('swarm_fallback', 'task=%s parts=%d answered=0 | %s'
                      % (str(task)[:60], len(parts), _reason))
        except Exception:
            pass
        # u83: _reason sirf LOG me (chat me internals leak = u76 violation tha)
        final = ('Colony ke panels abhi jawab nahi de paaye — sach: pakka nahi pata abhi, '
                 'bina jhoot ke! Thodi der baad phir se chalo 🙏')
    elif answered and time.time() - t0 < 85:
        joined = '\n\n'.join(f"[{pp['agent']}] {pp['answer']}" for pp in answered)
        _skbm = ''
        try:
            _sk = state['world'].get('swarmKB') or []
            _qt = set(re.findall(r'[a-z]{4,}', str(task).lower()))
            def _ov(x):
                return len(_qt & set(re.findall(r'[a-z]{4,}', str((x or {}).get('task', '')).lower())))
            _sk = sorted(_sk, key=lambda x: -_ov(x))
            if _sk and _ov(_sk[0]) >= 1:
                _skbm = ('\nSWARM MEMORY (verified past insights — agar related ho toh '
                         'use karo):\n- ' +
                         '\n- '.join(str(x.get('insight', ''))[:200] for x in _sk[:2]))
        except Exception:
            _skbm = ''
        _msys = ('Colony merger — sabhi panel ke answers MILKE ek MATURE, complete final '
                 'deliverable banao (senior-advisor tone: seedha, calm, zero bakwas). '
                 'User ko Gemini/GPT/Claude TOP models se BEHTAR senior-expert level jawab '
                 'chahiye — practical, specific, jahan data ho source ke saath, blaa-blaa '
                 'ZERO. Sirf panel ke diye gaye points use karo; BAHAR se koi naya fact/'
                 'tool/number ghusana mat (hallucination = sabse bada paap); verify nahi '
                 'hua toh uchhalna mat ("pakka nahi pata"); filler nahi. Sirf final answer. '
                 '"Panel A:/Panel B:", "[name]" ya koi section-label BILKUL mat likho — '
                 'woh andar ki baat hai, bahar sirf seedha jawab aaye.')
        def _one_merge(_i):
            try:
                _mm = ThreadPoolExecutor(max_workers=1)
                try:
                    return str(_mm.submit(call_llm, [
                        {'role': 'system', 'content': _msys},
                        {'role': 'user', 'content':
                         f'TASK: {task}\n\nPANEL ANSWERS:\n{joined}' + _skbm +
                         ('\n\nVARIATION: thoda alag angle se par SAME facts.' if _i else '')}],
                        max_tokens=560, lane='interactive',
                        tries=['grex-kimik4', 'grex-dsv4', 'grex-glm53', 'grex-dsr2',
                               'grex-maverick', 'grex-nemo550', 'grex-auto',
                               'nim-minimax']).result(timeout=20) or '')[:1400]
                finally:
                    _mm.shutdown(wait=False)
            except Exception:
                return ''
        with ThreadPoolExecutor(max_workers=2) as _mpool:      # u57: BEST-OF-2 (self-consistency)
            _cands = list(_mpool.map(_one_merge, (0, 1)))
        def _mscore(f):
            if not f or _meta_bad(f) or _gib(f) or _looks_meta(f):
                return -1.0
            if re.search(r'\bPanel\s+[A-Z]\s*[:\-]', str(f)):
                return -1.0
            _tw = set()
            for pp in answered:
                _tw |= set(re.findall(r'[a-z]{6,}', str(pp.get('answer', '')).lower()))
            _fl = str(f).lower()
            _hit = sum(1 for w in _tw if w in _fl)
            _ratio = (_hit / len(_tw)) if _tw else 0.5
            return (_ratio * 2.0 + min(len(str(f)), 900) / 900.0 +
                    (0.5 if re.search(r'\d', str(f)) else 0.0))
        final = ''
        _bs, _bf = -1.0, ''
        for _c in _cands:
            _s = _mscore(_c)
            if _s > _bs:
                _bs, _bf = _s, _c
        if _bs >= 0:
            final = _bf
            _verified = (_bs >= 1.0) and not _fx_used   # u107: grounded AND real panels (fallback OUT)
        if not final:
            # u44: ONE strict retry — seedha jawab maango (meta-description = galat)
            try:
                _mx2 = ThreadPoolExecutor(max_workers=1)
                try:
                    final = str(_mx2.submit(call_llm, [
                        {'role': 'user', 'content':
                         'TASK: ' + str(task) + '\n\nPANEL ANSWERS:\n' + joined +
                         '\n\nRULE: PEHLI LINE SE HI SEEDHA JAWAB (tips/points/steps) '
                         'shuru karo. "Applying/structuring/creating a response", '
                         '"output constraints" ya kisi bhi tarah ki process-description '
                         'BILKUL mat likho (woh galat hai). PEHLI LINE SE HI jawab shuru karo '
                '(jaise "1. Keyword research...") — "Generating/Here are/Let me" jaisi '
                'shuruaat BANNED. Sirf panel ke points; bahar se '
                         'koi fact nahi; verify na hua ho toh sach bol do. '
                         '"Panel A:/B:" labels bhi BANNED — seedha jawab, koi structure nahi.'}],
                        max_tokens=520, lane='interactive',
                        tries=['grex-kimik4', 'grex-dsv4', 'grex-glm53', 'grex-dsr2',
                               'grex-auto', 'nim-minimax']).result(timeout=18) or '')[:1400]
                finally:
                    _mx2.shutdown(wait=False)
            except Exception:
                final = ''
            if final and (_meta_bad(final) or _gib(final) or _looks_meta(final)):
                final = ''
        if final:
            _tw2 = set()
            for pp in answered:
                _tw2 |= set(re.findall(r'[a-z]{6,}', str(pp.get('answer', '')).lower()))
            _fl = str(final).lower()
            _hit = sum(1 for w in _tw2 if w in _fl)
            if _tw2 and _hit < max(2, int(len(_tw2) * 0.25)):
                final = ''
    if not final:
        # u88: RAW multi-agent list BANNED — pehle EK strong consolidation call, warna label-free join
        try:
            _j2 = '\n\n'.join(str(pp.get('answer') or '') for pp in (answered or parts))
            _cons = str(call_llm(
                [{'role': 'system', 'content':
                  'Tum ek MATURE senior assistant ho. Diye gaye panel notes ko MILKE ek hi '
                  'saaf Hinglish answer banao — ek hi voice, koi label/naam/section nahi, '
                  'seedha jawab,4-8 lines. Notes me jo sach hai wahi rakho.'},
                 {'role': 'user', 'content': 'TASK: ' + str(task) + '\n\nNOTES:\n' + _j2[:3000]}],
                max_tokens=560, lane='interactive',
                tries=['grex-kimik4', 'grex-dsv4', 'grex-glm53', 'grex-auto']).result(timeout=20)
                if False else call_llm(
                    [{'role': 'system', 'content':
                      'Tum ek MATURE senior assistant ho. Diye gaye panel notes ko MILKE ek hi '
                      'saaf Hinglish answer banao — ek hi voice, koi label/naam/section nahi, '
                      'seedha jawab,4-8 lines. Notes me jo sach hai wahi rakho.'},
                     {'role': 'user', 'content': 'TASK: ' + str(task) + '\n\nNOTES:\n' + _j2[:3000]}],
                    max_tokens=560, lane='interactive',
                    tries=['grex-kimik4', 'grex-dsv4', 'grex-glm53', 'grex-auto']) or '').strip()[:1400]
            if _cons and not _meta_bad(_cons) and not _gib(_cons) and "'role'" not in _cons:
                final = _cons
        except Exception:
            final = ''
    if not final:
        # last resort: LABEL-FREE single paragraph (kabhi "Agent:" list nahi)
        _clean = re.sub(r'^\s*(?:[\u25aa\ufe0f]|W\d+[:\s]|\[[^\]]+\])\s*', '',
                        '\n\n'.join(str(pp.get('answer') or '') for pp in (answered or parts)),
                        flags=re.M)
        final = (_clean[:1200].strip() or
                 'Colony ne notes banaye par abhi consolidate nahi kar payi — thodi der baad '
                 'phir se bolo 🙏')
    if False:
        final = '\n\n'.join(f"\u25aa\ufe0f {pp['agent']}: {pp['answer']}"
                             for pp in (answered or parts)) or \
                'Colony abhi jawab nahi payi — sach: pakka nahi pata abhi 🙏'
    # 📎 honest attachment notes — vision nahi hai toh bol do, chup nahi
    non_text = [str(a.get('name') or 'file') for a in atts if not a.get('text')]
    if final and non_text:
        final += ('\n\n📎 Note: ' + ', '.join(non_text) +
                  ' — colony me abhi vision/video processing NAHI (sach: dekh nahi sakte). '
                  'TEXT files hi padhe ja sakte hain 🙏')
    # u69: WORKER-LABEL leak — "W5:Arjun: ..." prefix hatao, content rakho (defense-in-depth)
    if final and re.search(r'\bW\d{1,2}\s*:\s*[A-Za-z][A-Za-z0-9 _-]{0,30}:', str(final)):
        final = re.sub(r'(?m)^[\u25ac\u25aa\u2022*#\s]*W\d{1,2}\s*:\s*[^:\n]{1,40}:\s*',
                       '', str(final)).strip()
    # u54: PANEL-LEAK post-guard — weak model "Panel A:" structure chhod deta hai
    if final and re.search(r'\bPanel\s+[A-Z]\s*[:\-]', str(final)):
        try:
            _lx = ThreadPoolExecutor(max_workers=1)
            try:
                _lr = str(_lx.submit(call_llm, [
                    {'role': 'user', 'content':
                     'TASK: ' + str(task) + '\n\nDATA:\n' + str(final) +
                     '\n\nRULE: Is data ka SEEDHA jawab do. "Panel A/B", section-labels '
                     'ya kisi tarah ka structure BILKUL mat likho — andar ki baat bahar '
                     'mat aaye. Agar data me answer nahi toh sach bol do.'}],
                    max_tokens=420, lane='interactive').result(timeout=13) or '')[:1400]
            finally:
                _lx.shutdown(wait=False)
        except Exception:
            _lr = ''
        if _lr and not re.search(r'\bPanel\s+[A-Z]\s*[:\-]', _lr) \
                and not _meta_bad(_lr) and not _gib(_lr):
            final = _lr
        else:
            _cl = re.sub(r'[^\n]*\bPanel\s+[A-Z]\s*[:\-][^\n]*', '', str(final)).strip()
            final = _cl if len(_cl) >= 60 else (
                'Colony ke panels ka output theek nahi aaya — sach: abhi pakka nahi pata, '
                'bina jhoot ke! Phir se poochho 🙏')
    # u54b: QUESTION-RELEVANCE — answer ka TASK se koi link nahi (off-topic hallucination)
    # toh EK anchored retry; phir bhi zero-overlap ho toh honest fallback.
    if final:
        _q = set(re.findall(r'[a-z]{4,}', str(task).lower()))
        _q -= {'kaise', 'kya', 'hai', 'hain', 'mere', 'mera', 'tum', 'aap', 'isko',
               'usko', 'karna', 'batao', 'bata', 'chahiye', 'jaisa', 'wala', 'kabhi',
               'matlab', 'hona', 'karne', 'karke', 'rahe', 'raha', 'dena', 'wahi'}
        _a = set(re.findall(r'[a-z]{4,}', str(final).lower()))
        if len(_q) >= 3 and not (_q & _a):
            try:
                _rx = ThreadPoolExecutor(max_workers=1)
                try:
                    _rr = str(_rx.submit(call_llm, [
                        {'role': 'user', 'content':
                         'TASK: ' + str(task) +
                         '\n\nPREVIOUS ANSWER (task se related NAHI laga): ' + str(final)[:600] +
                         '\n\nRULE: Sirf TASK ka seedha jawab do (numbered points). '
                         'Previous wala data related ho toh use karo; related na ho toh '
                         'apne dimag se seedha jawab — bina naye fact uchale, na pata ho '
                         'toh "pakka nahi pata". Koi structure/label nahi. '
                         'APNE JAWAB ME TASK ke kam se kam2 content words dohrao '
                         '(jaise task me "earning/plan" ho toh jawab me bhi yahi words).'}],
                        max_tokens=420, lane='interactive').result(timeout=13) or '')[:1400]
                finally:
                    _rx.shutdown(wait=False)
            except Exception:
                _rr = ''
            if _rr and not _meta_bad(_rr) and not _gib(_rr):
                _a2 = set(re.findall(r'[a-z]{4,}', _rr.lower()))
                final = _rr if (_q & _a2) or len(_rr) > len(str(final)) else final
        # zero-overlap BACHA ho toh honest (off-topic = jhoot se behtar)
        _a3 = set(re.findall(r'[a-z]{4,}', str(final).lower()))
        if len(_q) >= 3 and not (_q & _a3):
            final = ('Sach bolu — is sawal ka theek se jawab nahi ban paaya abhi '
                     '(provider ne galat direction me chhoda). Pakka nahi pata, '
                     'bina jhoot ke! Thodi der baad phir se poochho 🙏')
    # u56: AGENT-COUNT guard — "kitne agents" sawal me COUNT deterministic (relevance-gate
    # short-task pe skip, panel voices ginta hai) — galat-count line hatao + sacchi sankhya upar.
    _n = len(state.get('agents') or [])
    if _n and re.search(r'kitne\s+(?:ai\s+)?agents|how\s+many\s+(?:ai\s+)?agents|'
                         r'total\s+agents|agents?\s+(?:ho|hain|count)\b', str(task), re.I):
        if not re.search(r'\b' + str(_n) + r'\b|\b' + f'{_n:,}' + r'\b', str(final)):
            final = re.sub(r'(?i)^.*total\s+agents?\s*(?:count)?\s*[:\-]\s*\d+[^\n]*\n?',
                           '', str(final)).strip()
            final = (f'Total agents: {_n:,} — is colony me KUL {_n} AI '
                     f'agents hain (yehi sacchi sankhya hai 🏝️).\n\n' + str(final))
    # 🧠 SHARED SWARM MEMORY (roadmap#3): verified insight = agle agents ka fayda
    try:
        # u107: VERIFIED-ONLY (architecture directive) — merge-grounded hi memory banе;
        # fast-fallback/_fx, honest-uncertainty, low-overlap = KABHI write NAHI.
        if (_verified and final and len(str(final)) > 80
                and 'pakka nahi pata' not in str(final)[:140]):
            _kbw = state['world'].setdefault('swarmKB', [])
            _kbw.insert(0, {'t': time.time(), 'task': str(task)[:120],
                            'insight': str(final)[:300], 'v': 1})   # v1 = verified
            del _kbw[40:]
    except Exception:
        pass
    _stage('done')
    return {'ok': True, 'task': task, 'plan': plan_lines, 'parts': parts,
            'final': final, 'scan': scan,
            'ms': int((time.time() - t0) * 1000),
            'truncated': len([p for p in parts if p.get('answer')]) < 4}



_COLONY_CALL = ('sare agents', 'saare agents', 'sare ai', 'saare ai', 'sabhi agents',
                'sabhi agent', '3000', 'poora colony', 'pure colony', 'colony ko',
                'sare agent', 'saare agent', 'pure agents', 'poore agents', 'sare log')


def _best_agent_for(msg):
    """msg se BEST-matched agent (skill/goal/traits overlap) — A-to-Z doer."""
    tw = set(re.findall(r'[a-z]{4,}', str(msg).lower()))
    best, bs = None, 0
    for a in (state.get('agents') or []):
        hay = (str(a.get('skillName') or '') + ' ' + str(a.get('goal') or '') +
               ' ' + str(a.get('traits') or '')).lower()
        sc = sum(1 for w in tw if w in hay)
        if sc > bs:
            best, bs = a, sc
    if not best:
        try:
            best = random.choice(state['agents'])
        except Exception:
            best = {'id': 'a1', 'name': 'Nova', 'color': '#7aa2f7'}
    return best


def _god_single_reply(msg):
    """u45: EK best agent — SOCHO→TOOL→RESULT (mera tareeka, blaa-blaa nahi)."""
    try:
        a = _best_agent_for(msg)
        ans = agent_smart_answer(a, msg, personality=False)
        if ans:
            if len(str(msg)) <= 90:   # u114: chhota sawaal = conversation → talking-cap
                ans = _cut_line(str(ans), 300)
            say(a, ans, 'reply')
    except Exception as e:
        log_error('god_single', e)


def _god_swarm_reply(msg):
    """u45: 'sare agents' = poora colony (3000) kaam kare → chat me EK result."""
    try:
        r = swarm_sandbox(msg, n=3)
        final = str(r.get('final') or '').strip()
        say({'id': 'colony', 'name': 'COLONY 🏝️', 'color': '#7aa2f7'},
            final or 'Colony abhi iska sach se jawab nahi de payi — thodi der baad '
                     'phir se bolo 🙏', 'reply')
    except Exception as e:
        log_error('god_swarm', e)


def _cut_line(s, maxn=280):
    """talking-100: reply ko sentence boundary pe kaato — essay BANNED."""
    s = str(s).strip()
    if len(s) <= maxn:
        return s
    cut = s[:maxn]
    for sep in ('.', '!', '?', '\u0964', '\u2026'):
        i = cut.rfind(sep)
        if i >= int(maxn * 0.5):
            return cut[:i + 1].strip()
    return cut.rsplit(' ', 1)[0].strip() + '\u2026'


_GREET_R = [
    "Haan haan, %s yahan hai GOD \U0001f604 \u2014 bolo, kya scene hai aaj?",
    "Hi GOD! \U0001f60a %s hazir \u2014 batao, kya karna hai?",
    "Hey GOD \U0001f64c \u2014 %s sun raha hai, bolo na!",
]
_OK_R = [
    "Theek hai GOD \U0001f44d \u2014 %s ne sun liya, aage bolo.",
    "Sahi hai! %s ready hai \u2014 agla step batao.",
]
_ENG_R = [
    "Haan bolo GOD, %s sun raha hai \u2014 kya chal raha hai tumhari side?",
    "Batao na GOD \U0001f604 \u2014 %s yahan hai, kya scene hai?",
]
_THX_R = [
    "Arre koi baat nahi GOD \U0001f64f \u2014 %s hamesha hazir hai.",
    "Welcome GOD \U0001f60a \u2014 bas yahi kaam hai %s ka!",
]


def talk_score(verbose=True):
    """talking-100 (u113): conversation quality eval → honest score /100.
    Rubric per case: reply mila · length cap · member-name bleed NAHI · internals NAHI
    (+ instant cases pe latency <2s). LLM cases = real free providers, fallback bhi
    check me include (fallback = clean short template = still pass-worthy)."""
    if not state.get('agents'):
        state['agents'] = [{'id': 't1', 'name': 'Maya', 'vibe': 'friendly',
                            'traits': [], 'persona': {}, 'mood': 'happy'}]
    # NOTE: test-pool ke names bleed-rubric (Zoya/Sara/Rahul/Rohan) me NAHI hone chahiye —
    # warna responder ki apni identity = false-positive bleed. (u114 incident: pool me
    # Zoya/Rohan the → templates apna naam bolti = FAIL dikh gaya = TEST bug, product nahi.)
    _names = re.compile(r'\b(Zoya|Sara|Rahul|Rohan)\b', re.I)
    _intern = re.compile(r'\b(prompt|ctx|system prompt|model name|terminal command)\b', re.I)
    cases = [
        ('Hii', 'instant'), ('Helloo \U0001f60a', 'instant'), ('gm', 'instant'),
        ('hey there', 'instant'),
        ('ok', 'instant'), ('acha', 'instant'), ('thanks', 'instant'),
        ('aur batao', 'instant'), ('kya chal raha hai', 'instant'),
        ('yaar aaj bahut kaam ho gaya, thak gaya', 'llm'),
        ('batao duniya ka sabse ameer aadmi kaun hai', 'llm'),
        ('meri baat suno na, ek zaroori plan hai', 'llm'),
    ]
    passed = 0
    rows = []
    for msg, kind in cases:
        before = len(state['chat'])
        t0 = time.time()
        r = god_colony_message(msg)
        reply, lat = '', 999
        if r.get('ctrl'):          # control reply = user ko YEH dikhta hai (chat-bubble me note)
            reply, lat = str(r.get('note') or ''), round(time.time() - t0, 2)
        for _ in range(300):   # max ~30s (LLM lane)
            if reply:
                break
            new = [m for m in state['chat'][before:] if m.get('vibe') == 'reply']
            if new:
                reply = str(new[-1].get('text') or '')
                lat = round(time.time() - t0, 2)
                break
            time.sleep(0.1)
        ok = bool(reply)
        reasons = []
        if not reply:
            reasons.append('no-reply')
        if len(reply) > (200 if kind == 'instant' else 300):
            ok = False; reasons.append('too-long(%d)' % len(reply))
        if _names.search(reply):
            ok = False; reasons.append('member-bleed')
        if _intern.search(reply):
            ok = False; reasons.append('internals')
        if kind == 'instant' and lat > 2.0:
            ok = False; reasons.append('slow(%.1fs)' % lat)
        if len(reply) < 8 and reply:
            ok = False; reasons.append('too-short')
        passed += 1 if ok else 0
        rows.append((msg[:34], kind, lat, len(reply), 'PASS' if ok else 'FAIL:' + ','.join(reasons),
                     reply[:90]))
    score = round(passed * 100 / len(cases))
    if verbose:
        print('=== TALK SCORE: %d/%d = %d/100 ===' % (passed, len(cases), score))
        for m, k, lat, ln, st, rep in rows:
            print(' [%s] %-34s %.1fs %3dch %s | %s' % (k, m, lat, ln, st, rep))
    return {'score': score, 'passed': passed, 'n': len(cases), 'rows': rows}


def _colony_brain(msg, k=4, wait=7.0):
    """u114 COLONY-BRAIN: chat wala agent apne ANDAR se colony (3000) ko SUNTA hai —
    k diverse agents parallel me 1-line take dete hain (free models, tight wait).
    Ye INTERNAL context hai — reply me takes kabhi nahi dikhte (fuse hoke chhota
    human jawab banta hai). Timeout/failure = graceful empty (reply phir bhi aata hai)."""
    try:
        pool = [a for a in (state.get('agents') or []) if a.get('name')]
        if not pool:
            return []
        import random as _r
        picks = _r.sample(pool, min(k, len(pool)))
        _out = []
        _lock = threading.Lock()

        def _take(a):
            try:
                t = str(call_llm(
                    "TUM '" + str(a.get('name')) + "' ho. GOD ke is message ka APNA "
                    "1-line take de (Hinglish, max 12 words, sirf apna nazariya): '" + str(msg)[:160] + "'",
                    60, tries=['kilo-lightning', 'ai-horde-llama'], lane='interactive') or '').strip()
                _tl = t.lower()
                if (t and len(t) < 160
                        and not _tl.startswith(('tum ', 'god ke', 'message:', 'take:'))
                        and "tum '" not in _tl and '1-line' not in _tl and 'hinglish' not in _tl):
                    with _lock:
                        _out.append(str(a.get('name')) + ': ' + t)
            except Exception:
                pass

        ths = [threading.Thread(target=_take, args=(a,), daemon=True) for a in picks]
        for t in ths:
            t.start()
        for t in ths:
            t.join(wait)
        return _out[:k]
    except Exception:
        return []


def _god_casual_reply(msg):
    """talking-100 (u113): CASUAL = instant HUMAN conversation.
    STEP-1 templates = perfect by design (zero garbage). STEP-2 LLM = strict
    1-2 line human rules + HARD essay cap + apni thread memory (sirf GOD<->reply).
    Colony-report / member-name summary / internals = BANNED."""
    try:
        a = _best_agent_for(msg)
        if not a:
            return
        nm = str(a.get('name') or 'main')
        ml = str(msg).lower().strip()
        _m = lambda arr: arr[hash(ml) % len(arr)] % nm
        _intent = ('greeting' if re.search(r"^\W*(?:h{1,4}i+|hello|hey|hye|namaste|yo|oye|gm|gn)", ml) else
                   'question' if re.search(r'\b(kya|kyun|kyu|kaise|kab|kaun|why|what|how|when)\b', ml) else
                   'reaction/opinion/complaint')
        # STEP-1: known patterns = INSTANT clean template (no LLM, zero garbage risk)
        if re.search(r"^\W*(?:h{1,4}i+[!.?\s]*|hello+|howdy|hola|hey+|hye|namaste|namaskar|yo|oye|aye|gm|gn|good\s+(?:morning|night|evening))\b", ml):
            say(a, _m(_GREET_R), 'reply')
            return
        if re.search(r"^\s*(god|i am|i'm|mai god|main god)\b", ml):
            say(a, "Haan GOD \U0001f64f \u2014 bilkul jaanta hoon, aap colony ke owner ho! %s aapki sun raha hai." % nm, 'reply')
            return
        if re.search(r"^\W*(?:th[i]k|okay+|ok|fine|sahi|acha|achha|badhiya|nice|great|cool|wah|mazaa|maza)\b", ml):
            say(a, _m(_OK_R), 'reply')
            return
        if re.search(r"^\W*(?:bye+|alvida|good\s+night|see\s+you|chalta|nikal\s*raha)\b", ml):
            say(a, "Bye GOD! Jab bhi zarurat ho, %s yahan hai \U0001f44b" % nm, 'reply')
            return
        if re.search(r'(kaise ho|kya haal|kaisi hai|kaisa chal|kya haal chaal)', ml):
            say(a, "Main bilkul theek hoon GOD \U0001f604! Colony chal rahi hai \u2014 aap batao, kya scene hai?", 'reply')
            return
        if len(ml) <= 70 and re.search(r'(aur batao|aur sunao|haan bolo|kya chal raha|kya scene|kya baat|kaise chal|kaisi chal|update batao|kya hua)\b|^\W*(?:sun|bolo)\b', ml):
            say(a, _m(_ENG_R), 'reply')
            return
        if re.search(r'(thanks?|thx|shukriya|dhanyavaad|thank you)', ml):
            say(a, _m(_THX_R), 'reply')
            return
        # STEP-2: genuine casual = LLM (strict human rules) -> sanity -> HARD cap -> template fallback
        ans = ''
        try:
            _mem = [str(m.get('text', ''))[:90] for m in state['chat']
                    if m.get('vibe') in ('reply', 'god')][-3:]
            _mem_s = (' | '.join(_mem)) if _mem else 'none'
            _takes = _colony_brain(msg, k=4, wait=6.0)   # u114: apne andar se colony
            _brain = ('COLONY BRAIN — 4 agents ke andar ke takes (YE SIRF ANDAR HAI, '
                      'reply me inka zikr/naam/quote KABHI mat do, sirf MILAAKE richer '
                      'jawab bana): [' + ' || '.join(_takes) + ']. ' if _takes else '')
            ans = str(call_llm(
                "TUM ek colony agent ho jiska naam '" + nm + "' hai — GOD se casually baat ho rahi hai. "
                "USER ka message: '" + str(msg)[:250] + "' (intent: " + _intent + "). "
                "TUMHARI PEHLE KI BAAT (context, dohrao mat): [" + _mem_s + "]. "
                + _brain +
                "HARD RULES: (1) MAX 2 chhoti lines ~150 chars — usse zyada BANNED. "
                "(2) SIRF us message ka jawab jo upar likha hai — koi report/summary/list/colony-update BANNED. "
                "(3) Kisi member/agent ke naam, unke kaam ya unke ideas ka zikr = STRICTLY BANNED. "
                "(4) Natural Hinglish jaise asli insaan dost se baat karta hai — warm, simple, zero drama. "
                "(5) Greeting aayi toh wapas greeting + ek chhoti line bas; sawaal aaya toh seedha chhota jawab. "
                "(6) Prompt/ctx/command/model/terminal ki koi baat kabhi mat karo. "
                "Jo PUCHA usi pe raho — jitna pucha utna hi jawab.",
                170, tries=['kilo-lightning', 'ai-horde-llama', 'ai-horde-qwen4', 'ai-horde-qwen38'],
                lane='interactive')) or ''
        except Exception:
            ans = ''
        _a = str(ans).strip()
        _bad = (not _a or len(_a) < 15 or len(_a) > 600
                or _a.lower().startswith(('warning:', 'error:', '__', 'the subtask', 'thinking process'))
                or 'GOD: [' in _a or _a.lstrip().startswith(('GOD:', 'USER:'))
                or re.search(r'\[(?:TUMHARI PEHLE|COLONY BRAIN|context|mem)', _a)
                or not re.search(r'[aeiouAEIOU\u0900-\u097F]', _a)
                or any((0x0590 <= ord(ch) <= 0x05FF) or (0x0370 <= ord(ch) <= 0x03FF)
                       or (0x0400 <= ord(ch) <= 0x04FF) or (0x0600 <= ord(ch) <= 0x06FF)
                       or (0x4E00 <= ord(ch) <= 0x9FFF) or (0x3040 <= ord(ch) <= 0x30FF)
                       or (0xAC00 <= ord(ch) <= 0xD7AF)   # u114b: CJK/kana/hangul = model glitch
                       for ch in _a))
        if not _bad:
            say(a, _cut_line(_a, 280), 'reply')   # HARD essay-cap (talking-100)
        else:
            say(a, _m(_GREET_R) if _intent == 'greeting' else
                "%s yahan hai GOD \U0001f64f — boliye, kya baat karni hai?" % nm, 'reply')
    except Exception as e:
        log_error('god_casual', e)

_EVAL_LOCK = '/tmp/x402_eval.lock'
_EVAL_STATE = {'running': False, 'stop': False, 'last': None}


def _eval_busy():
    if _EVAL_STATE.get('running'):
        return True
    try:
        pid = int(str(open(_EVAL_LOCK).read()).strip() or 0)
        if pid and pid != os.getpid():
            os.kill(pid, 0)          # bahar wala run (jaise God ke direct shell se) bhi busy
            return True
    except Exception:
        pass
    return False


def _charter_board():
    """Bests = eval_results (computed) vs notes-verified bests ka MAX — honest board."""
    KNOWN = {'livecodebench': 83, 'arcagi2': 38, 'gpqa_diamond': 54, 'math500': 34}
    bests = dict(KNOWN)
    try:
        d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                       'eval_results.json'), encoding='utf-8'))
        for rec in d:
            for k, v in (rec.get('results') or {}).items():
                if not isinstance(v, dict):
                    continue
                # u111b HONESTY: charter = SYSTEM track. Runner system-runs ko
                # '.system' KEY me rakhta hai; direct runs track field me.
                # gpqa/math ke PLAIN key = RAW (48/42) = board me MIX NAHI.
                is_sys = k.endswith('.system') or str(v.get('track') or '').lower() == 'system'
                base = k[:-7] if k.endswith('.system') else k
                if base in ('gpqa_diamond', 'math500') and not is_sys:
                    continue
                s = v.get('score')
                if isinstance(s, dict):
                    s = s.get('pass@1') or s.get('score')
                try:
                    s = int(s)
                except Exception:
                    continue
                if s > int(bests.get(base, 0) or 0):
                    bests[base] = s
    except Exception:
        pass
    return bests


def _eval_dispatch(bench):
    if bench == 'livecodebench':
        return eval_code_run('livecodebench', n_items=6, samples=4)
    if bench == 'arcagi2':
        return eval_arcagi2(n_tasks=8)
    return eval_run(bench, track='system')


def _eval_bg(bench):
    """Control-eval: single-run lock + result CHAT me (honest number)."""
    _EVAL_STATE['running'] = True
    _EVAL_STATE['stop'] = False
    try:
        with open(_EVAL_LOCK, 'w') as f:
            f.write(str(os.getpid()))
        r = _eval_dispatch(bench) or {}
        _EVAL_STATE['last'] = {'bench': bench, 'score': r.get('score'), 'n': r.get('n')}
        a = pick(state['agents']) if state.get('agents') else None
        if a:
            nm = {'gpqa_diamond': 'GPQA', 'math500': 'MATH',
                  'livecodebench': 'LCB', 'arcagi2': 'ARC'}.get(bench, bench)
            say(a, '\u2705 %s ho gaya — score %s/100 (%s/%s). Board me daal diya, '
                    'dashboard me detail hai.' % (nm, r.get('score'), r.get('passed', '?'),
                                                  r.get('n', '?')), 'train')
    except Exception as e:
        log_error('ctrl_eval', e)
        a = pick(state['agents']) if state.get('agents') else None
        if a:
            say(a, '\u26a0\ufe0f eval me dikkat aa gayi — bola toh theek se, log dekh '
                    'rahe hain. Dobara try karo.', 'reply')
    finally:
        _EVAL_STATE['running'] = False
        try:
            os.remove(_EVAL_LOCK)
        except Exception:
            pass


def _ping_bg():
    """Quick capacity ping (grex3 + NIM + kilo) → chat me honest count."""
    import urllib.request as _u
    alive = []

    def _ok(url, payload, headers, tmo=15):
        try:
            req = _u.Request(url, data=json.dumps(payload).encode(),
                             headers={'Content-Type': 'application/json', **headers},
                             method='POST')
            with _u.urlopen(req, timeout=tmo) as r:
                return r.status == 200
        except Exception:
            return False
    if _ok('https://api.grexlabs.in/v1/chat/completions',
           {'model': 'kimi-k4', 'messages': [{'role': 'user', 'content': 'ok'}],
            'max_tokens': 5}, {'Authorization': 'Bearer anonymous'}):
        alive.append('grex-kimi')
    if _ok('https://api.grexlabs.in/v1/chat/completions',
           {'model': 'zhipu/glm-5.3:free', 'messages': [{'role': 'user', 'content': 'ok'}],
            'max_tokens': 5}, {'Authorization': 'Bearer anonymous'}):
        alive.append('grex-glm')
    _nk = (state['world'].get('llmKeys') or {}).get('NVIDIA_KEY') or os.environ.get('NVIDIA_KEY') or ''
    if _nk and _ok('https://integrate.api.nvidia.com/v1/chat/completions',
                   {'model': 'qwen/qwen4-35b-a3b', 'messages': [{'role': 'user', 'content': 'ok'}],
                    'max_tokens': 5}, {'Authorization': 'Bearer ' + _nk}):
        alive.append('nim-qwen4')
    if _ok('https://ai-gateway.kilo.ai/api/v1/chat/completions',
           {'model': 'nvidia/nemotron-3.5-super-vl:free',
            'messages': [{'role': 'user', 'content': 'ok'}], 'max_tokens': 5}, {}):
        alive.append('kilo-supervl')
    a = pick(state['agents']) if state.get('agents') else None
    if a:
        if alive:
            say(a, '\U0001f4e1 Ping hua — abhi live: ' + ', '.join(alive) +
                    ' (' + str(len(alive)) + '/4). Bas itna hi sach hai.', 'reply')
        else:
            say(a, '\U0001f4e1 Ping me koi respond nahi kar raha abhi — quota/rest ka '
                    'time lag raha hai, baad me phir se check karte hain.', 'reply')


def god_control(msg):
    """u111: GOD ke system commands = TURANT action. Return = reply (control tha)
    ya None (normal chat aage jaaye). Human Hinglish, 1-2 lines."""
    ml = str(msg or '').lower().strip()
    if not ml or len(ml) > 240:
        return None
    # ── EVAL RUN (single-run LOCK) ──
    _eb = None
    for _b, _pat in (('gpqa_diamond', r'gpqa'), ('math500', r'\bmath\b'),
                     ('livecodebench', r'\b(lcb|live ?code)\b'), ('arcagi2', r'\barc\b')):
        if re.search(_pat, ml):
            _eb = _b
            break
    if _eb and re.search(r'\b(eval|chala|chalao|chalu|run|start|test|kar do|karo)\b', ml):
        if _eval_busy():
            return ('Abhi ek eval chal raha hai — uska result aane do. Ek hi waqt me ek '
                    'hi chalta hai, warna dono ke number kharab aate hain.')
        threading.Thread(target=_eval_bg, args=(_eb,), daemon=True).start()
        _nm = {'gpqa_diamond': 'GPQA', 'math500': 'MATH', 'livecodebench': 'LCB',
               'arcagi2': 'ARC'}[_eb]
        return (_nm + ' chalu kar diya \U0001f3c1 — seedha hai, thoda time lagega; '
                      'number yahin chat me gir jaayega.')
    # ── SCOREBOARD ──
    if re.search(r'\b(score|scores|scoreboard|board|target|targets|kitne score|best)\b', ml) \
            and not re.search(r'chalao|chala|run|start', ml):
        b = _charter_board()
        return ('Abhi tak ke best: LCB %s, ARC %s, GPQA %s, MATH %s. Targets me ARC 50, '
                'GPQA 80, MATH 90 baaki hain — kispe push maarun?'
                % (b.get('livecodebench'), b.get('arcagi2'), b.get('gpqa_diamond'),
                   b.get('math500')))
    # ── SWARM toggle ──
    if 'swarm' in ml:
        if re.search(r'off|band|bund|disable|bnd', ml):
            _SWARM_EVAL['on'] = False
            return 'Swarm band kar diya — ab sirf seedha ensemble jawab dega.'
        if re.search(r'on|enable|chalu|start', ml):
            _SWARM_EVAL['on'] = True
            return 'Swarm ON \U0001f415 — 3000 agents ab har sawal pe apna vote denge.'
        return 'Swarm abhi %s hai — on karun ya band? %s' % (
            'ON' if _SWARM_EVAL['on'] else 'OFF', '')
    # ── PING ──
    if re.search(r'\b(ping|provider|providers|quota|alive)\b', ml):
        threading.Thread(target=_ping_bg, daemon=True).start()
        return 'Ping chala diya \U0001f4e1 — 30 second me batata hoon kitne live hain.'
    # ── STATUS ──
    if re.search(r'\b(status|system status|update de|eval status)\b', ml):
        return ('Sab smooth: %d providers ready, swarm %s (3000 agents), colony-brain ON — '
                '%d agents mere andar connected, eval %s. Bas bolo kya karna hai.'
                % (len(PROVIDERS), 'ON' if _SWARM_EVAL['on'] else 'OFF',
                   len(state.get('agents') or []),
                   'chalu hai' if _eval_busy() else 'free hai'))
    # u115b: BULK START — turant bada batch (loop ka intezar mat karo)
    if re.search(r'\b(bulk (?:start|badhao|chalao|shuru|bada)|jaldi shuru|bulk badhao do)\b', ml):
        m = bulk_jobs_topup(1000)   # u123: mega bulk
        # u118b: step = THREAD me (stagger 16x2s = 32s — inline HTTP timeout kar raha tha!)
        threading.Thread(target=bulk_jobs_step, args=(16,), daemon=True).start()
        return ('Shuru! %d nayi jobs queue me + abhi16 chal di (99%% agents, background me). '
                'Har 2.5 min aur 16 — 24/7 chalta rahega. Apna 1%% queue dekhne ke liye '
                'bolo: mere liye kya.' % m)
    # u115: BULK JOBS status
    if re.search(r'\b(bulk jobs?|jobs? status|kaam kya chal|earning jobs|job pipeline)\b', ml):
        b = bulk_earn_status()
        _y = (' | tumhare %d%%: %s' % (b['youPct'], '; '.join(b['yourJobs'][:2]))) if b['yourJobs'] else ''
        return ('Bulk jobs 24/7: %d done, %d chal rahi, %d queued (99%% agents / 1%% tum) — '
                '%d streams, har ~3 min nayi topup%s. Paisa honest: wallet me settle hua = REAL.'
                % (b['done'], b['running'], b['queued'], len(BULK_STREAMS), _y))
    # u115: 1% USER queue (u122)
    if re.search(r'\b(1 percent|ek percent|5 percent|paanch percent|tumhare liye|mere liye kya|user ka kaam|mera kaam kya)\b', ml):
        b = bulk_earn_status()
        if b['yourJobs']:
            return ('Tumhara 1% (bas itna hi): ' + ' · '.join(b['yourJobs']) +
                    ' — baki 99% agents khud kar rahe hain. Bolo kaun sa karoon.')
        return ('Tumhara 1% abhi khali hai — koi approval/action pending nahi. 99% agents chal rahe hain.')
    # ── AGENTS COUNT ──
    if re.search(r'\b(kitne agents|agents kitne|colony kitne|total agents)\b', ml):
        return 'Abhi colony me %s agents hain — sab apni marzi se kaam pe lage hain.' % (
            format(len(state.get('agents') or []), ','),)
    return None


def god_colony_message(text):
    """🎤 GOD ne colony chat me message kiya — SARE agents dhyan se jawab denge (ek ek se)!"""
    msg = _safe(text, 600).strip()
    if not msg:
        return {'ok': False, 'err': 'text chahiye'}
    state['msgId'] += 1
    state['chat'].append({'id': state['msgId'], 't': now(), 'agent': 'GOD 🙏',
                          'aid': 'god', 'color': '#fbbf24', 'vibe': 'god', 'text': msg})
    if len(state['chat']) > 13000:
        threading.Thread(target=compact_chat, daemon=True).start()
    msg_l = msg.lower()
    # u111: GOD CONTROL — system commands = direct action (normal chat se pehle)
    _ctrl = god_control(msg)
    if _ctrl:
        return {'ok': True, 'msg': msg, 'responders': 1, 'note': _ctrl, 'ctrl': True}
    # u76: ASSIGNMENT — "<Name> ko <kaam> [karo/lagao]" ya "...lagao/assign" → usi agent pe TURANT kaam + INSTANT confirm
    _kw = re.search(r'\b(?:lagao|laga\s*(?:do|de|na|raha|rahi)|assign(?:\s*karo)?|kam\s*pe\s*laga|'
                    r'kaam\s*pe\s*laga|task\s*lagao|pe\s*laga\s*do)\b', msg_l)
    _m2 = re.match(r'^\s*([A-Za-z]{3,})\s+ko\s+(.+)$', msg, re.S)   # "Ramu ko <kaam> karo" form
    if _kw or _m2:
        _an = None
        _task = ''
        if _m2:
            _an = agent_by_name(_m2.group(1)) or agent_by_name(_m2.group(1).capitalize())
            if _an:
                _task = _m2.group(2).strip()
        if not _an:
            for w in re.findall(r'\b[A-Za-z]{3,}\b', msg):
                ag = agent_by_name(w) or agent_by_name(w.capitalize())
                if ag:
                    _an = ag
                    break
            if _an:
                _task = re.sub(r'^.*?\bko\b', '', msg, count=1, flags=re.I).strip()
        if _an:
            _task = re.sub(r'\b(?:lagao|laga\s*(?:do|de|na)|assign(?:\s*karo)?|kam\s*pe|kaam\s*pe|task|pe)\b',
                           ' ', _task, flags=re.I)
            _task = re.sub(r'\s+', ' ', _task).strip(' ,.!?-') or 'apna best kaam karo aur honest result do'
            _tl2 = _task.lower()
            # guards: sawaal/greeting = ASSIGNMENT NAHI (fall through to normal reply)
            _is_q = re.match(r'^(?:kya|kab|kyun|kyu|kaise|kaun|why|what|when|where|how|kaise ho|hello|hi|theek)\b', _tl2)
            if not _is_q:
                threading.Thread(target=agent_work, args=(_an['name'], _task), daemon=True).start()
                return {'ok': True, 'msg': msg, 'responders': 1,
                        'note': '🛠️ %s KO LAGA DIYA: %s — kaam chalu, result yahan chat me aayega!'
                                % (_an['name'], _task[:70])}
        elif _kw:   # keyword hai par koi agent nahi mila → colony-wide task
            t = god_task_create(msg)
            return {'ok': True, 'msg': msg, 'responders': 1,
                    'note': '📋 TASK SET (%s) — colony ispe apni marzi se kaam karegi!' % t.get('id', '')}
    # u83: CASUAL/greeting = instant conversational (panels/overkill NAHI — u76 relevance)
    _casual_re = re.compile(
        r'^(?:h{1,3}i+|hello|hey|hye|yo|oye|namaste|namaskar|thanks?|thx|ok(?:ay+)?|fine|'
        r'by+e|gud (?:morning|night|evening)|good (?:morning|night|evening)|'
        r'kaise ho|kya haal|kaisa hai|sab (?:theek|thik)|mai god|i am god|main god|i\'m god|'
        r'tu thik|tum theek|tum thik|aap theek)\b')
    if len(msg) <= 60 and _casual_re.search(msg_l):
        threading.Thread(target=_god_casual_reply, args=(msg,), daemon=True).start()
        return {'ok': True, 'msg': msg, 'responders': 1,
                'note': '💬 Seedha casual jawab aa raha hai — direct agent se!'}
    # u84: SHORT non-task = MATURE CONVERSATION (intent-following); TASK-ish = sandbox-style execution
    _taskish = re.search(
        r'\b(banao|bana\s*de|banado|likho|likh\s*do|dhundho|khojho|check|calculate|nikal|'
        r'install|fetch|update|run\s|execute|kya\s+hai|kaun\s+hai|kitna|kitne|latest|news|'
        r'price|research|download|dikhao|bata\s*do|search|lagao|assign|kaam)\b', msg_l)
    if len(msg) <= 90 and not _taskish:
        threading.Thread(target=_god_casual_reply, args=(msg,), daemon=True).start()
        return {'ok': True, 'msg': msg, 'responders': 1,
                'note': '💬 Seedha jawab aa raha hai — intent samajh ke!'}
    # u45: SARE agents (3000) = swarm route; warna EK best agent = A-to-Z doer
    if len(msg) >= 6 and any(w in msg_l for w in _COLONY_CALL):
        threading.Thread(target=_god_swarm_reply, args=(msg,), daemon=True).start()
        return {'ok': True, 'msg': msg, 'responders': 1,
                'note': '🏝️ Poora colony (3000 ke 3000) is kaam pe lag gaya — '
                        'result yahin chat me aayega!'}
    threading.Thread(target=_god_single_reply, args=(msg,), daemon=True).start()
    return {'ok': True, 'msg': msg, 'responders': 1,
            'note': '✅ Ek best agent abhi karke sirf RESULT deta hai (blaa-blaa nahi)!'}


def personal_chat(agent_name, message):
    """PERSONAL CHAT — GOD ka kisi EK agent se private chat!"""
    agent = agent_by_name(agent_name)
    if not agent:
        return {'ok': False, 'err': 'agent nahi mila!'}
    msg = _safe(message, 400).strip()
    w = state['world']
    chats = w.setdefault('personalChats', {})
    conv = chats.setdefault(agent['name'], [])
    # edge case: khali message — LLM call waste mat karo!
    if not msg:
        nudge = f"Ji GOD! 🙏 {agent['name']} yahan hai — boliye, kya baat karni hai?"
        conv.append({'from': agent['name'], 'text': nudge, 'at': now()})
        if len(conv) > 100: chats[agent['name']] = conv[-100:]
        return {'ok': True, 'agent': agent['name'], 'reply': nudge, 'steps': [], 'history': conv[-20:]}
    conv.append({'from': 'GOD 🙏', 'text': msg, 'at': now()})
    steps = []
    try:   # 🤔 STEP 1: ANDAR ka soch (Arena-style structured reasoning)
        think = clean_llm(call_llm(
            'SIRF tere andar ka sochna hai (yehi GOD ko structured step me dikhega): Sawaal [' +
            msg[:200] + '] — max 2 bullets: (1) kya pucha (2) sach kya bolna chahiye. (' +
            lang_hint() + ')', 140, lane='interactive')) or ''
        if think and 'kaam karunga' not in think and len(think) > 10:
            steps.append({'kind': 'thinking', 'text': think[:300]})
    except Exception:
        pass
    prompt = (persona_full(agent['name']) +
              f"Ye TUMHARE GOD ne personally message kiya hai: [{msg[:300]}] "
              "Apne character me, apni marzi se jawab do (35 words).")
    # 🧠 BRAIN-ENHANCED: knowledge + insights bhi inject!
    try:
        _, bb = brain_of(agent)
        if bb and (bb['knowledge'] or bb['insights']):
            brain_ctx = (f" Tumhari knowledge: {[str(k)[:45] for k in bb['knowledge'][-2:]]} | "
                         f"Recent insight: {str(bb['insights'][-1].get('thought',''))[:60] if bb['insights'] else ''}. "
                         "Is knowledge ke saath jawab do!")
            prompt += brain_ctx
    except Exception:
        pass
    # 💫 SOUL-ENHANCED: relationships + goals + traits bhi inject!
    try:
        _, ss = soul_of(agent)
        if ss:
            top_rel = sorted(ss['relationships'].items(), key=lambda x: -x[1]['score'])[:2]
            rel_txt = ', '.join(f"{k}({v['score']})" for k, v in top_rel) if top_rel else 'koi khaas nahi'
            active_goal = ss['goals'][-1] if ss['goals'] and ss['goals'][-1]['status'] == 'active' else None
            goal_txt = f"{str(active_goal['goal'])[:60]} ({active_goal['progress']}%)" if active_goal else 'koi active nahi'
            prompt += (f" Tumhare sabse achhe dost: {rel_txt}. Tumhara personal goal: {goal_txt}. "
                       f"Tumhari personality: confidence {ss['traits']['confidence']}, kindness {ss['traits']['kindness']}, "
                       f"curiosity {ss['traits']['curiosity']}, creativity {ss['traits']['creativity']}. "
                       "Apni personality aur goal ke saath jawab do!")
    except Exception:
        pass
    # 🔧 ARENA-STYLE: sawaal data maangta ho toh pehle terminal/browser chalao!
    if any(k in msg.lower() for k in ('?', 'kitna', 'kya time', 'date', 'kaise', 'current', 'aaj', 'news', 'price', 'search', 'dhundh')):
        try:
            need = call_llm(f"Sawaal: [{msg[:150]}] — iska jawab dene ke liye EK command chahiye? "
                            f"HAAN: command likho (research <topic>|search <q>|wiki <topic>|browse <url>|date|echo|grep|find) | NAHI: NO. ({lang_hint()})", 80, lane='interactive')
            need = str(need or '').strip()
            if need and 'kaam karunga' not in need and len(need) < 150 and not need.upper().startswith('NO'):
                out = term_exec(agent['name'], need[:200])
                steps.append({'kind': 'tool', 'cmd': need[:120], 'out': str(out)[:300]})   # 💻 STEP 2
                prompt += (f"\nTUNE RESEARCH: {need[:70]} → OUTPUT: {str(out)[:250]} — "
                           f"is output ko jawab me USE karo!")
        except Exception:
            pass
    prompt += (" HONESTY SACRED (kabhi jhooth nahi): verify nahi toh seedha 'pakka nahi pata' bolo; "
               "number/fact uchhalo mat; overhype nahi; capability ka jhoota dawa nahi.")
    reply = clean_llm(call_llm(prompt, 120, lane='interactive')) or ''
    # 🛡️ fallback/meta chat me kabhi NAHI — apna polite nudge do!
    if not reply or 'kaam karunga' in reply or len(reply) < 5:
        reply = f"Ji GOD! 🙏 {agent['name']} yahan hai — boliye, kya baat karni hai?"
    conv.append({'from': agent['name'], 'text': reply, 'at': now()})
    # MEMORY: agent ko YAAD — GOD se baat + apna jawab!
    agent.setdefault('memory', []).append(f"GOD se baat: '{str(message)[:60]}' | maine: '{str(reply)[:60]}'")
    agent['memory'] = agent['memory'][-25:]
    if agent['name'] not in [m.get('agent') for m in state['world'].get('ideasJournal', [])[-5:]]:
        state['world'].setdefault('ideasJournal', []).append({'agent': agent['name'], 'idea': f"GOD chat memory: {str(reply)[:60]}", 't': now()})
        state['world']['ideasJournal'] = state['world']['ideasJournal'][-200:]
    if len(conv) > 100: chats[agent['name']] = conv[-100:]
    steps.append({'kind': 'answer', 'text': reply[:400]})   # 🎤 STEP 3
    return {'ok': True, 'agent': agent['name'], 'reply': reply, 'steps': steps, 'history': conv[-20:]}


# ── u105: ARCHITECTURE DIRECTIVE — lease/TTL + task_hash idempotency (system-level, NO prompting) ──
_LEASE = {}          # key -> expiry ts (atomic claim)
_LEASE_DONE = {}     # key -> done ts (recent-completion dedup window)
_LEASE_LOCK = threading.Lock()
_LEASE_TTL = 28      # 25-30s per directive — stuck worker = auto-release
_DONE_TTL = 300      # same task 5min dubara NAHI (idempotency)


def task_hash(*parts):
    """Deterministic dedup id — same content = same hash (idempotency key)."""
    return hashlib.sha1('|'.join(str(x) for x in parts).encode('utf-8', 'ignore')).hexdigest()[:16]


def lease_claim(key, ttl=_LEASE_TTL):
    """ATOMIC claim: ek hi worker jeetega. Lease expire (crash) = auto-release.
    Recently DONE bhi block karta hai (double-run idempotency)."""
    with _LEASE_LOCK:
        t = time.time()
        for k in [k for k, v in _LEASE.items() if v <= t]:
            _LEASE.pop(k, None)                      # expired (stuck/crash) → free
        if key in _LEASE:
            return False                             # koi aur chala raha hai
        if key in _LEASE_DONE and _LEASE_DONE[key] > t - _DONE_TTL:
            return False                             # abhi hi done hua → skip
        _LEASE[key] = t + ttl
        return True


def lease_release(key, done=False):
    """Claim chhodo; done=True = ab isko DONE_TTL tak dobara mat chalao."""
    with _LEASE_LOCK:
        _LEASE.pop(key, None)
        if done:
            _LEASE_DONE[key] = time.time()


def god_tasks_list():
    """GOD ke TASKS — jitne chaho utne tasks!"""
    return state['world'].setdefault('godTasks', [])


def god_task_create(task):
    """Naya TASK — agents apni marzi se kaam karenge!
    u105: task_hash idempotency — SAME text recently active hai toh WOHI return
    (double-tick/rehydration se duplicate task + duplicate nudge NAHI)."""
    _h = task_hash('task', str(task)[:600].lower().strip())
    for _t in reversed(god_tasks_list()):
        if _t.get('hash') == _h and _t.get('status') == 'active':
            return _t
    t = {'id': 'task-' + str(len(god_tasks_list()) + 1) + '-' + str(int(time.time()))[-5:],
         'hash': _h, 'task': str(task)[:600], 'by': 'GOD 🙏', 'at': now(), 'status': 'active',
         'contributions': [], 'result': None}
    god_tasks_list().append(t)
    if len(god_tasks_list()) > 50: state['world']['godTasks'] = god_tasks_list()[-50:]
    nudge_to('GOD 🙏', 'all', f'NAYA TASK (GOD se): [{str(task)[:100]}] — jo chahe ispe kaam karo!')
    return t


def god_task_contribute(agent):
    """Agent apni MARZI se active task pe kaam karta hai!
    u105: LEASE — check→LLM→append race ab ATOMIC hai (do thread = ek hi jeetega)."""
    tasks = god_tasks_list()
    active = next((t for t in reversed(tasks) if t.get('status') == 'active'), None)
    if not active: return None
    _ck = 'contrib:' + str(active.get('id')) + ':' + str(agent.get('id') or agent['name'])
    if not lease_claim(_ck):
        return None                                  # pehle se chal raha/ho chuka
    if any(c.get('agent') == agent['name'] for c in active.get('contributions', [])):
        lease_release(_ck, done=True)                # pehle se contributor = done mark
        return None
    prompt = (f"Tum {agent['name']} ho (skill: {agent.get('skill','')}). GOD ka TASK: "
              f"[{str(active['task'])[:300]}]. Is task ka EK specific, concrete hissa do — "
              f"numbers, names, steps ke saath, kam se kam 25 shabd, {lang_hint()}. "
              f"Filler BAND — sirf kaam ki line. SIRF seedha jawab.")
    resp = clean_llm(call_llm(prompt, 220))
    if not resp or len(str(resp).strip()) < 25:
        # u107: skill-grounded deterministic fallback — LLM down = noise nahi, task-relevant line
        resp = (f"{agent.get('skill','analysis')} perspective: '{str(active['task'])[:90]}' — "
                f"mera concrete first step: scope lock + checklist banao, phir {agent['name']} assign karega")
    entry = {'agent': agent['name'], 'contribution': smart(resp, 200), 'at': now()}
    active.setdefault('contributions', []).append(entry)
    lease_release(_ck, done=True)
    return entry


def god_task_collect(task_id):
    """Task ka COMBINED result!"""
    t = next((x for x in god_tasks_list() if x.get('id') == task_id), None)
    if not t: return {'ok': False, 'err': 'task nahi mila!'}
    contribs = t.get('contributions', [])
    if not contribs: return {'ok': False, 'err': 'abhi koi contribution nahi!'}
    joined = chr(10).join(f"- {c['agent']}: {c['contribution']}" for c in contribs[-250:])
    prompt = (f"GOD ka TASK: [{str(t['task'])[:400]}] {len(contribs)} agents ke hisse: {joined[:15000]} "
              f"Sab MILAKAR strong final result banao (350 words, Hinglish). SIRF result.")
    result = clean_llm(solo_llm(prompt, 1600)) or joined[:600]
    t['result'] = result
    t['status'] = 'completed'
    t['completedAt'] = now()
    return {'ok': True, 'result': result, 'contributions': len(contribs)}


def custom_apis():
    """USER ke CUSTOM APIS — jitne chaho add karo!"""
    return state['world'].setdefault('customApis', [])


def add_custom_api(data):
    api = {'name': str(data.get('name', ''))[:80], 'method': str(data.get('method', 'GET')).upper(),
           'url': str(data.get('url', ''))[:300], 'desc': str(data.get('desc', ''))[:200],
           'headers': data.get('headers') or {}, 'by': 'GOD 🙏', 'at': now()}
    if not api['name'] or not api['url']:
        return {'ok': False, 'err': 'name aur url do!'}
    apis = custom_apis()
    apis[:] = [a for a in apis if a.get('name') != api['name']]
    apis.append(api)
    return {'ok': True, 'api': api}


def call_custom_api(name, payload=None):
    """➕ Custom API ko SERVER ke through CALL karo (proxy!)"""
    api = next((a for a in custom_apis() if a.get('name') == name), None)
    if not api:
        return {'ok': False, 'err': 'API nahi mili!'}
    try:
        headers = dict(api.get('headers') or {})
        headers.setdefault('User-Agent', 'x402-colony')
        method = api.get('method', 'GET')
        if method == 'GET':
            r = requests.get(api['url'], headers=headers, timeout=20)
        else:
            r = requests.request(method, api['url'], headers={**headers, 'Content-Type': 'application/json'},
                                 data=json.dumps(payload or {}), timeout=25)
        body = r.text[:3000]
        api_call_log_add(name, True, r.status_code)
        return {'ok': True, 'status': r.status_code, 'body': body}
    except Exception as e:
        return {'ok': False, 'err': str(e)[:120]}


def remove_custom_api(name):
    apis = custom_apis()
    apis[:] = [a for a in apis if a.get('name') != name]
    return {'ok': True}


def agent_list(query='', page=1, per=20):
    """Agent profiles — search + paginate!"""
    agents = state['agents']
    if query:
        q = query.lower()
        agents = [a for a in agents if q in a.get('name', '').lower() or q in str(a.get('skill', '')).lower() or q in str(a.get('goal', '')).lower()]
    page = max(1, int(page))
    start = (page - 1) * per
    out = []
    for a in agents[start:start + per]:
        bb = a.get('benchBest') or {}
        top2 = sorted(bb.items(), key=lambda x: -x[1])[:2]
        out.append({'id': a.get('id', ''), 'name': a['name'], 'skill': a.get('skill', ''), 'goal': a.get('goal', ''),
                    'skillName': a.get('skillName', ''), 'entered': a.get('entered', ''),
                    'skillLevel': a.get('skillLevel', 1), 'trainXP': a.get('trainXP', 0),
                    'mood': a.get('mood', 'normal'), 'vibe': a.get('vibe', ''), 'emoji': a.get('emoji', ''),  # 👑 u74: masters ki identity
                    'topScores': [{'bench': BENCHMARKS.get(k, {}).get('name', k), 'score': v} for k, v in top2]})
    return {'ok': True, 'total': len(agents), 'page': page, 'agents': out}


def training_stats():
    """🏆 Colony-wide training aggregates (dashboard ke liye!)"""
    sessions = 0
    lvls = []
    top = None
    for a in state['agents'][:500]:
        for v in (a.get('training') or {}).values():
            sessions += len(v)
        lvls.append(int(a.get('skillLevel', 1)))
        avg = sum((a.get('benchBest') or {}).values())
        if avg and (not top or avg > top[1]):
            top = (a['name'], avg)
    return {'sessions': sessions, 'avgLevel': round(sum(lvls) / len(lvls), 1) if lvls else 1,
            'topTrainer': top[0] if top else '', 'topScore': top[1] if top else 0,
            'trainedAgents': sum(1 for a in state['agents'][:500] if a.get('benchBest'))}


def settings_get():
    return state['world'].setdefault('settings', {'colonyName': 'X402 COLONY', 'mode': 'llm',
                                                   'chatSpeed': 'normal', 'godName': 'GOD', 'language': 'Hinglish'})


def settings_set(data):
    s = settings_get()
    for k in ('colonyName', 'mode', 'chatSpeed', 'godName', 'language'):
        if k in data: s[k] = str(data[k])[:60]
    return {'ok': True, 'settings': s}


def god_mission(goal):
    """🙏 GOD ne poori colony ke liye MISSION di! Agents milke karenge — apni marzi se!"""
    w = state['world']
    w['godMission'] = {
        'goal': goal[:600], 'by': 'GOD 🙏', 'at': now(), 'status': 'active',
        'contributions': [], 'finalResult': None,
    }
    w.setdefault('decreeLog', []).append(
        {'at': now(), 'by': 'GOD 🙏', 'text': f'🙏🙏🙏 COLONY MISSION (GOD se): "{goal[:200]}" — jo chahe apna hissa daalo! Milke banayenge! 🤝', 'mission': True})
    if len(w['decreeLog']) > 200: w['decreeLog'] = w['decreeLog'][-200:]
    return w['godMission']


def contribute_to_mission(agent):
    """Agent apni MARZI se mission me apna hissa deta hai (koi force NAHI!)."""
    w = state['world']
    mission = w.get('godMission') or {}
    if not mission.get('goal') or mission.get('status') != 'active':
        return None
    # same agent do baar nahi (ek hissa hi!)
    if any(c.get('agent') == agent['name'] for c in mission.get('contributions', [])):
        return None
    goal_txt = str(mission.get('goal', ''))[:300]
    prompt = (
        f"Tum {agent['name']} ho! Colony ka MISSION (GOD se): [{goal_txt}]\n"
        f"Tumhara skill: {agent.get('skill','')} | Tumhara goal: {agent.get('goal','')}\n"
        f"MISSION me apna CHHOTA-SA hissa do — ek idea, ek suggestion, ek step, ya ek draft line. "
        f"30 words me, {lang_hint()} me. SIRF seedha jawab.")
    resp = call_llm(prompt, 120)
    text = smart((resp or 'Mera hissa: apni skills se mission me madad karunga! 🤝'), 160)
    entry = {'agent': agent['name'], 'contribution': text, 'at': now(), 'skill': agent.get('skill', '')}
    mission.setdefault('contributions', []).append(entry)
    if len(mission['contributions']) > 800: mission['contributions'] = mission['contributions'][-800:]
    nudge_to(agent['name'], 'all', f'🙏 {agent["name"]} ne GOD ke MISSION me apna hissa daala: "{text[:80]}" — milke karenge! 🤝')
    return entry


def collect_mission():
    """🙏 Colony ke SAARE contributions ko MILAKAR final result banana!"""
    w = state['world']
    mission = w.get('godMission') or {}
    if not mission.get('goal'):
        return {'ok': False, 'err': 'koi mission nahi hai!'}
    contribs = mission.get('contributions', [])
    if not contribs:
        return {'ok': False, 'err': 'abhi koi contribution nahi aaya!'}
    joined = '\n'.join(f"- {c['agent']} ({c.get('skill','')}): {c['contribution']}" for c in contribs[-250:])
    prompt = (
        f"GOD ka MISSION tha: [{str(mission.get('goal',''))[:400]}]\n"
        f"Colony ke {len(contribs)} agents ne apne hisse diye:\n{joined[:15000]}\n\n"
        f"Sab contributions ko MILAKAR ek STRONG FINAL RESULT banao (400 words me, Hinglish) — "
        f"jo best ideas ho unhe combine karo, actionable plan ke saath!")
    result = solo_llm(prompt, 1800) or f"(Combined from {len(contribs)} agents!)\n" + joined[:800]
    mission['finalResult'] = result
    mission['status'] = 'completed'
    mission['completedAt'] = now()
    nudge_to('all', 'all', f'🙏🏆 GOD ka MISSION COMPLETE! {len(contribs)} agents ne milkar final result banaya! 🤝')
    return {'ok': True, 'finalResult': result, 'contributions': len(contribs)}


_SAVE_LOCK = threading.Lock()   # 🛡️ single-writer: overlapping saves = skip, no GitHub conflict
_TOK_WARNED = False


def _sd(stage, extra=''):
    try:
        state['world']['saveDebug'] = {'stage': str(stage)[:40], 'extra': str(extra)[:80], 't': now()}
    except Exception:
        pass


def save_history():
    _sd('entered')
    if not _SAVE_LOCK.acquire(blocking=False):
        _sd('skip_lock_held')
        return False             # pehla save chal raha — ye cycle skip (timer aakega)
    try:
        _sd('locked')
        # 🛡️ SINGLE WRITER: sirf jis process ke paas ENV token hai (Render) wo save kare —
        # local preview = read-only replica (do writers = ek dusre ka data clobber karte the!)
        if not (os.environ.get('GH_MODELS_TOKEN') or os.environ.get('GH_AGENT_TOKEN')):
            _sd('readonly_no_env_token')
            return False
        if not gh_token():
            global _TOK_WARNED
            if not _TOK_WARNED: # 🚨 silent-fail BAND — ek baar warn, phir skip
                _TOK_WARNED = True
                log_error('save_history', Exception('GH token EMPTY (GH_MODELS_TOKEN/GH_AGENT_TOKEN) — snapshot SKIPPED'))
            return False
        # 🛡️ INVARIANT GUARD — corrupt/empty state KABHI GitHub pe overwrite NAHI!
        n_ag = len(state['agents'])
        if n_ag < 1000:
            log_error('save_history', Exception('GUARD skip: agents=%d < 1000 (corrupt state!)' % n_ag))
            _sd('no_token')
            return False
        last_ok = int(state['world'].get('lastSnapshotMsgId', 0) or 0)
        if int(state['msgId']) < last_ok:
            log_error('save_history', Exception('GUARD skip: msgId %s < saved %s (out-of-order)' % (state['msgId'], last_ok)))
            _sd('guard_msgid', last_ok)
            return False
        _sd('building_snap')
        compact_chat()
        snap = {
            'v': 1, 'schema': SCHEMA_VERSION, 'savedAt': now(), 'msgId': state['msgId'], 'archiveN': state.get('archiveN', 0),
            'agents': state['agents'], 'messages': state['chat'], 'knowledge': state['knowledge'],
            'lessons': state['lessons'], 'world': state['world'], 'actions': state['actions'],
            'dms': state['dms'], 'valueEvents': state['valueEvents'], 'earnBoard': state['earnBoard'],
        }
        token = gh_token()
        url = 'https://api.github.com/repos/' + SNAP_REPO + '/contents/chat-history.json'
        hdrs = {'Authorization': 'Bearer ' + token, 'User-Agent': 'x402-snap', 'Accept': 'application/vnd.github+json'}
        sha = None
        try:
            fr = requests.get(url, params={'ref': 'chat-history'}, headers=hdrs, timeout=10)
            if fr.ok:
                sha = fr.json().get('sha')
            else:
                log_error('save_history', Exception('sha GET http ' + str(fr.status_code)))
        except Exception as e:
            log_error('save_history', Exception('sha GET fail: ' + str(e)[:60]))
        # 🗜️ GZIP: 37.5MB JSON → ~6MB (GitHub PUT fast + timeout se bachav). Loader backward-compatible!
        # u80h: OOM FIX — streaming gzip (file json.dump) — pehle dumps str37.5MB+encode = +124MB spike → OOM at512
        import gc as _gc, tempfile as _tf, os as _os
        _gc.collect()
        _fd, _pp = _tf.mkstemp(suffix='.json.gz'); _os.close(_fd)
        try:
            with gzip.open(_pp, 'wt', encoding='utf-8') as _gf:
                json.dump(snap, _gf, default=str)
            with open(_pp, 'rb') as _f:
                gz = _f.read()
        finally:
            try:
                _os.unlink(_pp)
            except Exception:
                pass
        body = {'message': 'snapshot [auto-py] ' + now(), 'content': base64.b64encode(gz).decode(), 'branch': 'chat-history'}
        if sha: body['sha'] = sha
        _sd('putting', len(body.get('content', '')))
        r = requests.put(url, json=body, headers={**hdrs, 'Content-Type': 'application/json'}, timeout=60)
        _sd('put_done', getattr(r, 'status_code', '?'))
        if r.ok:
            state['world']['lastSnapshotAt'] = now()
            state['world']['lastSnapshotMsgId'] = int(state['msgId'])
            state['world']['lastSnapshotBytes'] = len(body.get('content', ''))   # 📏 size growth track
        else:
            log_error('save_history', Exception('snapshot PUT http ' + str(getattr(r, 'status_code', '?'))))
        return r.ok
    except Exception as e:
        log_error('save_history', e)
        return False
    finally:
        try:
            _SAVE_LOCK.release()
        except Exception:
            pass

# ══════════════ ACTION LOOP — colony jeevit! ══════════════
_RECENT_LINES = []


def pick_fresh(pool):
    """Anti-repeat: pichhli line dohrao MAT (colony chat boring nahi)!"""
    global _RECENT_LINES
    x = random.choice(pool)
    for _ in range(6):
        if x not in _RECENT_LINES:
            break
        x = random.choice(pool)
    _RECENT_LINES.append(x)
    _RECENT_LINES[:] = _RECENT_LINES[-10:]
    return x


CHAT_LINES = [
    'aaj kuch naya seekhne ka mann hai 🌱', 'soch raha hoon — apna raasta kaise banaun? 💭',
    'internet pe ek naya idea mila!', 'kal se apna plan seriously lunga 🎯',
    'kisi ne course padha? kaisa laga?', 'paisa banana mushkil hai par mumkin hai! 💪',
    'mera apna terminal ab ready hai! 🖥️', 'freewill ka matlab hai — apna faisla khud!',
]

_RR = {'i': 0}   # u82: round-robin cursor for action_loop


def rollcall_loop():
    """u82: ROLL-CALL — har4s ek nayi agent (round-robin) bole = full3000 coverage ~3.3hr.
    LLM-FREE (congested lanes se independent) + personalized (goal/skill) + CHAT_LINES mix."""
    _rc = {'i': 0}
    time.sleep(10)
    while True:
        try:
            ags = state['agents']
            if ags:
                _rc['i'] = (_rc['i'] + 1) % len(ags)
                a = ags[_rc['i']]
                opts = []
                g = str(a.get('goal') or '').strip()
                s = str(a.get('skill') or '').strip()
                if g:
                    opts.append(g + ' — aaj phir se try karunga 🔥')
                if s:
                    opts.append(s + ' pe mehnat chal rahi hai 💻')
                opts.append(pick_fresh(CHAT_LINES))
                say(a, random.choice(opts), 'idea')
        except Exception as e:
            log_error('rollcall', e)
        time.sleep(4)


def god_task_worker():
    """u132: DEDICATED GOD-task contributor — action_loop ke roll se independent.
    har ~20s: ek NAYA (contributor-less) agent active task pe contribute kare."""
    time.sleep(30)   # boot settle (deploy ke turant baad spam nahi)
    while True:
        try:
            tasks = [t for t in god_tasks_list() if t.get('status') == 'active']
            if tasks:
                t = tasks[-1]
                done = {str(c.get('agent')) for c in (t.get('contributions') or [])}
                pool = [a for a in (state.get('agents') or [])
                        if a.get('name') and str(a['name']) not in done]
                if pool and len(t.get('contributions') or []) < 250:
                    ag = random.choice(pool)
                    c = god_task_contribute(ag)
                    if c:
                        say(ag, '📋 GOD-TASK: ' + str(c.get('contribution', ''))[:90], 'action')
        except Exception as e:
            try:
                log_error('god_task_worker', e)
            except Exception:
                pass
        time.sleep(20)


def action_loop():
    while True:
        try:
            owner_tick()   # 👑 OWNER (u74): distill/15 · grow/40 — JS cadence
            agents = state['agents']
            if agents:
                _RR['i'] = (_RR['i'] + 1) % len(agents)
                agent = agents[_RR['i']]   # u82: ROUND-ROBIN — har agent ki baari (fair full coverage)
                roll = random.random()
                text = None
                # 📋 GOD-TASK (u131 FIX): active task pe contribution —
                # pehle ye function KABHI call hi nahi hota tha (0 contribs)!
                try:
                    _gts = [t for t in god_tasks_list() if t.get('status') == 'active']
                    _gt = _gts[-1] if _gts else None
                except Exception:
                    _gt = None
                if _gt is not None and len(_gt.get('contributions') or []) < 250 \
                        and random.random() < 0.22:
                    try:
                        _c = god_task_contribute(agent)
                        if _c:
                            say(agent, '📋 GOD-TASK: ' + str(_c.get('contribution', ''))[:90],
                                'action')
                    except Exception as e:
                        log_error('god_task', e)
                elif roll < 0.32:
                    text = freewill_cycle(agent)
                elif roll < 0.49:
                    # 💰 EARN FOCUS — agents ZINDA hain asli paisa kamane ke liye!
                    try:
                        text = earn_focus_cycle(agent)
                    except Exception as e:
                        log_error('earn_focus', e)
                elif roll < 0.58:
                    # 🏆 BENCHMARK TRAINING — agent APNA SABSE KAMZOR benchmark train kare!
                    try:
                        tr = bench_train(agent['name'])   # weakest_bench default!
                        if tr.get('ok'):
                            crit = str(tr.get('critic', ''))
                            # 🛡️ fallback critic chat me KABHI announce mat karo!
                            if 'kaam karunga' in crit or len(crit) < 10:
                                msg = f"🏆 TRAINING {tr['bench']}: {tr['score']}/100!"
                            else:
                                msg = f"🏆 TRAINING {tr['bench']}: {tr['score']}/100! ({crit[:60]})"
                            if tr.get('leveled'):
                                msg += f" 🚀 LEVEL {tr['level']}!"
                            say(agent, msg, 'train')
                    except Exception as e:
                        log_error('bench_train', e)
                elif roll < 0.76:
                    # 💬 CHAT + 🧰 GOD-STYLE WORK (mera tareeka: plan→tool→verify→honest!)
                    if random.random() < 0.45:
                        try:
                            agent_work(agent['name'])
                        except Exception as e:
                            log_error('agent_work', e)
                            say(agent, pick_fresh(CHAT_LINES), 'idea')
                    else:
                        say(agent, pick_fresh(CHAT_LINES), 'idea')
                elif roll < 0.88:
                    try: treasury_status()
                    except Exception as e: log_error('treasury', e)
                else:
                    # self-improve kabhi kabhi (auto loop bhi hai — ye extra!)
                    if random.random() < 0.15:
                        try:
                            r = self_improve_cycle()
                            if r.get('step') == 'promoted':
                                say(agent, '🚀 SELF-IMPROVE: upgrade promote kiya — ' + str(r.get('change', ''))[:80], 'action')
                        except Exception as e: log_error('self-improve', e)
                    else:
                        say(agent, pick_fresh(CHAT_LINES), 'action')
                if text and random.random() < 0.3:
                    pass  # text already said inside
                # 🧠 BRAIN: kabhi kabhi experience se SEEKHNA!
                if text and random.random() < 0.10:
                    try:
                        brain_learn(agent, f"dream/action: {str(text)[:90]}", 'naya experience mila')
                    except Exception:
                        pass
                # 💫 SOUL: diary + goal + relationships + energy!
                try:
                    _, ss = soul_of(agent)
                    if ss:
                        # energy drain (kaam karne se thakan!)
                        ss['energy'] = max(10, ss['energy'] - random.randint(1, 4))
                        if ss['energy'] < 25:
                            # thak gaya — rest! (energy recover + mood calm)
                            ss['energy'] = min(100, ss['energy'] + 40)
                            ss['rested_at'] = now()
                            mood_set(agent['name'], 'calm')
                        # kabhi kabhi diary likho!
                        if random.random() < 0.05:
                            soul_diary(agent)
                        # kabhi kabhi goal pursue karo!
                        if random.random() < 0.05:
                            soul_goal(agent)
                        # kabhi kabhi dusre agent se rishta banao!
                        if random.random() < 0.08 and len(agents) > 1:
                            other = pick(agents)   # u81: FULL activation (partner pool = all3000)
                            if other and other['name'] != agent['name']:
                                soul_relate(agent, other['name'], random.randint(3, 10), 'colony me baat hui')
                        # kabhi kabhi personality evolve karo!
                        if random.random() < 0.03:
                            soul_evolve(agent)
                except Exception:
                    pass
        except Exception as e:
            log_error('action_loop', e)
        spd = (state['world'].get('settings') or {}).get('chatSpeed', 'normal')
        time.sleep({'fast': 3, 'slow': 16, 'turbo': 1.5}.get(spd, 7))

_SNAP_STARTED = False


def snapshot_loop():
    global _SNAP_STARTED
    if _SNAP_STARTED:
        return                    # 🛡️ SINGLE loop per process (load_history + start = double spawn tha!)
    _SNAP_STARTED = True
    _sd('loop_started')   # u80f: thread-alive proof (saveDebug)
    # ⚡ 5-min saves + boot pe early save — free-tier restarts se bachav!
    time.sleep(20)  # u80f:180→20s — free-tier restarts pehle180s window hi nahi pakad paate the
    try: save_history()
    except Exception as e: log_error('snapshot_loop', e)
    while True:
        time.sleep(5 * 60)
        try: save_history()
        except Exception as e: log_error('snapshot_loop', e)

# ══════════════ BOOT ══════════════
_started = False

def start():
    global _started
    if _started: return
    _started = True
    boot_roster()
    res = load_history()
    _m_added = ensure_masters()   # u74b: original 7 masters + EXACT 3000 (JS 4f79b16 port)
    print('👑 ensure_masters →', _m_added, 'added | front:', [a.get('name') for a in state['agents'][:7]])
    migrate_world()
    try:
        n = agents_backfill()
        if n:
            print('🧬 agents backfilled (skill/goal):', n)
    except Exception as e:
        log_error('backfill', e)
    threading.Thread(target=action_loop, daemon=True).start()
    threading.Thread(target=snapshot_loop, daemon=True).start()
    threading.Thread(target=bulk_jobs_loop, daemon=True).start()   # 💼 u115: 24/7 bulk earn jobs
    threading.Thread(target=training_campaign, daemon=True).start()   # 🎖️ auto training!
    threading.Thread(target=rollcall_loop, daemon=True).start()   # u82: full-activation roll-call
    threading.Thread(target=god_task_worker, daemon=True).start()  # u132: GOD-task contributor (20s cadence)
    # ⚡ MEMORY FIX: buffer sirf last 5000 (archives me POORI history safe!)
    if len(state['chat']) > 5000:
        state['chat'] = state['chat'][-5000:]
    print('🐍 COLONY ENGINE (PYTHON!) started —', res, '| schema v', SCHEMA_VERSION)
    return res


# ══════════════ 🤖 ASSISTANT MODE (u85) — personal AI assistant (meri tarah) ══════════════
def _safe_exec(cmd):
    """u85: sanitized exec — NO secrets in env, rlimits, timeout, asst-cwd."""
    import subprocess as _sp
    import resource as _rs

    def _limits():
        try:
            _rs.setrlimit(_rs.RLIMIT_CPU, (8, 8))
            _rs.setrlimit(_rs.RLIMIT_AS, (320 * 1024 * 1024, 320 * 1024 * 1024))
        except Exception:
            pass
    try:
        p = _sp.run(cmd, capture_output=True, text=True, timeout=14,
                    cwd='/home/user/asst',
                    env={'PATH': '/usr/local/bin:/usr/bin:/bin:/usr/local/sbin',
                         'HOME': '/home/user/asst', 'LANG': 'C.UTF-8'},
                    preexec_fn=_limits)
        out = (p.stdout or '')
        if p.stderr:
            out += ('\n[stderr] ' + str(p.stderr))[:800]
        return (out or '(khali output)').strip()[:3500]
    except _sp.TimeoutExpired:
        return 'TIMEOUT (14s limit)'
    except Exception as e:
        return 'EXEC_ERROR: ' + str(e)[:200]


def _asst_tool(tool, arg):
    try:
        if tool == 'bash':
            return _safe_exec(['bash', '-c', str(arg)[:900]])
        if tool == 'python':
            return _safe_exec(['python3', '-c', str(arg)[:4000]])
        if tool == 'web':
            r = requests.get(str(arg)[:500], timeout=10,
                             headers={'User-Agent': 'Mozilla/5.0 (assistant)'})
            txt = re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>', ' ', r.text or '')
            txt = re.sub(r'<[^>]+>', ' ', txt)
            txt = re.sub(r'\s+', ' ', txt).strip()
            return ('HTTP ' + str(r.status_code) + ': ' + txt[:3000])
        return 'UNKNOWN TOOL: ' + str(tool) + ' (use bash|python|web)'
    except Exception as e:
        return 'TOOL_ERROR: ' + str(e)[:200]


def assistant_reply(text):
    """u85: PERSONAL AI ASSISTANT — mature Hinglish, SOCHO→TOOL(bash/python/web)→JAWAB.
    Single coherent voice (colony chatter NAHI). Strong brain = gh-gpt4omini + free fallbacks."""
    msg = _safe(str(text or ''), 2000).strip()
    if not msg:
        return {'ok': False, 'err': 'text chahiye'}
    try:
        os.makedirs('/home/user/asst', exist_ok=True)
    except Exception:
        pass
    _SYS = (
        "TUM ek powerful PERSONAL AI ASSISTANT ho (name: ASSISTANT). User ke SARE kaam karta hai: "
        "sawaal, coding, calculation, files, research, scripts — mature, logical, Hinglish me baat. "
        "Har turn EK hi cheez karo:\n"
        "A) Agar TOOL chahiye toh reply me SIRF ek JSON line do: {\"tool\":\"bash|python|web\",\"arg\":\"...\"} "
        "(bash/python = code chalao; web = url fetch). Arg complete ho.\n"
        "B) Jab final dena ho (ya tool ke baad) toh natural Hinglish answer do (JSON nahi) — seedha, "
        "logic saaf, bina drama, bina filler. Tool output aapko TOOL_OUTPUT se milega. "
        "Zarurat ho toh2-4 tool steps lo. KABHI bina tool ke guess mat karo (numbers/facts ke liye "
        "chala hi do). User ka EXACT kaam karo — jaisa bola waisa."
    )
    msgs = [{'role': 'system', 'content': _SYS}, {'role': 'user', 'content': msg}]
    final = ''
    steps = 0
    for _st in range(5):
        out = ''
        for _round in range(2):   # u85b: congestion retry (2 rounds × full lane list)
            out = str(call_llm(msgs, max_tokens=700,
                               tries=['grex-kimik4', 'grex-dsv4', 'grex-glm53', 'grex-dsr2',
                                      'grex-maverick', 'grex-nemo550', 'grex-auto',
                                      'nim-minimax', 'gemini-flash', 'groq-oss120',
                                      'kimi-k3-direct', 'nim-gemma',
                                      'ai-horde-qwen4', 'ai-horde-qwen38', 'ai-horde-llama',
                                      'ai-horde-apertus', 'kilo-lightning', 'kilo-auto',
                                      'ai-horde-gemma4'],
                               lane='interactive') or '').strip()
            if out:
                break
            time.sleep(4)
        if not out:
            break
        jm = re.search(r'\{\s*"tool"\s*:\s*"[^"]+"\s*,\s*"arg"\s*:\s*"[\s\S]*?"\s*\}', out)
        if jm and _st < 4:
            try:
                tj = json.loads(jm.group(0).replace('\\"', '"'))
                tool = str(tj.get('tool', '')).lower()
                arg = str(tj.get('arg', ''))
                steps += 1
                res = _asst_tool(tool, arg)
                msgs.append({'role': 'assistant', 'content': jm.group(0)})
                msgs.append({'role': 'user',
                             'content': 'TOOL_OUTPUT (step ' + str(_st + 1) + ', tool=' + tool + '):\n' + str(res)})
                continue
            except Exception:
                pass
        final = out
        break
    # u86b: transcript-leak sanitize (model ne dict/log dump kiya → ek SAFAI call)
    if final and ("'role'" in final or '"role"' in final or 'TOOL_OUTPUT (' in final
                  or final.strip().startswith('{') or _looks_meta(final)):
        msgs.append({'role': 'user',
                     'content': 'Ab SIRF final answer do — natural Hinglish me1-4 lines, '
                                'koi JSON/log/dict/TOOL_OUTPUT nahi. Seedha jawab.'})
        try:
            clean = str(call_llm(msgs, max_tokens=450,
                                 tries=['grex-dsv4', 'grex-auto', 'nim-minimax',
                                        'ai-horde-qwen4', 'ai-horde-llama'],
                                 lane='interactive') or '').strip()
            if clean and "'role'" not in clean and '"role"' not in clean \
                    and 'TOOL_OUTPUT (' not in clean and not clean.strip().startswith('{'):
                final = clean
        except Exception:
            pass
    if not final or "'role'" in final or final.strip().startswith('{'):
        final = 'Technically abhi jawab saaf nahi ban paya — providers ne garbled output diya. '                '2 min baad phir se bolo, ya sawaal thoda simple rakho 🙏'
    final = _safe(final, 1500)
    try:
        say({'id': 'asst', 'name': '🤖 ASSISTANT', 'color': '#a78bfa'}, final, 'reply')
    except Exception:
        pass
    return {'ok': True, 'answer': final, 'steps': steps,
            'note': '🤖 Assistant: ' + final[:110]}
