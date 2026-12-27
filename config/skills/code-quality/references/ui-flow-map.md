# UI flow map

A flow map shows every screen a user can reach, how each one is reached, and every way back.
Draw it before the first edit of a change that adds, removes or re-routes a screen, dialog or
step, or that changes what Back, Cancel, Esc or Done does.

## When to draw it

- Draw two maps: today's and the proposed one.
- A plain confirmation dialog needs no map.
- A wording fix or a size fix draws no map, waits for no OK and starts no extra agent.

## What it shows

- Each screen as a box, with its name.
- The action on each arrow, such as Open, Save or Cancel.
- Back arrows in their own style (for example dashed).
- Dialogs only when they hold a step of the flow.
- Entry points from outside the app, such as a link or a menu item, as arrows into a screen.
- In the proposed map, the difference marked: what is new, removed or re-routed.

## Checks before you show it

- Each screen has a way in and a way back.
- Back returns the user to where they came from.
- No two screens do one job.

## How to draw it

- Draw it with the `figures` skill and show it as Mermaid on an artifact
  page (`agent-artifacts` skill).

## Waiting for the OK

- Show the map and wait for the user's OK before the first edit. The request to build is not
  that OK: the user has not seen the map yet. A helper asks its parent for it.
- Inside a workflow the map is part of the plan the user approves, so there is no second stop.
- If a new screen or dialog turns up during the work, update the map and ask again.

## After the build

- Walk every arrow of the new map in the running app, Back arrows included. Skip an arrow that
  would save, delete or send real data unless the user
  allowed it, and list the arrows not walked.
