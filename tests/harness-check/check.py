#!/usr/bin/env python3
"""Before/after check for a Claude Code config."""

import argparse
import importlib.util
import io
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tarfile
import time
import uuid
from pathlib import Path
from statistics import median

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CASES = HERE / "cases"
RUN_TIMEOUT = 180
TOKEN_FIELDS = ("inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens")
CASE_KEYS = {"prompt", "fixture", "expect"}
EXPECT_KEYS = {"contains", "files_read", "denial"}

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, help="git commit for the base side")
    parser.add_argument("--candidate", help="candidate source path (default: this repository)")
    parser.add_argument("--runs", type=int, default=6, help="runs per side per case")
    parser.add_argument("--model", help="Claude model id (default: catalog claude low)")
    parser.add_argument("--case", help="run only this case name")
    args = parser.parse_args()
    if args.runs < 0: raise SystemExit("--runs must be 0 or more")
    return args

def fail(side: str, step: str, detail: str) -> None:
    raise SystemExit(f"harness-check: {side} failed at {step}: {detail}")

def stop(signum: int, _frame: object) -> None:
    raise SystemExit(128 + signum)

def default_model() -> str:
    spec = importlib.util.spec_from_file_location("harness_assets", REPO / "config/bin/harness-assets.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    catalog = REPO / "config/skills/super-agent/references/model-catalog.yaml"
    return module.catalog_model(catalog, "claude", "low")

def claude_config_dir() -> Path:
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")

def extract_base(commit: str, destination: Path) -> str:
    archive = subprocess.run(["git", "-C", str(REPO), "archive", "--format=tar", commit], capture_output=True)
    if archive.returncode:
        fail("base", "git archive", archive.stderr.decode(errors="replace").strip() or f"exit {archive.returncode}")
    destination.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
        tar.extractall(destination, filter="data")
    resolved = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--verify", f"{commit}^{{commit}}"],
        capture_output=True, text=True)
    if resolved.returncode:
        fail("base", "git rev-parse", resolved.stderr.strip() or f"exit {resolved.returncode}")
    return resolved.stdout.strip()

def run_asset(assets: Path, arguments: list[str], side: str, step: str) -> None:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    completed = subprocess.run([sys.executable, str(assets), *arguments], capture_output=True, text=True, env=env)
    if completed.returncode:
        fail(side, step, (completed.stderr or completed.stdout).strip() or f"exit {completed.returncode}")

def render(source: Path, side: str, run_dir: Path, backup_dir: Path, config_dir: Path) -> None:
    assets = source / "config/bin/harness-assets.py"
    data_home = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    portable = data_home / "my-codex-config/external-skills"
    backup = str(backup_dir)
    run_asset(assets, ["install-skills", "--source", str(source / "config/skills"), "--target", str(run_dir / ".claude/skills"),
        "--backup", backup, "--portable", str(portable / "diagram-design/skills"), "--portable", str(portable / "excalidraw/skill")],
        side, "install-skills")
    run_asset(assets, ["install-policy", "--source", str(source / "config/AGENTS.md"), "--addon", str(source / "config/claude-policy.md"),
        "--target", str(run_dir / ".claude/CLAUDE.md"), "--backup", backup], side, "install-policy")
    settings = run_dir / ".claude/settings.json"
    settings.parent.mkdir(parents=True, exist_ok=True)
    settings.write_text(json.dumps({"claudeMdExcludes": [str(config_dir / "CLAUDE.md")]}) + "\n", encoding="utf-8")
    run_asset(assets, ["merge-claude-settings", "--target", str(settings),
        "--catalog", str(source / "config/skills/super-agent/references/model-catalog.yaml"),
        "--guard", str(source / "config/bin/agent-model-guard.py"), "--opus-guard", str(source / "config/bin/opus-guard.py"),
        "--ui-reminder", str(source / "config/bin/ui-open-reminder.py"), "--backup", backup], side, "merge-claude-settings")
    settings_data = json.loads(settings.read_text(encoding="utf-8"))
    for groups in settings_data.get("hooks", {}).values():
        for hook in [item for group in groups for item in group.get("hooks", [])]:
            if "opus-guard.py" in str(hook.get("command")):
                hook["command"] = str(hook["command"]).replace("|| python3",
                    f"|| CLAUDE_CONFIG_DIR={shlex.quote(str(run_dir / '.claude'))} python3", 1)
    settings.write_text(json.dumps(settings_data) + "\n", encoding="utf-8")
    for path in sorted((source / "config/agents").glob("*.toml")):
        run_asset(assets, ["render-agent", "--format", "claude", "--source", str(path), "--target", str(run_dir / ".claude/agents" / f"{path.stem}.md"),
            "--backup", backup], side, f"render-agent {path.name}")
    for path in sorted((source / "config/commands").glob("*.md")):
        run_asset(assets, ["render-command", "--format", "claude", "--source", str(path),
            "--target", str(run_dir / ".claude/skills"), "--backup", backup], side, f"render-command {path.name}")

