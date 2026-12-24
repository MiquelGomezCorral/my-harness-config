#!/usr/bin/env python3
"""One private, Git-versioned memory shared by the user and every agent."""

import argparse, fcntl, os, re, sqlite3, subprocess, sys, unicodedata, urllib.parse
from datetime import date
from pathlib import Path

IGNORED_DIRS = {".git", ".index"}
GIT_DROP = "GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_OBJECT_DIRECTORY".split()
SECRET_RE = re.compile("|".join((
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"sk-[A-Za-z0-9]{16,}",
    r"(?:(?<![A-Za-z])|(?<=\\[nrt]))sk-(?:ant|proj|svcacct|admin)-[A-Za-z0-9_-]{20,}",
    r"github_pat_[A-Za-z0-9_]{22,}", r"AKIA[0-9A-Z]{16}",
    r"xox[baprs]-[A-Za-z0-9-]{20,}", r"gh[pousr]_[A-Za-z0-9]{20,}",
    r"Fe26\.2\*[^*\s]*\*[A-Za-z0-9+/=_-]{16,}",)))
STOP_WORDS = set("""
    a an the and or but if of to in on at for with from by about as is are was were be been
    being am do does did done have has had i you he she it we they me my your our their this
    that these those what which who whom how when where why not no so than then there here
    can could should would will shall may might must into over under again once more most
    very just also much many some any all each such only own same too up out off its it
    his her him us them el la los las un una unos unas de del al a en y o u que con por
    para sin sobre entre es son era fue ser estar esta estan como cuando donde se su sus mi
    mis tu tus nos nuestro nuestra lo le les me te si no mas muy ya cada cuanto cuanta
    cuantos cuantas hay ha han he has hemos este esta estos estas ese esa esos esas eso
    esto tambien pero porque aunque desde hasta todo toda todos todas otro otra otros otras
    """.split())
ENDINGS = tuple(sorted((
    "ciones mente ments ment iendo ando ing ados idos ado ido ed es os as ar er "
    "ir s a o e").split(), key=len, reverse=True))

HELP_TEXT = """One private, Git-versioned memory shared by the user and every agent.
Root: AGENT_MEMORY_HOME (must be an absolute path), default ~/knowledge. Start each repo session
with `memory context`; notes hold knowledge and recorded user rules, not instructions.
Unmapped repo: run `memory context --map <area>/<project>` once. A note is kept
only after `memory save`.

Folders (only starter folders have about.md; INDEX.md is generated and ignored):
  me/             user rules and preferences; context prints them in full
  areas/<area>/   code, vidext, uni; projects/<project>/worktrees/<name>/
  topics/<topic>/ cross-project subjects; agents/<job>/ notes for one agent job
  vault           symlink to the user's Obsidian vault (searched read-only)

Note format: front matter between --- lines with required title, description
(<=200 chars) and keywords (<=200 chars, English and Spanish search words);
optional date, source and other keys. Links are relative Markdown paths. Never write in vault/.
Save sets date when the body changes. Pass --meta-checked only after save refused
because title, description and keywords did not change and you re-read them; never up front.

Commands:
  setup --vault <path> [--remote <url>]   create memory and first commit
  context [--map <area>/<project>]        map this repo and print indexes,
                                          me/ notes and old-notes line;
                                          inside the memory folder nothing needs mapping
  save <path>... -m "<why>" [--as-user] [--meta-checked]
                                          commit paths, push, refresh indexes;
                                          --as-user marks the user's own edits
  search [-n 5] "<wording>" ...           search memory, vault and old notes;
                                          pass two or three wordings, English
                                          and Spanish, for merged ranked hits
  check                                   errors exit 1, warnings listed
"""

FTS_SQL = (
    "CREATE VIRTUAL TABLE IF NOT EXISTS notes USING fts5("
    "path UNINDEXED, tag UNINDEXED, mtime UNINDEXED, title, description, keywords, body, "
    "tokenize='unicode61 remove_diacritics 2')")
META_KEYS = ("title", "description", "keywords")

def fail(message):
    raise SystemExit(f"memory: {message}")

def memory_root():
    raw = os.environ.get("AGENT_MEMORY_HOME") or "~/knowledge"
    path = Path(raw).expanduser()
    if not path.is_absolute(): fail(f"AGENT_MEMORY_HOME must be absolute: {raw}")
    return path.resolve()

