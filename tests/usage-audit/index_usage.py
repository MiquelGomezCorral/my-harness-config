#!/usr/bin/env python3
"""Index token usage for Claude Code, Codex, Pi and AGY sessions in a date window.

Usage: index_usage.py OUT_DIR [START_YYYY-MM-DD]. Reads local stores read-only and writes
sessions.jsonl and rollup.json into OUT_DIR, which must sit outside the repository.
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from glob import glob
from multiprocessing import get_context
from pathlib import Path
from zoneinfo import ZoneInfo

MADRID = ZoneInfo("Europe/Madrid")


def _day(ts):
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(MADRID).date().isoformat()
    except Exception:
        return "unknown"

try:
    import orjson as _orjson
except Exception:  # pragma: no cover
    _orjson = None

HOME = os.path.expanduser("~")
if len(sys.argv) not in (2, 3):
    sys.exit("usage: index_usage.py OUT_DIR [START_YYYY-MM-DD]")
OUT_DIR = os.path.abspath(sys.argv[1])
SINCE = datetime.fromisoformat(sys.argv[2]).replace(tzinfo=timezone.utc) if len(sys.argv) > 2 else datetime(2026, 10, 5, tzinfo=timezone.utc)
SINCE_ISO = SINCE.isoformat().replace("+00:00", "Z")

PRICING_CACHE = os.path.join(HOME, ".cache/opencode/opencode-quota/modelsdev-pricing.runtime.min.json")
PI_STORE = os.path.join(HOME, ".pi/agent/models-store.json")
# Anthropic pricing page, read 2026-12-25: https://platform.claude.com/docs/en/about-claude/pricing
# Rule under "Prompt caching": a 5m cache write costs 1.25x input, a 1h write 2x input.
# Claude Fable 5.2, Opus 5.6, Sonnet 5.6; USD/MTok, standard speed; these win over the cache.
PAGE_PRICES = {
    "claude-fable-5-2": {"input": 8, "output": 40, "cache_write": 10, "cache_read": 0.20},
    "claude-opus-5-6": {"input": 4, "output": 20, "cache_write": 5, "cache_read": 0.20},
    "claude-sonnet-5-6": {"input": 2, "output": 10, "cache_write": 2.5, "cache_read": 0.10},
}


def load_pricing():
    prices = {}

    def add(model, p):
        prices[model] = {
            "in": p.get("input", 0) or 0,
            "out": p.get("output", 0) or 0,
            "cr": p.get("cache_read", p.get("cacheRead", 0)) or 0,
            "cw": p.get("cache_write", p.get("cacheWrite", 0)) or 0,
        }

    if os.path.exists(PRICING_CACHE):
        d = json.load(open(PRICING_CACHE))
        for _prov, models in d.get("providers", {}).items():
            for name, p in models.items():
                add(name, p)
    if os.path.exists(PI_STORE):
        d = json.load(open(PI_STORE))
        for _prov, val in d.items():
            for m in val.get("models", []):
                add(m["id"], m.get("cost", {}))
    for model, p in PAGE_PRICES.items():
        add(model, p)
    return prices


PRICES = load_pricing()


def cost_of(model, inp, cr, cw, out, cw1h=0):
    p = PRICES.get(model)
    if not p:
        return 0.0
    # 1h writes: 2x input (page rule above PAGE_PRICES); other writes: cache-write price
    cw_part = ((cw or 0) - cw1h) * p["cw"] + cw1h * 2 * p["in"]
    return ((inp or 0) * p["in"] + (cr or 0) * p["cr"] + cw_part + (out or 0) * p["out"]) / 1_000_000


def loads(line):
    if _orjson:
        try:
            return _orjson.loads(line)
        except Exception:
            return None
    try:
        return json.loads(line)
    except Exception:
        return None


PLAN_ANY = re.compile(r"(?:agent-memory[/\\])?plans[/\\]([A-Za-z0-9._-]+)")


MARKER_KEYS = ("Catalog role:", "Workflow context", "Plan path:", "Slice:", "Stage:",
               "Agent role:", "Native agent role:", "Class:", "Delegation:", "Lens:")


def _kv_lines(text):
    """Yield header lines that carry dispatch metadata."""
    for line in text.splitlines():
        if any(k in line for k in MARKER_KEYS):
            yield line.strip()


def parse_meta(text):
    meta = {}
    if not text:
        return meta
    parts = []
    for line in _kv_lines(text):
        parts.extend(re.split(r"\s*[\u00b7;]\s*", line))
    blob = "\n".join(parts)

    def grab(pat, key, n=1):
        m = re.search(pat, blob)
        if m:
            meta[key] = m.group(n).strip(" .;:")[:160]

    grab(r"Catalog role:\s*([^.\n\u00b7]+?)(?:\.\s|$|\n)", "catalog_role")
    grab(r"Harness:\s*([^.\n\u00b7]+?)(?:\.\s|$|\n)", "catalog_harness")
    grab(r"Model:\s*([^.\n\u00b7]+?)(?:\.\s|$|\n)", "catalog_model")
    grab(r"Thinking:\s*([^.\n\u00b7]+?)(?:\.\s|$|\n)", "thinking")
    grab(r"Depth:\s*(\d+)", "depth")
    grab(r"(?:Native )?[Aa]gent role:\s*([^.\n\u00b7]+?)(?:\.\s|$|\n)", "agent_role")
    grab(r"Lens:\s*([^.\n\u00b7]+?)(?:\.\s|$|\n)", "lens")
    grab(r"Class:\s*([A-Z])", "class")
    grab(r"Delegation:\s*([^.\n\u00b7]+?)(?:\.\s|$|\n)", "delegation")
    grab(r"Plan path:\s*(\S+)", "wf_plan")
    grab(r"\bSlice:\s*([^.\n\u00b7]+?)(?:\.\s|$|\n)", "wf_slice")
    grab(r"\bStage:\s*([^.\n\u00b7]+?)(?:\.\s|$|\n)", "wf_stage")
    if meta.get("wf_plan"):
        m = PLAN_ANY.search(meta["wf_plan"])
        if m:
            meta["wf_run"] = m.group(1)
    mentions = []
    for m in PLAN_ANY.finditer(text):
        run = m.group(1)
        if run not in mentions:
            mentions.append(run)
    if mentions:
        meta["plan_mentions"] = mentions[:5]
        if "wf_run" not in meta:
            meta["wf_run_inferred"] = mentions[0]
    return meta


def classify_ws(cwd):
    if not cwd:
        return "unknown", ""
    if "/tmp/" in cwd or cwd.rstrip("/") in ("/tmp", "/"):
        return "scratch", ""
    m = re.search(r"/orca/workspaces/([^/]+)/([^/]+)", cwd)
    if m:
        return "worktree", f"{m.group(1)}/{m.group(2)}"
    m = re.search(r"claude-worktrees/([^/]+)", cwd)
    if m:
        return "worktree", f"claude-worktrees/{m.group(1)}"
    if "worktree" in cwd:
        return "worktree", cwd
    if cwd.rstrip("/") == HOME:
        return "home", ""
    return "main", os.path.basename(cwd.rstrip("/"))


def mark_lines(txt):
    out = [l for l in txt.splitlines() if any(k in l for k in MARKER_KEYS)]
    if "plans/" in txt:
        for m in PLAN_ANY.finditer(txt):
            out.append(f"PLANMENTION {m.group(0)}")
    return out


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        out = []
        for b in content:
            if isinstance(b, str):
                out.append(b)
            elif isinstance(b, dict):
                if b.get("type") == "tool_result":
                    c = b.get("content")
                    if isinstance(c, str):
                        out.append(c)
                    elif isinstance(c, list):
                        out.extend(x.get("text", "") for x in c if isinstance(x, dict))
                elif b.get("text"):
                    out.append(b["text"])
        return "\n".join(x for x in out if x)
    return ""


def iso(ms):
    try:
        return datetime.fromtimestamp(ms / 1000, timezone.utc).isoformat()
    except Exception:
        return None


def base_record(harness, path, session_id, kind):
    return {
        "harness": harness,
        "session_id": session_id,
        "kind": kind,
        "path": path,
        "cwd": None,
        "workspace_kind": "unknown",
        "workspace": "",
        "start": None,
        "end": None,
        "minutes": 0,
        "models": {},
        "totals": {"input": 0, "cache_read": 0, "cache_write": 0, "cache_write_1h": 0, "output": 0, "reasoning": 0, "cost_usd": 0.0},
        "user_turns": 0,
        "assistant_msgs": 0,
        "compactions": 0,
        "tool_calls": {},
        "tool_output_chars": 0,
        "title": None,
        "meta": {},
        "notes": [],
    }


def bump(rec, model, inp=0, cr=0, cw=0, out=0, reasoning=0, day=None, cw1h=0):
    model = model or "unknown"
    dd = rec.setdefault("by_day", {}).setdefault(day or "unknown", {}).setdefault(model, {"input": 0, "cache_read": 0, "cache_write": 0, "cache_write_1h": 0, "output": 0, "calls": 0})
    dd["input"] += inp or 0
    dd["cache_read"] += cr or 0
    dd["cache_write"] += cw or 0
    dd["cache_write_1h"] += cw1h
    dd["output"] += out or 0
    dd["calls"] += 1
    if "first_call_prompt" not in rec:
        rec["first_call_prompt"] = (inp or 0) + (cr or 0) + (cw or 0)
        rec["first_call_model"] = model
    mm = rec["models"].setdefault(model, {"input": 0, "cache_read": 0, "cache_write": 0, "cache_write_1h": 0, "output": 0, "reasoning": 0})
    mm["input"] += inp or 0
    mm["cache_read"] += cr or 0
    mm["cache_write"] += cw or 0
    mm["cache_write_1h"] += cw1h
    mm["output"] += out or 0
    mm["reasoning"] += reasoning or 0
    t = rec["totals"]
    t["input"] += inp or 0
    t["cache_read"] += cr or 0
    t["cache_write"] += cw or 0
    t["cache_write_1h"] += cw1h
    t["output"] += out or 0
    t["reasoning"] += reasoning or 0


def finish(rec):
    rec["totals"]["cost_usd"] = round(
        sum(cost_of(m, v["input"], v["cache_read"], v["cache_write"], v["output"], v["cache_write_1h"]) for m, v in rec["models"].items()), 4
    )
    if rec["start"] and rec["end"]:
        try:
            a = datetime.fromisoformat(rec["start"])
            b = datetime.fromisoformat(rec["end"])
            rec["minutes"] = round((b - a).total_seconds() / 60, 1)
        except Exception:
            pass
    ws, name = classify_ws(rec["cwd"])
    rec["workspace_kind"], rec["workspace"] = ws, name
    rec["tool_calls"] = dict(sorted(rec["tool_calls"].items(), key=lambda kv: -kv[1])[:15])
    rec.setdefault("first_call_prompt", 0)
    rec["calls"] = rec.get("assistant_msgs", 0)
    rec["avg_prompt"] = round((rec["totals"]["input"] + rec["totals"]["cache_read"] + rec["totals"]["cache_write"]) / rec["calls"], 0) if rec["calls"] else 0
    return rec


# ---------------------------------------------------------------- claude


def parse_claude(path):
    sid = os.path.basename(path).rsplit(".", 1)[0]
    kind = "subagent" if "/subagents/" in path else "main"
    if "/subagents/" in path:
        sid = sid
        parent = os.path.basename(os.path.dirname(os.path.dirname(path)))
    else:
        parent = None
    rec = base_record("claude", path, sid, kind)
    if parent:
        rec["notes"].append(f"parent:{parent}")
    seen = set()
    tool_seen = set()
    meta_blob = []
    title = None
    ts_min = ts_max = None
    compact = 0
    for line in open(path, "r", errors="replace"):
        if line.startswith('{"type":"api-request'):
            continue
        d = loads(line)
        if not d:
            continue
        ts = d.get("timestamp")
        if isinstance(ts, str):
            ts_min = ts if ts_min is None or ts < ts_min else ts_min
            ts_max = ts if ts_max is None or ts > ts_max else ts_max
        t = d.get("type")
        if t == "agent-name" and d.get("agentName"):
            title = title or d["agentName"]
        elif t == "custom-title" and d.get("customTitle"):
            title = d["customTitle"]
        elif t == "ai-title" and d.get("aiTitle") and not title:
            title = d["aiTitle"]
        in_window = bool(ts) and ts >= SINCE_ISO
        if t == "assistant":
            msg = d.get("message") or {}
            model = msg.get("model") or ""
            mid = msg.get("id")
            if not in_window:
                continue
            if model == "<synthetic>":
                continue
            if mid and mid in seen:
                pass  # streaming duplicate: usage counted once
            else:
                if mid:
                    seen.add(mid)
                u = msg.get("usage") or {}
                cc = u.get("cache_creation") or {}
                cw = u.get("cache_creation_input_tokens")
                if cw is None:
                    cw = cc.get("ephemeral_5m_input_tokens", 0) + cc.get("ephemeral_1h_input_tokens", 0)
                cw1h = cc.get("ephemeral_1h_input_tokens") or 0
                bump(
                    rec,
                    model,
                    day=_day(ts),
                    inp=u.get("input_tokens", 0),
                    cr=u.get("cache_read_input_tokens", 0),
                    cw=cw,
                    cw1h=cw1h,
                    out=u.get("output_tokens", 0),
                    reasoning=((u.get("output_tokens_details") or {}).get("thinking_tokens") or 0),
                )
                rec["assistant_msgs"] += 1
            for b in msg.get("content") or []:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    tid = b.get("id")
                    if tid in tool_seen:
                        continue
                    tool_seen.add(tid)
                    rec["tool_calls"][b.get("name", "?")] = rec["tool_calls"].get(b.get("name", "?"), 0) + 1
        elif t == "user":
            if d.get("isCompactSummary"):
                compact += 1
            msg = d.get("message") or {}
            content = msg.get("content")
            if isinstance(content, list):
                for b in content:
                    if isinstance(b, dict) and b.get("type") == "tool_result":
                        rec["tool_output_chars"] += len(json.dumps(b.get("content")) if not isinstance(b.get("content"), str) else b["content"])
            txt = text_of(content)
            has_tool_result = isinstance(content, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content)
            if txt and not has_tool_result and not d.get("isCompactSummary") and len(meta_blob) < 400:
                marked = mark_lines(txt)
                if marked:
                    meta_blob.extend(marked)
                elif len(meta_blob) < 6:
                    meta_blob.append(txt[:4000])
            if not d.get("isSidechain") and txt and not has_tool_result and not d.get("isCompactSummary") and d.get("userType") != "internal":
                rec["user_turns"] += 1
            if d.get("cwd") and not rec["cwd"]:
                rec["cwd"] = d["cwd"]
        elif t == "attachment" and d.get("cwd") and not rec["cwd"]:
            rec["cwd"] = d["cwd"]
        if d.get("cwd") and not rec["cwd"]:
            rec["cwd"] = d["cwd"]
    rec["compactions"] = compact
    rec["start"], rec["end"] = ts_min, ts_max
    rec["title"] = title
    rec["meta"] = parse_meta("\n".join(meta_blob))
    if not rec["cwd"] and parent:
        ppath = os.path.join(os.path.dirname(os.path.dirname(path)), f"{parent}.jsonl")
        if os.path.exists(ppath):
            with open(ppath, "r", errors="replace") as fh:
                for line in fh:
                    d = loads(line)
                    if d and d.get("cwd"):
                        rec["cwd"] = d["cwd"]
                        break
    if not rec["cwd"]:
        proj = os.path.basename(os.path.dirname(path))
        if "/subagents/" in path:
            proj = os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(path))))
        rec["cwd"] = proj.replace("-", "/", 1) if proj.startswith("-") else proj
    return finish(rec)


# ---------------------------------------------------------------- pi


def parse_pi(path):
    sid = os.path.basename(path).rsplit(".", 1)[0].split("_")[-1]
    rec = base_record("pi", path, sid, "main")
    meta_blob = []
    ts_min = ts_max = None
    last_model = ""
    tool_seen = set()
    for line in open(path, "r", errors="replace"):
        d = loads(line)
        if not d:
            continue
        t = d.get("type")
        if t == "session":
            rec["cwd"] = d.get("cwd")
            ts_min = d.get("timestamp") or ts_min
        elif t == "model_change":
            last_model = d.get("modelId") or last_model
        elif t == "message":
            m = d.get("message") or {}
            role = m.get("role")
            ts = d.get("timestamp")
            if isinstance(ts, str):
                ts_min = ts if ts_min is None or ts < ts_min else ts_min
                ts_max = ts if ts_max is None or ts > ts_max else ts_max
            in_window = bool(ts) and ts >= SINCE_ISO
            if role == "assistant" and in_window:
                model = m.get("model") or last_model
                u = m.get("usage") or {}
                bump(
                    rec,
                    model,
                    day=_day(ts),
                    inp=u.get("input", 0),
                    cr=u.get("cacheRead", 0),
                    cw=u.get("cacheWrite", 0),
                    out=u.get("output", 0),
                    reasoning=u.get("reasoning", 0),
                )
                rec["assistant_msgs"] += 1
                for b in m.get("content") or []:
                    if isinstance(b, dict) and b.get("type") == "toolCall":
                        tid = b.get("id")
                        if tid in tool_seen:
                            continue
                        tool_seen.add(tid)
                        n = b.get("name", "?")
                        rec["tool_calls"][n] = rec["tool_calls"].get(n, 0) + 1
            elif role == "user":
                txt = text_of(m.get("content"))
                if txt and len(meta_blob) < 400:
                    marked = mark_lines(txt)
                    if marked:
                        meta_blob.extend(marked)
                    elif len(meta_blob) < 6:
                        meta_blob.append(txt[:4000])
                rec["user_turns"] += 1
            elif role == "toolResult" and in_window:
                txt = text_of(m.get("content"))
                rec["tool_output_chars"] += len(txt)
        elif t in ("compaction", "summary"):
            rec["compactions"] += 1
    rec["start"], rec["end"] = ts_min, ts_max
    rec["meta"] = parse_meta("\n".join(meta_blob))
    return finish(rec)


# ---------------------------------------------------------------- codex


def parse_codex(path):
    rec = base_record("codex", path, os.path.basename(path).replace("rollout-", "").rsplit("-", 5)[0], "main")
    sid = None
    meta_blob = []
    ts_min = ts_max = None
    last_model = ""
    responses = set()
    seen_tokens = {}
    rate_limits = []
    max_context = 0
    tool_seen = set()
    for line in open(path, "r", errors="replace"):
        if '"session_meta"' in line:
            d = loads(line)
            p = (d or {}).get("payload") or {}
            sid = p.get("id") or sid
            rec["cwd"] = p.get("cwd") or rec["cwd"]
            rec["kind"] = "exec" if (p.get("source") == "exec" or p.get("originator") == "codex_exec") else "main"
            rec["notes"].append(f"originator:{p.get('originator')} source:{p.get('source')} thread_source:{p.get('thread_source')}")
            ts_min = p.get("timestamp") or ts_min
            git = p.get("git") or {}
            if git.get("branch"):
                rec["notes"].append(f"branch:{git['branch']}")
            continue
        if '"turn_context"' in line:
            d = loads(line)
            p = (d or {}).get("payload") or {}
            last_model = p.get("model") or last_model
            if p.get("cwd") and not rec["cwd"]:
                rec["cwd"] = p["cwd"]
            continue
        if '"token_usage_record"' in line:
            d = loads(line)
            ts = d.get("timestamp")
            if not (isinstance(ts, str) and ts >= SINCE_ISO):
                continue
            p = (d or {}).get("payload") or {}
            rid = p.get("response_id")
            if rid and rid in responses:
                continue
            if rid:
                responses.add(rid)
            u = p.get("usage") or {}
            _cached = u.get("cached_input_tokens", 0) or 0
            _cw = u.get("cache_write_input_tokens", 0) or 0
            bump(
                rec,
                last_model,
                day=_day(ts),
                inp=max((u.get("input_tokens", 0) or 0) - _cached - _cw, 0),
                cr=_cached,
                cw=u.get("cache_write_input_tokens", 0),
                out=u.get("output_tokens", 0),
                reasoning=u.get("reasoning_output_tokens", 0),
            )
            rec["assistant_msgs"] += 1
            t = (p.get("thread_token_usage") or {}).get("total_tokens") or 0
            max_context = max(max_context, t)
            if isinstance(p.get("timestamp"), str):
                ts2 = p["timestamp"]
                ts_min = ts2 if ts_min is None or ts2 < ts_min else ts_min
                ts_max = ts2 if ts_max is None or ts2 > ts_max else ts_max
            continue
        if '"token_count"' in line:
            d = loads(line)
            p = (d or {}).get("payload") or {}
            rl = p.get("rate_limits")
            if rl:
                pr = rl.get("primary") or {}
                se = rl.get("secondary") or {}
                rate_limits.append(
                    {
                        "ts": d.get("timestamp"),
                        "primary_pct": pr.get("used_percent"),
                        "primary_window_min": pr.get("window_minutes"),
                        "secondary_pct": se.get("used_percent"),
                        "secondary_window_min": se.get("window_minutes"),
                        "credits": (rl.get("credits") or {}).get("has_credits"),
                    }
                )
            cy = (p.get("info") or {}).get("total_token_usage") or {}
            if cy:
                max_context = max(max_context, cy.get("total_tokens") or 0)
            continue
        if 'response_item' not in line and 'compacted' not in line and 'event_msg' not in line:
            continue
        d = loads(line)
        p = (d or {}).get("payload") or {}
        pt = p.get("type")
        ts = d.get("timestamp")
        if isinstance(ts, str):
            if ts < SINCE_ISO:
                continue
            ts_min = ts if ts_min is None or ts < ts_min else ts_min
            ts_max = ts if ts_max is None or ts > ts_max else ts_max
        if pt == "message" and p.get("role") == "user":
            txt = text_of(p.get("content"))
            if txt and len(meta_blob) < 400:
                marked = mark_lines(txt)
                if marked:
                    meta_blob.extend(marked)
                elif len(meta_blob) < 6:
                    meta_blob.append(txt[:4000])
            rec["user_turns"] += 1
        elif pt == "function_call" or pt == "custom_tool_call":
            tid = p.get("call_id") or p.get("id")
            if tid not in tool_seen:
                tool_seen.add(tid)
                n = p.get("name", "?")
                rec["tool_calls"][n] = rec["tool_calls"].get(n, 0) + 1
        elif pt == "function_call_output" or pt == "custom_tool_call_output":
            o = p.get("output")
            rec["tool_output_chars"] += len(o if isinstance(o, str) else json.dumps(o))
        elif pt == "agent_message":
            rec["assistant_msgs"] += 0
        elif d.get("type") == "compacted" or pt == "compacted":
            rec["compactions"] += 1
        elif pt == "context_compacted":
            rec["compactions"] += 1
    if sid:
        rec["session_id"] = sid
    rec["start"], rec["end"] = ts_min, ts_max
    rec["meta"] = parse_meta("\n".join(meta_blob))
    if rate_limits:
        first, last = rate_limits[0], rate_limits[-1]
        rec["meta"]["rate_limit_first"] = first
        rec["meta"]["rate_limit_last"] = last
        rec["meta"]["rate_limit_samples"] = len(rate_limits)
        pmax = max([r["primary_pct"] or 0 for r in rate_limits])
        smax = max([r["secondary_pct"] or 0 for r in rate_limits])
        rec["meta"]["primary_pct_max"] = pmax
        rec["meta"]["secondary_pct_max"] = smax
    rec["meta"]["thread_total_tokens_max"] = max_context
    return finish(rec)


# ---------------------------------------------------------------- agy


def parse_agy(path):
    sid = os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(path))))
    rec = base_record("agy", path, sid, "main")
    meta_blob = []
    ts_min = ts_max = None
    for line in open(path, "r", errors="replace"):
        if '"PLANNER_RESPONSE"' not in line and '"USER_INPUT"' not in line:
            continue
        d = loads(line) or {}
        ts = d.get("created_at")
        if d.get("type") == "USER_INPUT":
            meta_blob.extend(mark_lines(text_of(d.get("content"))))
        elif d.get("type") == "PLANNER_RESPONSE" and isinstance(ts, str) and ts >= SINCE_ISO:
            # these logs count cache_read_tokens apart from input_tokens
            bump(
                rec,
                d.get("model"),
                day=_day(ts),
                inp=d.get("input_tokens", 0),
                cr=d.get("cache_read_tokens", 0),
                out=d.get("output_tokens", 0),
            )
            rec["assistant_msgs"] += 1
            ts_min = ts if ts_min is None or ts < ts_min else ts_min
            ts_max = ts if ts_max is None or ts > ts_max else ts_max
    if not rec["models"]:
        return None
    rec["start"], rec["end"] = ts_min, ts_max
    rec["meta"] = parse_meta("\n".join(meta_blob))
    return finish(rec)


def parse_one(item):
    harness, path = item
    try:
        if harness == "claude":
            return parse_claude(path)
        if harness == "pi":
            return parse_pi(path)
        if harness == "codex":
            return parse_codex(path)
        if harness == "agy":
            return parse_agy(path)
    except Exception as e:  # pragma: no cover
        return {"harness": harness, "path": path, "error": repr(e)}
    return None


def in_window(path):
    try:
        return datetime.fromtimestamp(os.path.getmtime(path), timezone.utc) >= SINCE or _header_in_window(path)
    except OSError:
        return False


def _header_in_window(path):
    return True


def collect():
    jobs = []
    cdir = os.path.join(HOME, ".claude/projects")
    for p in glob(os.path.join(cdir, "*", "*.jsonl")):
        m = datetime.fromtimestamp(os.path.getmtime(p), timezone.utc)
        if m >= SINCE:
            jobs.append(("claude", p))
    for p in glob(os.path.join(cdir, "*", "*", "subagents", "*.jsonl")):
        m = datetime.fromtimestamp(os.path.getmtime(p), timezone.utc)
        if m >= SINCE:
            jobs.append(("claude", p))
    for p in glob(os.path.join(HOME, ".pi/agent/sessions", "*", "*.jsonl")):
        m = datetime.fromtimestamp(os.path.getmtime(p), timezone.utc)
        if m >= SINCE:
            jobs.append(("pi", p))
    for p in glob(os.path.join(HOME, ".codex/sessions", "*", "*", "*", "*.jsonl")):
        m = datetime.fromtimestamp(os.path.getmtime(p), timezone.utc)
        if m >= SINCE:
            jobs.append(("codex", p))
    for p in glob(os.path.join(HOME, ".gemini/antigravity-cli/brain", "*", ".system_generated/logs/transcript_full.jsonl")):
        m = datetime.fromtimestamp(os.path.getmtime(p), timezone.utc)
        if m >= SINCE:
            jobs.append(("agy", p))
    return jobs


def inside_repo(folder):
    """True when folder sits inside the Git checkout that holds this script."""
    for root in Path(__file__).resolve().parents:
        if (root / ".git").exists():
            return Path(folder).resolve().is_relative_to(root)
    return False


def main():
    if inside_repo(OUT_DIR):
        sys.exit("refusing: the output folder is inside the repository that holds this script")
    os.makedirs(OUT_DIR, exist_ok=True)
    jobs = collect()
    print(f"parsing {len(jobs)} session files since {SINCE.date()}", file=sys.stderr)
    records = []
    # fork, as the original script ran: spawn and forkserver re-run this module's top level in every worker
    with ProcessPoolExecutor(max_workers=min(12, os.cpu_count() or 4), mp_context=get_context("fork")) as ex:
        for r in ex.map(parse_one, jobs, chunksize=4):
            if not r:
                continue
            if r.get("error"):
                records.append(r)
                continue
            # keep only sessions whose activity overlaps the window
            end = r.get("end") or r.get("start")
            if end and end < SINCE.isoformat():
                continue
            records.append(r)
    idx = {}
    try:
        for line in open(os.path.join(HOME, ".codex/session_index.jsonl"), errors="replace"):
            d = loads(line)
            if d and d.get("id") and d.get("thread_name"):
                idx[d["id"]] = d["thread_name"]
    except Exception:
        pass
    for r in records:
        if r.get("error"):
            continue
        if r["harness"] == "claude" and r["kind"] == "subagent" and not r.get("title"):
            m = r["meta"]
            bits = [m.get("catalog_role"), m.get("agent_role") or m.get("native_agent_role")]
            r["title"] = " / ".join(b for b in bits if b) or None
        if r["harness"] == "codex":
            r["title"] = idx.get(r["session_id"]) or r.get("title")
    records.sort(key=lambda r: (r.get("harness") or "", r.get("end") or ""))
    with open(os.path.join(OUT_DIR, "sessions.jsonl"), "w") as fh:
        for r in records:
            fh.write(json.dumps(r) + "\n")

    agg = defaultdict(lambda: {"sessions": 0, "input": 0, "cache_read": 0, "cache_write": 0, "output": 0, "reasoning": 0, "cost_usd": 0.0, "tool_output_chars": 0})
    by_model = defaultdict(lambda: {"input": 0, "cache_read": 0, "cache_write": 0, "cache_write_1h": 0, "output": 0, "cost_usd": 0.0, "sessions": set()})
    by_ws = defaultdict(lambda: {"input": 0, "cache_read": 0, "cache_write": 0, "output": 0, "cost_usd": 0.0, "sessions": 0})
    for r in records:
        if r.get("error"):
            continue
        key = f"{r['harness']}:{r['workspace_kind']}"
        a = agg[key]
        a["sessions"] += 1
        a["tool_output_chars"] += r["tool_output_chars"]
        for f in ("input", "cache_read", "cache_write", "output", "reasoning", "cost_usd"):
            a[f] += r["totals"].get(f, 0)
        w = by_ws[(r["harness"], r["workspace_kind"])]
        w["sessions"] += 1
        for f in ("input", "cache_read", "cache_write", "output", "cost_usd"):
            w[f] += r["totals"].get(f, 0)
        for model, v in r["models"].items():
            b = by_model[(r["harness"], model)]
            for f in ("input", "cache_read", "cache_write", "cache_write_1h", "output"):
                b[f] += v[f]
            b["cost_usd"] += cost_of(model, v["input"], v["cache_read"], v["cache_write"], v["output"], v["cache_write_1h"])
            b["sessions"].add(r["path"])
    by_day = defaultdict(lambda: {"input": 0, "cache_read": 0, "cache_write": 0, "cache_write_1h": 0, "output": 0, "calls": 0, "cost_usd": 0.0})
    for r in records:
        if r.get("error"):
            continue
        for day, models in (r.get("by_day") or {}).items():
            for model, v in models.items():
                b = by_day[f"{day}|{r['harness']}|{r['kind']}|{model}"]
                for f in ("input", "cache_read", "cache_write", "cache_write_1h", "output", "calls"):
                    b[f] += v[f]
                b["cost_usd"] += cost_of(model, v["input"], v["cache_read"], v["cache_write"], v["output"], v["cache_write_1h"])
    rollup = {
        "since": SINCE.isoformat(),
        "by_day_harness_kind_model": dict(sorted(by_day.items())),
        "by_harness_workspace": {k: v for k, v in sorted(agg.items())},
        "by_workspace": {f"{h}:{w}": v for (h, w), v in sorted(by_ws.items())},
        "by_model": {
            f"{h}:{m}": {**{k: v for k, v in b.items() if k != "sessions"}, "sessions": len(b["sessions"])}
            for (h, m), b in sorted(by_model.items(), key=lambda kv: -kv[1]["cost_usd"])
        },
        "session_count": len([r for r in records if not r.get("error")]),
        "errors": [r for r in records if r.get("error")],
    }
    with open(os.path.join(OUT_DIR, "rollup.json"), "w") as fh:
        json.dump(rollup, fh, indent=1)
    print(json.dumps({k: {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items()} for k, v in rollup["by_harness_workspace"].items()}, indent=1))


if __name__ == "__main__":
    main()