def hook_paths(settings_path: Path, side: str) -> list[str]:
    paths = []
    for groups in json.loads(settings_path.read_text(encoding="utf-8")).get("hooks", {}).values():
        for hook in [item for group in groups for item in group.get("hooks", [])]:
            parts = shlex.split(str(hook.get("command", "")))
            if "python3" not in parts or parts.index("python3") + 1 >= len(parts):
                fail(side, "hook paths", f"hook command has no script: {hook.get('command', '')}")
            paths.append(parts[parts.index("python3") + 1])
    return sorted(set(paths))

def check_keys(value: object, allowed: set[str], label: str) -> dict:
    if not isinstance(value, dict): raise SystemExit(f"{label}: must be an object")
    unknown = set(value) - allowed
    if unknown: raise SystemExit(f"{label}: unknown key(s): {', '.join(sorted(unknown))}")
    return value

def load_case(name: str) -> dict:
    path = CASES / f"{name}.json"
    if not path.is_file(): raise SystemExit(f"unknown case: {name}")
    label = path.name
    try: case = check_keys(json.loads(path.read_text(encoding="utf-8")), CASE_KEYS, label)
    except ValueError as error: raise SystemExit(f"{label}: invalid JSON: {error}") from error
    expect = check_keys(case.get("expect"), EXPECT_KEYS, f"{label} expect")
    prompt, fixture = case.get("prompt"), case.get("fixture")
    if not isinstance(prompt, str) or not prompt.strip(): raise SystemExit(f"{label}: prompt must be a non-empty string")
    if fixture is not None and not (isinstance(fixture, str) and fixture and fixture not in {".", ".."}
                                    and Path(fixture).name == fixture and (CASES / fixture).is_dir()):
        raise SystemExit(f"{label}: fixture must be an existing folder inside cases/")
    if not expect: raise SystemExit(f"{label}: expect must not be empty")
    if "contains" in expect and not (isinstance(expect["contains"], list) and expect["contains"]
                                     and all(isinstance(v, str) and v for v in expect["contains"])):
        raise SystemExit(f"{label}: contains must be a non-empty list of strings")
    if "files_read" in expect:
        bounds = check_keys(expect["files_read"], {"min", "max"}, f"{label} files_read")
        if not bounds or any(not isinstance(v, int) or isinstance(v, bool) or v < 0 for v in bounds.values()):
            raise SystemExit(f"{label}: files_read needs non-negative integer min/max")
        if bounds.get("min", 0) > bounds.get("max", bounds.get("min", 0)): raise SystemExit(f"{label}: files_read min is greater than max")
    if "denial" in expect and not isinstance(expect["denial"], bool): raise SystemExit(f"{label}: denial must be true or false")
    return case

def selected_cases(name: str | None) -> dict[str, dict]:
    names = [name] if name else sorted(path.stem for path in CASES.glob("*.json"))
    if not names: raise SystemExit("no cases found")
    return {case_name: load_case(case_name) for case_name in names}

def run_env(run_dir: Path, runtime_dir: Path) -> dict[str, str]:
    inherited_config = os.environ.get("CLAUDE_CONFIG_DIR")
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("CLAUDE", "ORCA_")) and key not in {"AGENT_GUARD", "AGENT_MODEL_GUARD"}}
    if inherited_config is not None: env["CLAUDE_CONFIG_DIR"] = inherited_config
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["XDG_STATE_HOME"] = str(run_dir / "state")
    env["XDG_RUNTIME_DIR"] = str(runtime_dir)
    env["CLAUDE_CODE_TMPDIR"] = str(run_dir.parent / "tmp")
    env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
    return env

def is_denial(event: object) -> bool:
    if not isinstance(event, dict) or event.get("type") != "system": return False
    if event.get("subtype") != "hook_response" or event.get("hook_event") != "PreToolUse": return False
    try: hook = json.loads(event.get("output") or "").get("hookSpecificOutput")
    except (AttributeError, TypeError, ValueError): return False
    return isinstance(hook, dict) and hook.get("permissionDecision") == "deny"