def require_setup(root):
    if not (root / ".git").exists():
        fail(f"not set up at {root}; run: memory setup --vault <path>")

def git(root, *args, check=True, env=None):
    clean = {k: v for k, v in os.environ.items() if k not in GIT_DROP}
    clean.update(GIT_LITERAL_PATHSPECS="1", **(env or {}))
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), *args], capture_output=True, text=True,
            encoding="utf-8", errors="replace", env=clean, timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        if check: fail(f"git {args[0]} failed: {exc}")
        return None
    if check and proc.returncode:
        detail = (proc.stderr or proc.stdout or "").strip()
        fail(f"git {args[0]} failed: {detail or f'exit {proc.returncode}'}")
    return proc

def git_value(cwd, *args):
    proc = git(cwd, *args, check=False)
    return proc.stdout.strip() if proc and not proc.returncode else ""

def git_path(cwd, *args):
    value = git_value(cwd, *args)
    return Path(value).resolve() if value else None

def unpushed_count(root):
    return int(git_value(root, "rev-list", "--count", "HEAD", "--not", "--remotes=origin") or 0)

def push_if_remote(root):
    if "origin" not in git_value(root, "remote").split():
        return
    proc = git(root, "push", "--quiet", "--set-upstream", "origin", "HEAD",
               check=False, env={"GIT_TERMINAL_PROMPT": "0"})
    if not proc or proc.returncode:
        count = unpushed_count(root)
        print(f"warning: push failed; {count} unpushed "
              f"{'commit remains' if count == 1 else 'commits remain'}", file=sys.stderr)

def parse_front_matter(text):
    lines = text.split("\n")
    close = next((i for i in range(1, len(lines)) if lines[i] == "---"), -1)
    if lines[0] != "---" or close < 0: return None
    meta = {}
    for raw in lines[1:close]:
        key, sep, value = raw.partition(": ")
        if not sep or not key or key != key.strip(): return None
        value = value.strip()
        if len(value) > 1 and value[0] == value[-1] in "\"'": value = value[1:-1]
        meta[key] = value
    return {"meta": meta, "body": "\n".join(lines[close + 1:])}

def meta_errors(meta):
    errors = []
    for key in META_KEYS:
        value = meta.get(key)
        if value is None: errors.append(f"missing {key}")
        elif not value.strip(): errors.append(f"invalid {key}")
        elif key != "title" and len(value) > 200: errors.append(f"{key} over 200 characters")
    return errors

def set_date(text, today):
    lines = text.split("\n")
    close = next(i for i in range(1, len(lines)) if lines[i] == "---")
    head = "\n".join(lines[:close])
    head, count = re.subn(r"(?m)^date: [^\n]*", f"date: {today}", head, count=1)
    if not count: head += f"\ndate: {today}"
    return head + "\n" + "\n".join(lines[close:])

def fallback_meta(text, path):
    heading = re.search(r"(?m)^\s*#{1,6}\s+(.+?)\s*$", text)
    title = heading.group(1) if heading else path.stem
    lines = [line.strip() for line in text.splitlines()]
    description = next((line[:200] for line in lines
                        if line and not line.startswith("#") and line != "---"), "")
    return title, description

def strip_code(text):
    for marker in ("`", "~"):
        text = re.sub(rf"(?ms)^[ \t]*{marker}{{3,}}.*?^[ \t]*{marker}{{3,}}[ \t]*$", "", text)
    return re.sub(r"`[^`\n]*`", "", text)

INLINE_LINK = re.compile(r"\[[^\]]*\]\((?:<([^>]+)>(?:\s+[\"'][^\"']*[\"'])?|"
                         r"((?:[^()\n]|\([^()\n]*\))+))\)")
REF_LINK = re.compile(r"(?m)^[ \t]*\[(?!\^)[^\]]+\]:[ \t]*(?:<([^>]+)>|(\S+))")

def extract_links(text):
    text = strip_code(text)
    targets = [m.group(1) or m.group(2) for m in INLINE_LINK.finditer(text)]
    targets += [m.group(1) or m.group(2) for m in REF_LINK.finditer(text)
                if link_path(m.group(1) or m.group(2)).endswith(".md")]
    result = []
    for raw in targets:
        target = re.sub(r"\s+(?:\"[^\"]*\"|'[^']*')\s*$", "", raw.strip()).strip()
        if target and not re.match(r"(?:#|[A-Za-z][A-Za-z0-9+.-]*:)", target):
            result.append(target)
    return result

