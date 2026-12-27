# Claude Code only

- Hooks hold the human-facing main session, coordinating helpers, and helpers with no role line to three distinct files read per human message and browser or desktop work handed to `computer-controller`; a helper's reads count on the same budget, and any other helper role is exempt.
- `agent-guard unlock reads|browser|models [N|all]` lifts one for 3 of the user's messages by default (or `all` for the session), only on the user's explicit words; `agent-guard lock ...` restores it. `models` lets a helper launch on a restricted model whatever its role, and only the main session can lift it; a launch with a name or without a model stays refused.
- Never `rm -r` a shell variable or a `$(...)` result; delete a temp folder by its literal path in its own command, or leave it in the scratchpad. Claude Code prompts the user for such removals even in bypass mode.