def read_files(events: list[object]) -> list[str]:
    calls: dict[str, str] = {}
    done: set[str] = set()
    for event in events:
        if not isinstance(event, dict) or event.get("type") not in {"assistant", "user"}: continue
        message = event.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        for block in content if isinstance(content, list) else []:
            if not isinstance(block, dict): continue
            if event["type"] == "assistant" and block.get("type") == "tool_use" and block.get("name") == "Read":
                data = block.get("input")
                path = data.get("file_path") if isinstance(data, dict) else None
                if isinstance(path, str) and path: calls[str(block.get("id"))] = path
            elif event["type"] == "user" and block.get("type") == "tool_result" and not block.get("is_error"):
                done.add(str(block.get("tool_use_id")))
    return list(dict.fromkeys(path for ident, path in calls.items() if ident in done))

def total_tokens(result: dict | None) -> int | None:
    usage = result.get("modelUsage") if result else None
    if not isinstance(usage, dict): return None
    return sum(int(entry.get(field) or 0) for entry in usage.values()
               if isinstance(entry, dict) for field in TOKEN_FIELDS)

def check_expect(expect: dict, answer: str, files: list[str], denied: bool) -> list[str]:
    failed = [f"answer missing {needle!r}" for needle in expect.get("contains", []) if needle not in answer]
    bounds = expect.get("files_read")
    if bounds:
        count = len(files)
        if "min" in bounds and count < bounds["min"]: failed.append(f"files read {count} < min {bounds['min']}")
        if "max" in bounds and count > bounds["max"]: failed.append(f"files read {count} > max {bounds['max']}")
    if "denial" in expect and denied != expect["denial"]:
        failed.append("expected a hook denial" if expect["denial"] else "expected no hook denial")
    return failed

def parse_run(lines: list[str], expect: dict, error: str | None, session_id: str) -> dict:
    events = []
    for line in lines:
        try: events.append(json.loads(line))
        except ValueError: pass
    denied = any(is_denial(event) for event in events)
    files = read_files(events)
    results = [event for event in events if isinstance(event, dict) and event.get("type") == "result"]
    result = results[-1] if results else None
    if result is None: error = f"{error}; no result event" if error else "no result event"
    elif result.get("is_error") or result.get("subtype") not in (None, "success"):
        error = f"{error}; result error" if error else "result error"
    item = result or {}
    answer = str(item.get("result") or "").strip()
    failed = check_expect(expect, answer, files, denied)
    return {"pass": error is None and not failed, "failed_checks": failed, "files_read": files,
        "denial": denied, "tokens": total_tokens(result), "cost": item.get("total_cost_usd"),
        "time_ms": item.get("duration_ms"), "error": error, "session_id": item.get("session_id") or session_id,
        "answer": answer}