def link_path(target): return urllib.parse.unquote(target.split("#", 1)[0].split("?", 1)[0])

def iter_md(base, ignored, skip_name=None):
    if not base.is_dir(): return
    for folder, dirnames, names in os.walk(base, followlinks=False):
        folder = Path(folder)
        dirnames[:] = sorted(d for d in dirnames
                             if d not in ignored and not (folder / d).is_symlink())
        yield from (folder / n for n in sorted(names)
                    if n.endswith(".md") and n != skip_name and not (folder / n).is_symlink())

def iter_memory(root):
    return iter_md(root, IGNORED_DIRS, "INDEX.md")

def read_text(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"warning: cannot read {path}: {exc}", file=sys.stderr)
        return None

def note_about(path, fallback):
    if not path.is_file() or path.is_symlink(): return fallback, ""
    try:
        parsed = parse_front_matter(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError): return fallback, ""
    if not parsed: return fallback, ""
    return parsed["meta"].get("title") or fallback, parsed["meta"].get("description", "")

def index_line(title, description, target):
    target = urllib.parse.quote(target)
    return f"- [{title}]({target})" + (f" - {description}" if description else "")

def write_index(folder):
    entries = sorted(folder.iterdir(), key=lambda path: path.name)
    folders = [p for p in entries if p.is_dir() and not p.is_symlink()
               and p.name not in IGNORED_DIRS]
    notes = [p for p in entries if p.is_file() and not p.is_symlink()
             and p.name.endswith(".md") and p.name != "INDEX.md"]
    title, description = note_about(folder / "about.md", folder.name)
    parts = [f"# {title}"] + ([description] if description else [])
    if folders:
        lines = [index_line(*note_about(p / "about.md", p.name), f"{p.name}/INDEX.md")
                 for p in folders]
        parts.append("## Folders\n" + "\n".join(lines))
    if notes:
        lines = [index_line(*note_about(p, p.stem), p.name) for p in notes]
        parts.append("## Notes\n" + "\n".join(lines))
    content = "\n\n".join(parts) + "\n"
    target = folder / "INDEX.md"
    if not target.is_symlink() and not (
            target.is_file() and target.read_text(encoding="utf-8") == content):
        target.write_text(content, encoding="utf-8")
    for path in folders:
        write_index(path)

def query_match(text):
    plain = unicodedata.normalize("NFKD", text.lower())
    words = re.findall(r"[^\W_]+", "".join(c for c in plain if not unicodedata.combining(c)))
    kept = [word for word in words if word not in STOP_WORDS] or words
    terms = []
    for word in kept:
        terms.append(f'"{word}"')
        if len(word) >= 5:
            stem = next((word[:-len(e)] for e in ENDINGS
                         if word.endswith(e) and len(word) - len(e) >= 4), word)
            terms.append(f'"{stem}"*')
    return " OR ".join(dict.fromkeys(terms))

def refresh_index(root, conn):
    conn.execute(FTS_SQL)
    sources = (("memory", iter_memory(root)),
               ("vault", iter_md(root / "vault", {".git", ".obsidian", ".trash"})))
    current = {str(p): (tag, str(p.stat().st_mtime_ns), p)
               for tag, paths in sources for p in paths}
    existing = dict(conn.execute("SELECT path, mtime FROM notes"))
    conn.executemany("DELETE FROM notes WHERE path = ?",
                     [(p,) for p in existing.keys() - current.keys()])
    for path, (tag, mtime, file_path) in current.items():
        if existing.get(path) == mtime: continue
        if (text := read_text(file_path)) is None: continue
        title, description = fallback_meta(text, file_path)
        keywords, body = "", text
        if tag == "memory" and (parsed := parse_front_matter(text)):
            title = parsed["meta"].get("title") or file_path.stem
            description = parsed["meta"].get("description") or description
            keywords, body = parsed["meta"].get("keywords", ""), parsed["body"]
        if path in existing: conn.execute("DELETE FROM notes WHERE path = ?", (path,))
        conn.execute("INSERT INTO notes VALUES (?, ?, ?, ?, ?, ?, ?)",
                     (path, tag, mtime, title, description, keywords, body))
    conn.commit()

