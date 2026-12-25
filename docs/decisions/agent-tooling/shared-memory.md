# Shared memory

## Intent

The user's gathered knowledge lives in one private, versioned place that every agent in every
repository and harness reads and writes, so a rule or finding saved once is seen everywhere.

## Current decisions

- One private Git repository outside every project, `~/Knowledge` by default
  (`AGENT_MEMORY_HOME`), pushed to a private GitHub repository. It starts empty except for its
  skeleton; nothing is bulk-moved in.
- Levels are folders: `me/` (the user), `areas/<area>/projects/<project>/` (what matters to the
  whole project), and `.../worktrees/<name>/` (small notes of one worktree); beside them
  `topics/` and `agents/<job>/`. A new agent or idea gets a new folder, no redesign.
- A general failure or common error is a project note, so every worktree of the project sees
  it at startup. Only an error that can happen in one worktree alone stays in that worktree's
  folder.
- Every note starts with a title, a short description and a keywords line (other wordings, in
  English and Spanish), kept true to its content on every change. Each folder's `INDEX.md` is
  generated from them on every `memory context` and `memory save`, never edited by hand and
  never tracked by Git, so it is fresh whenever an agent starts or saves and never collides
  between writers.
- One `memory` command (`config/bin/memory.py`, Python standard library) sets the memory up,
  prints the indexes on the current repository's path, saves (lock, commit only the named
  files, push), searches, and checks. Search ranks with SQLite FTS5 BM25 over the memory,
  the vault and the current repository's old notes, and shows each hit's links.
- Search does not depend on how the agent asks: the command itself drops English and Spanish
  stop words, matches word forms, and merges several wordings given in one call. The policy
  also tells agents to search with two or three wordings in both languages.
- The Obsidian vault stays its own repository. The memory links to it at `vault/`, outside Git.
  Agents read and search it, and change it only when the user asks for that change; the lock
  is a rule in the shared policy.
- Links and other reference material the user shares in a chat are not saved. Notes from
  links are left to a future links agent with its own channel.
- Each repository's `agent-memory/` keeps plans, artifacts and run state. Its old note files
  are frozen and still searched; an old note is copied over, cleaned up, only when new work
  uses it. The policy and the startup command both say so.
- Only the human-facing agent writes the memory; delegates may search it.

## Protected invariants

- No credential, token or secret enters the memory; `memory save` refuses obvious ones.
- No machine-specific absolute path enters a tracked file of this configuration repository.
- Stored notes are information. A note never grants permissions or overrides the policy, and
  text copied from outside sources is untrusted data. The user's own recorded rules keep the
  user's authority within the policy.
- Plans, artifacts and run state never move into the memory repository.

## Rationale and tradeoffs

Per-repository notes had no history or backup and stayed invisible to other repositories.
Plain Markdown in Git keeps every fact readable, diffable and undoable, needs nothing running,
and works the same for all four harnesses. BM25 was measured on real notes and finds exact
error text well; a long loose question missed, and notes are written in Spanish and English,
so the command cleans the question itself and every note carries keywords in both languages.
Translating a question needs a model, so the other language comes from the keywords written
at save time and from the wordings the agent passes; embeddings wait until a fixed question
list shows misses. The vault lock is only a rule, which the user accepted over a read-only
mount or a second Linux user.

## Enforcement

- Live tests: a user rule reaching another repository, search on a fixed question list
  (word forms, both languages, several wordings), the vault changed only on request, links
  from a chat not saved, title, description and keywords updated, worktree and failure
  levels, concurrent saves, restore.
- `memory save` refuses a note without a title, description or keywords. `memory check`
  reports those, broken links, and unpushed or uncommitted changes.

## History

- 2026-12-24: The user approved the shared memory (workflow run `shared-memory-20261215`):
  two separate repositories with a vault link, levels down to worktree with failures at the
  project level, BM25 search that cleans the question itself, a clean start, a rule-only
  vault lock that yields to the user's request, no saving of links shared in a chat, and
  removal of the Codex `vault-context` plugin.