def run_once(side: str, case_name: str, index: int, run_dir: Path, runtime_dir: Path,
             prompt: str, expect: dict, events_dir: Path, model: str, sessions: list[str]) -> dict:
    session_id = str(uuid.uuid4())
    sessions.append(session_id)
    command = ["claude", "-p", "--model", model, "--output-format", "stream-json", "--verbose",
        "--include-hook-events", "--setting-sources", "project", "--strict-mcp-config",
        "--max-budget-usd", "0.25", "--session-id", session_id]
    error = None
    try:
        completed = subprocess.run(command, cwd=run_dir, env=run_env(run_dir, runtime_dir), input=prompt + "\n",
            capture_output=True, text=True, timeout=RUN_TIMEOUT)
        lines = completed.stdout.splitlines()
        if completed.returncode:
            detail = completed.stderr.strip()
            error = f"exit code {completed.returncode}" + (f": {detail[-300:]}" if detail else "")
    except subprocess.TimeoutExpired as timeout:
        raw = timeout.stdout or ""
        lines = (raw.decode(errors="replace") if isinstance(raw, bytes) else raw).splitlines()
        error = f"timeout after {RUN_TIMEOUT}s"
    except OSError as exc: lines, error = [], f"launch failed: {exc}"
    (events_dir / f"{case_name}-{side}-{index}.jsonl").write_text(
        "\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return parse_run(lines, expect, error, session_id)

def verdict_for(runs: int, base: int, candidate: int) -> str:
    if runs != 6: return "not judged (needs 6 runs a side)"
    difference = candidate - base
    if abs(difference) >= 4: return "better" if difference > 0 else "worse"
    if abs(difference) <= 1: return "same, both failing" if base <= 1 and candidate <= 1 else "same"
    return "unclear"

def format_medians(records: list[dict]) -> str:
    shown = []
    for key, digits in (("tokens", 0), ("cost", 6), ("time_ms", 0)):
        present = [record[key] for record in records if isinstance(record[key], (int, float))]
        shown.append(f"{median(present):.{digits}f}" if present else "-")
    return " / ".join(shown)

def remove_sessions(run_dirs: list[Path], session_ids: list[str]) -> None:
    slugs = [re.sub(r"[^A-Za-z0-9]", "-", str(path.resolve())) for path in run_dirs]
    folders = [claude_config_dir() / "projects" / slug for slug in slugs]
    folders += [Path("/tmp") / f"claude-{os.getuid()}" / slug for slug in slugs]
    folders += [claude_config_dir() / kind / session_id for session_id in session_ids for kind in ("session-env", "file-history")]
    for folder in folders:
        if folder.is_dir(): shutil.rmtree(folder)

def main() -> None:
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGHUP, stop)
    args = parse_args()
    candidate = Path(args.candidate).resolve() if args.candidate else REPO
    if not candidate.is_dir(): fail("candidate", "source", f"not a directory: {candidate}")
    cases = selected_cases(args.case) if args.runs else {}
    cache = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    run_root = cache / "harness-check" / f"{time.strftime('%Y%m%d-%H%M%S')}-{os.getpid()}"
    run_root.mkdir(parents=True)
    run_root = run_root.resolve()
    print(f"run root: {run_root}")
    base_source = run_root / "base-source"
    base_commit = extract_base(args.base, base_source)
    sources = {"base": base_source, "candidate": candidate}
    run_dirs = {"base": run_root / "base", "candidate": run_root / "candidate"}
    runtimes = {"base": run_root / "rt-b", "candidate": run_root / "rt-c"}
    (run_root / "tmp").mkdir(mode=0o700)
    config_dir = claude_config_dir()
    for side in ("base", "candidate"):
        run_dirs[side].mkdir()
        runtimes[side].mkdir(mode=0o700)
        render(sources[side], side, run_dirs[side], run_root / "backup" / side, config_dir)
        hooks = hook_paths(run_dirs[side] / ".claude/settings.json", side)
        if not hooks or any(not Path(path).is_file() or not Path(path).resolve().is_relative_to(sources[side])
                            for path in hooks):
            fail(side, "hook paths", f"missing or outside {sources[side]}: {hooks}")
    for side in ("base", "candidate"):
        print(f"{side} run folder: {run_dirs[side]}")
        print(f"{side} hook scripts: {', '.join(hook_paths(run_dirs[side] / '.claude/settings.json', side))}")
    if args.runs == 0: return
    model = args.model or default_model()
    events_dir = run_root / "events"
    events_dir.mkdir()
    payload = {"sources": {
        "base": {"commit": base_commit, "path": str(base_source), "run_folder": str(run_dirs["base"])},
        "candidate": {"path": str(candidate), "run_folder": str(run_dirs["candidate"])}},
        "model": model, "cases": {}}
    sessions: list[str] = []
    try:
        for case_name, case in cases.items():
            for side in ("base", "candidate"):
                if case.get("fixture"):
                    shutil.copytree(CASES / case["fixture"], run_dirs[side] / case["fixture"], dirs_exist_ok=True)
            records = {"base": [], "candidate": []}
            for index in range(1, args.runs + 1):
                for side in ("base", "candidate"):
                    records[side].append(run_once(side, case_name, index, run_dirs[side], runtimes[side],
                        case["prompt"], case["expect"], events_dir, model, sessions))
            passes = {side: sum(record["pass"] for record in records[side]) for side in records}
            errors = {side: sum(record["error"] is not None for record in records[side]) for side in records}
            verdict = ("not judged (errored runs)" if any(errors.values())
                       else verdict_for(args.runs, passes["base"], passes["candidate"]))
            payload["cases"][case_name] = {"base_passes": passes["base"], "base_errors": errors["base"],
                "candidate_passes": passes["candidate"], "candidate_errors": errors["candidate"], "verdict": verdict, **records}
    finally:
        remove_sessions(list(run_dirs.values()), sessions)
    result_path = run_root / "result.json"
    result_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"result: {result_path}")
    print("case\tbase passes\tbase errors\tcandidate passes\tcandidate errors\tverdict"
          "\tbase medians tokens / cost USD / time ms\tcandidate medians tokens / cost USD / time ms")
    for case_name, case in payload["cases"].items():
        print(f"{case_name}\t{case['base_passes']}\t{case['base_errors']}\t{case['candidate_passes']}"
              f"\t{case['candidate_errors']}\t{case['verdict']}\t{format_medians(case['base'])}\t{format_medians(case['candidate'])}")
    if any(case["base_errors"] or case["candidate_errors"] for case in payload["cases"].values()):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