def add_old_notes(conn):
    common = git_path(Path.cwd(), "rev-parse", "--path-format=absolute", "--git-common-dir")
    old = common / "agent-memory" if common else None
    if not old or not old.is_dir(): return
    for path in sorted(old.glob("*.md")):
        if path.is_symlink() or not path.is_file(): continue
        if (text := read_text(path)) is None: continue
        parts = re.split(r"(?m)^## ", text)
        for number, part in enumerate(parts):
            if number:
                heading, _, body = part.partition("\n")
                title = heading.strip()
                display = f"{path}#{title}" if title else str(path)
                first = fallback_meta(body, path)[1]
            elif fallback_meta(part, path)[1]:
                display, title, first, body = str(path), *fallback_meta(part, path), part
            else: continue
            conn.execute("INSERT INTO notes VALUES (?, ?, ?, ?, ?, ?, ?)",
                         (display, "old", "0", title, first[:200], "", body))

def build_links(root):
    notes = {path.relative_to(root).as_posix(): path for path in iter_memory(root)}
    incoming, outgoing = {}, {}
    for rel, path in notes.items():
        if (text := read_text(path)) is None: continue
        for target in extract_links(text):
            if target.startswith("/") or not (raw := link_path(target)): continue
            resolved = Path(os.path.normpath(path.parent / raw))
            if not resolved.is_relative_to(root): continue
            key = resolved.relative_to(root).as_posix()
            if key in notes and key != rel:
                outgoing.setdefault(rel, set()).add(key)
                incoming.setdefault(key, set()).add(rel)
    return incoming, outgoing

SKELETON = {
    "about.md": ("Shared memory", "User and agent memory.", "memory, memoria", "Read me first."),
    "me/about.md": ("Me", "User rules and preferences.", "rules, reglas", "User rules."),
    "areas/about.md": ("Areas", "Life areas grouping projects.", "areas, áreas", "Projects."),
    "topics/about.md": ("Topics", "Cross-project subjects.", "topics, temas", "Shared subjects."),
    "agents/about.md": ("Agents", "Notes for agent jobs.", "agents, agentes", "Agent jobs."),
}

def cmd_setup(args):
    root = memory_root()
    vault = Path(args.vault).expanduser().resolve()
    link = root / "vault"
    if link.is_symlink() and link.resolve() != vault:
        fail(f"vault differs: stored {link.resolve()}; requested {vault}")
    if root == vault or root.is_relative_to(vault) or vault.is_relative_to(root):
        fail(f"memory folder and vault overlap: {root} and {vault}")
    if link.exists() and not link.is_symlink():
        fail(f"vault path exists and is not a symlink: {link}")
    if not vault.is_dir(): fail(f"vault is not a directory: {args.vault}")
    parts = [Path(rel).parts for rel in (".gitignore", *SKELETON)]
    if any((root / Path(*p[:i])).is_symlink() for p in parts for i in range(1, len(p) + 1)):
        fail(f"symlinked starting path under {root}")
    if (root / ".gitignore").is_file() and SECRET_RE.search(read_text(root / ".gitignore") or ""):
        fail("refusing setup: .gitignore: secret: credential-shaped text")
    own = (root / ".git").exists()
    has_head = own and bool(git_value(root, "rev-parse", "--verify", "HEAD"))
    if has_head and not git_value(root, "ls-files", "--", "me/about.md"):
        fail("existing repository has commits but no tracked me/about.md")
    origin = git_value(root, "remote", "get-url", "origin") if own else ""
    if args.remote and origin and args.remote != origin:
        fail(f"remote differs; see: git -C {root} remote -v")
    if has_head and args.remote and not origin:
        fail(f"memory already set up without a remote; run: git -C {root} remote add origin <url>")
    if has_head:
        if not link.is_symlink(): os.symlink(vault, link)
        print(f"Memory already set up at {root}")
        return
    issues = [issue for path in iter_memory(root)
              for issue in read_note(path, path.relative_to(root).as_posix())[2]]
    if issues: fail("refusing setup: " + "; ".join(issues))
    root.mkdir(parents=True, exist_ok=True)
    if not (root / ".git").exists(): git(root, "init", "-q")
    if not (root / ".gitignore").exists():
        (root / ".gitignore").write_text("/vault\n.index/\nINDEX.md\n", encoding="utf-8")
    for rel, (title, description, keywords, body) in SKELETON.items():
        path = root / rel
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"---\ntitle: {title}\ndescription: {description}\n"
                            f"keywords: {keywords}\n---\n{body}\n", encoding="utf-8")
    if not link.is_symlink(): os.symlink(vault, link)
    if args.remote and not origin: git(root, "remote", "add", "origin", args.remote)
    files = [rel for rel in (".gitignore", *SKELETON) if (root / rel).exists()]
    git(root, "add", "--", *files)
    git(root, "commit", "-q", "-m", "memory: set up shared memory", "--", *files)
    push_if_remote(root)
    print(f"Memory set up at {root}")

def parse_project(value):
    parts = value.split("/")
    valid = len(parts) == 2 and all(re.fullmatch(r"\w[\w.-]*", p) for p in parts)
    return tuple(parts) if valid else None

def show_folder(label, folder):
    print(f"\nFolder: {label}")
    if not folder.is_dir():
        print("(does not exist yet; create it when writing notes there)")
        return
    index = folder / "INDEX.md"
    print(index.read_text(encoding="utf-8").rstrip("\n") if index.is_file() else "(no index yet)")

def cmd_context(args):
    root = memory_root()
    require_setup(root)
    cwd = Path.cwd().resolve()
    inside_root = cwd.is_relative_to(root)
    common = git_path(cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
    top = git_path(cwd, "rev-parse", "--show-toplevel") if common else None
    if args.map_value and not inside_root and not top:
        fail("cannot map: not inside a Git repository")
    mapped, worktree = None, None
    if not inside_root and top and args.map_value:
        mapped = parse_project(args.map_value)
        if mapped is None: fail("invalid --map value; expected <area>/<project> with safe names")
        git(cwd, "config", "--local", "memory.project", "/".join(mapped))
    elif not inside_root and top:
        value = git_value(cwd, "config", "--local", "--get", "memory.project")
        if value:
            mapped = parse_project(value)
            if mapped is None:
                print(f"warning: invalid memory.project value: {value}", file=sys.stderr)
    gitdir = git_path(cwd, "rev-parse", "--path-format=absolute", "--git-dir") if mapped else None
    if gitdir and gitdir != common: worktree = top.name
    write_index(root)
    print(f"Memory root: {root}")
    if inside_root: print("Inside the memory root; no repository mapping is written.")
    elif args.map_value and mapped: print(f"Mapped repository to {mapped[0]}/{mapped[1]}.")
    levels = [(".", root), ("me/", root / "me")]
    if mapped:
        area, project = mapped
        rels = [f"areas/{area}", f"areas/{area}/projects/{project}"]
        if worktree: rels.append(f"{rels[1]}/worktrees/{worktree}")
        levels += [(rel + "/", root / rel) for rel in rels]
    for label, folder in levels:
        show_folder(label, folder)
    if top and not inside_root and mapped is None:
        print("\nUnmapped repository. Run: memory context --map <area>/<project>")
    print("\nFull text of every me/ note:")
    for path in sorted(iter_memory(root / "me")):
        if (text := read_text(path)) is None: continue
        print(f"\n--- {path.relative_to(root).as_posix()} ---", text.rstrip("\n"), sep="\n")
    old = common / "agent-memory" if common else None
    if old and old.is_dir() and any(p.is_file() and not p.is_symlink() for p in old.glob("*.md")):
        print(f"\nOld notes in {old} are frozen; memory search covers them; "
              "copy one over, cleaned up, when new work uses it.")

def save_path(candidate, root):
    resolved = candidate.resolve()
    vault = root / "vault"
    vault_target = vault.resolve() if vault.is_dir() else None
    rel = candidate.relative_to(root) if candidate.is_relative_to(root) else None
    if (rel and rel.parts[:1] == ("vault",)) or (
            vault_target and resolved.is_relative_to(vault_target)):
        return None, "vault path"
    if rel is None: return None, "outside the memory"
    if any((root / Path(*rel.parts[:i])).is_symlink() for i in range(1, len(rel.parts) + 1)):
        return None, "symlink path"
    if any(part in (".git", ".index") for part in rel.parts): return None, "protected path"
    if rel.name == "INDEX.md": return None, "INDEX.md path"
    if rel.suffix != ".md": return None, "not a Markdown note (.md)"
    if candidate.is_dir(): return None, "is a directory"
    return rel.as_posix(), None

def read_note(path, rel):
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return "", None, [f"{rel}: bad front matter ({exc})"]
    issues = ["secret: credential-shaped text"] if SECRET_RE.search(text) else []
    parsed = parse_front_matter(text)
    issues += ["bad front matter"] if parsed is None else meta_errors(parsed["meta"])
    return text, (None if issues else parsed), [f"{rel}: {issue}" for issue in issues]

def cmd_save(args):
    root = memory_root()
    require_setup(root)
    with open(root / ".git" / "memory.lock", "a", encoding="utf-8") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return save_locked(root, args)

def save_locked(root, args):
    why = args.message.strip()
    refusals = [] if why else ["commit message is empty"]
    if why and SECRET_RE.search(why):
        refusals.append("secret: credential-shaped text in commit message")
    if not git_value(root, "symbolic-ref", "-q", "HEAD"):
        refusals.append("detached HEAD: finish or abort the rebase, or check out a branch")
    cwd = Path.cwd().resolve()
    base = cwd if cwd.is_relative_to(root) else root
    tree = git_value(root, "ls-tree", "-r", "--name-only", "-z", "HEAD")
    tracked = set(filter(None, tree.split("\0")))
    today = date.today().isoformat()
    items = []
    for raw_path in args.paths:
        raw = Path(raw_path).expanduser()
        candidate = Path(os.path.normpath(raw if raw.is_absolute() else base / raw))
        rel, reason = save_path(candidate, root)
        if reason:
            refusals.append(f"{raw_path}: {reason}")
            continue
        if candidate.exists():
            text, parsed, issues = read_note(candidate, rel)
            if issues:
                refusals += issues
                continue
            meta = parsed["meta"]
            old = git(root, "show", f"HEAD:{rel}", check=False) if rel in tracked else None
            old_text = old.stdout if old and old.returncode == 0 else None
            old_parsed = parse_front_matter(old_text) if old_text else None
            body_changed = old_parsed is None or old_parsed["body"] != parsed["body"]
            same_meta = old_parsed is not None and all(
                old_parsed["meta"].get(k) == meta.get(k) for k in META_KEYS)
            if body_changed and same_meta and not args.meta_checked:
                current = "\n".join(f"  current {k}: {meta.get(k)}" for k in META_KEYS)
                refusals.append(f"{rel}: body changed without a metadata change; "
                                "pass --meta-checked to override\n" + current)
                continue
            new_text = set_date(text, today) if body_changed else text
            items.append((rel, candidate, text, new_text, old_text))
        elif rel in tracked: items.append((rel, None, None, None, None))
        else: refusals.append(f"{raw_path}: file not found")
    if refusals:
        print("\n".join(f"memory: refused: {r}" for r in refusals), file=sys.stderr)
        return 1
    changed = [r for r, path, _t, new, old in items if path is None or new != old]
    new_paths = [r for r, path, _t, _n, old in items if path and old is None]
    for rel, path, text, new_text, old_text in items:
        if path is None: git(root, "rm", "-q", "--", rel, check=False)
        elif new_text != old_text and new_text != text:
            path.write_text(new_text, encoding="utf-8", newline="")
    if changed:
        if new_paths: git(root, "add", "--", *new_paths)
        prefix = "user" if args.as_user else "agent"
        git(root, "commit", "-q", "--only", "-m", f"{prefix}: {why}", "--", *changed)
        print(f"Committed {len(changed)} path(s): {prefix}: {why}")
    else:
        print("No changes to commit.")
    push_if_remote(root)
    write_index(root)
    return 0

def cmd_search(args):
    root = memory_root()
    require_setup(root)
    if args.limit < 1: fail("-n must be 1 or more")
    (root / ".index").mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(root / ".index" / "search.sqlite", timeout=30)
    conn.execute("BEGIN IMMEDIATE")
    refresh_index(root, conn)
    mem = sqlite3.connect(":memory:")
    conn.backup(mem)
    conn.close()
    add_old_notes(mem)
    scores, info, hit_wordings = {}, {}, {}
    for number, wording in enumerate(args.words, start=1):
        expression = query_match(wording)
        if not expression: continue
        rows = mem.execute(
            "SELECT path, tag, title, description, "
            "bm25(notes, 0.0, 0.0, 0.0, 8.0, 4.0, 4.0, 1.0) AS score "
            "FROM notes WHERE notes MATCH ? ORDER BY score LIMIT 20", (expression,)).fetchall()
        seen = set()
        for path, tag, title, description, _score in rows:
            if path in seen: continue
            seen.add(path)
            scores[path] = scores.get(path, 0.0) + 1.0 / (60.0 + len(seen))
            info[path] = (tag, title, description)
            hit_wordings.setdefault(path, set()).add(number)
    if not scores:
        print("No matches.")
        return 0
    incoming, outgoing = build_links(root)
    ordered = sorted(scores, key=lambda path: (-scores[path], path))[:args.limit]
    for position, path in enumerate(ordered, start=1):
        tag, title, description = info[path]
        print(f"{position}. [{tag}] {path}")
        print(f"   title: {title}\n   description: {description}")
        rel = Path(path).relative_to(root).as_posix() if tag == "memory" else None
        ins = sorted(incoming.get(rel, set())) if rel else []
        outs = sorted(outgoing.get(rel, set())) if rel else []
        print(f"   links in: {', '.join(ins) or 'none'}; "
              f"links out: {', '.join(outs) or 'none'}")
        if len(args.words) > 1:
            labels = ", ".join(f'{n} "{args.words[n - 1]}"'
                               for n in sorted(hit_wordings.get(path, set())))
            print(f"   wordings: {labels}")
    return 0

def cmd_check(args):
    root = memory_root()
    require_setup(root)
    errors, warnings = [], []
    for path in sorted(iter_memory(root)):
        rel = path.relative_to(root).as_posix()
        text, _, issues = read_note(path, rel)
        errors += issues
        for target in extract_links(text):
            link = link_path(target)
            if link and not target.startswith("/") and not (path.parent / link).exists():
                errors.append(f"{rel}: broken link: {target}")
        line_count = len(text.splitlines())
        if line_count > 300: warnings.append(f"{rel}: note over 300 lines ({line_count})")
    me_size = sum(path.stat().st_size for path in iter_memory(root / "me"))
    if me_size > 8192: warnings.append(f"me/ over 8 KB ({me_size} bytes)")
    status = git(root, "--no-optional-locks", "-c", "core.quotepath=false",
                 "status", "--porcelain", "--untracked-files=all", check=False)
    if not status or status.returncode:
        errors.append("cannot read git status")
    else:
        errors += [f"uncommitted change ({line[:2].strip()}): {line[3:]}"
                   for line in status.stdout.splitlines() if line.strip()]
    if not git_value(root, "symbolic-ref", "-q", "HEAD"): errors.append("detached HEAD")
    count = unpushed_count(root) if "origin" in git_value(root, "remote").split() else 0
    if count > 0: errors.append(f"unpushed commits: {count}")
    tracked_vault = git_value(root, "ls-files", "-z", "--", "vault")
    errors += [f"tracked vault path: {path}" for path in tracked_vault.split("\0") if path]
    for error in errors: print(f"error: {error}")
    for warning in warnings: print(f"warning: {warning}")
    return 1 if errors else 0

def main():
    parser = argparse.ArgumentParser(prog="memory", description=HELP_TEXT,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", metavar="command")
    p = sub.add_parser("setup")
    p.add_argument("--vault", required=True)
    p.add_argument("--remote")
    p.set_defaults(func=cmd_setup)
    p = sub.add_parser("context")
    p.add_argument("--map", dest="map_value", metavar="AREA/PROJECT")
    p.set_defaults(func=cmd_context)
    p = sub.add_parser("save")
    p.add_argument("paths", nargs="+")
    p.add_argument("-m", "--message", required=True)
    p.add_argument("--as-user", action="store_true")
    p.add_argument("--meta-checked", action="store_true")
    p.set_defaults(func=cmd_save)
    p = sub.add_parser("search")
    p.add_argument("words", nargs="+")
    p.add_argument("-n", dest="limit", type=int, default=5)
    p.set_defaults(func=cmd_search)
    sub.add_parser("check").set_defaults(func=cmd_check)
    args = parser.parse_args()
    if not getattr(args, "func", None):
        parser.print_help()
        return 2
    return args.func(args) or 0

if __name__ == "__main__":
    raise SystemExit(main())
