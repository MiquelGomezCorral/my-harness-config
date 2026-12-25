# Recurring misses

The UI mistakes the user corrects most, across all projects, most frequent first. Go through the list after your last
edit and before you say done.

- **Very often:** check every entry your change can cause and write what you saw, not "checked".
- **Often** and **Sometimes:** read them all and check the ones that fit your change.

Fix what your change caused. That includes anything an action you changed leaves old or wrong on the screen, even if it
did so before. Name any other older one in one line and leave it, except small copies, which the reuse rule says to
merge. The user gets one line: "Recurring misses: 11 checked, 1 fixed, 0 open."

## Very often

- `shared-piece-not-reused` **The same piece is built twice.** Search the app for a component that already draws this; use it, and merge the copies your change touches where the reuse rule allows.
- `twin-missing-piece` **A twin lacks a part its sibling has.** Put equivalent screens, cards and steps side by side and list the titles, fields and controls each one shows.
- `sibling-pattern-differs` **Siblings follow different patterns.** Sibling pages, sections and steps use the same structure, container and way of reacting for the same role, list or grid included.
- `icon-mismatch-on-twin` **An icon is missing, wrong or from another family.** Compare the icons of equivalent controls and rows: one family, one icon per meaning, one leading mark per row.
- `fix-not-carried-over` **A fix lands in one place only.** After a correction, search for every other place with the same problem and fix them all; check that earlier fixes still hold.
- `action-detached` **A control sits away from what it acts on.** Each action and state indicator sits inside or beside the section, row or status it belongs to.
- `twin-control-style-drift` **The same control looks different.** Compare corners, fill, border, states and the dismiss pattern of equivalent buttons and inputs across the app.
- `fixed-element-moves` **A fixed title or button moves between steps.** Step through tabs, steps and states and overlay the screenshots: titles and actions keep their position.
- `size-differs-across-twin` **Equivalent elements differ in size.** Measure the width, height and text size of equivalent controls, rows and labels; they match.
- `stale-after-action` **The screen does not show what just happened.** After each action, the list, card and status show the new state without a reload.
- `look-not-agreed` **A new look is built before the user chose it.** When a look, layout or density has no rule behind it, show a mock or two options and wait for the choice.
- `size-not-reserved` **A block resizes with its content.** Switch through every label, state and row count: the block keeps the size of its largest case and its neighbours do not move.
- `copy-overlong-labels` **A label uses more words than it needs.** Read every button, chip and card label and cut each to the fewest words that still say it.
- `excess-horizontal-gap` **Related things sit too far apart.** Look along each row for a wide empty gap between items that belong together.
- `missing-state-reason` **A blocked or empty element gives no reason.** Every disabled, empty, failed or locked element says why and what to do next.

## Often

- `mockup-not-app-based` **A mock is not built from the real app.** Put the mock beside the current app screen: every piece, label and layout comes from the app's current components.
- `next-click-no-result` **A click shows no result.** Click every control the change touches; each one visibly does something or opens the next view.
- `chip-overuse` **A chip or tinted fill where plain text fits.** A chip is a short status word or a filter; types, tags and notes are plain text.
- `colour-off-palette` **A colour from outside the palette.** Every colour in the change is a named role or token of the app, never a raw hue.
- `colour-too-strong` **A fill, border or warning shouts.** Squint at the screen: only the main action and real warnings stand out, and a warning colours only what it warns about.
- `back-path-wrong` **Back, Cancel or Escape goes to the wrong place.** From each new view, go back, cancel and press Escape; each returns to where the user came from.
- `content-change-shifts-layout` **Appearing content pushes the layout.** Trigger every message, error and optional control; nothing around it jumps.
- `copy-wrong-wording` **A label says the wrong thing.** Each label names the right subject with the agreed word; text nobody asked to change keeps its wording.
- `effect-off` **A visual effect is in the wrong place or looks wrong.** Compare the effect with its reference: position, depth, path, shape and spread.
- `states-look-alike` **Different states look the same.** Put every state of the element side by side: each is told apart at a glance and shows only its own actions.
- `action-wrong-edge` **An action sits on the wrong edge or corner.** Follow the app's pattern for which actions go left, right, top or bottom of their container.
- `copy-unclear-message` **A message is too vague to act on.** Read each label, error and reference as a new user: it says what it means and what it names.
- `copy-unneeded-copy` **Text that adds nothing.** Remove labels, prefixes, counts and sentences the user does not need to decide or act.
- `excessive-padding` **Too much padding.** Compare margins and padding with the neighbouring blocks and the spacing scale; no block is more padded than its content needs.
- `flow-extra-steps` **Steps or questions nobody needs.** Walk the flow: no step, question or setup appears before, or without, the action that needs it.
- `long-text-breaks-line` **Long text wraps or spills.** Try the longest real value and the longest language in every label, title and field.
- `missed-chosen-design` **The chosen design is not followed.** Reread which option or mock the user picked and compare the result with it, part by part.
- `no-way-in` **A view or option cannot be reached.** Reach every new page, view and option from the app's normal entry points, not from a typed address.
- `parallel-view-parity-gap` **One view mode lacks what the other has.** Open every view mode, layout and browser the feature has; content and effects match.
- `untranslated-text` **Raw keys or untranslated text.** Open the changed screens in every shipped language: no key, placeholder, missing string or wrong word form.
- `action-no-clear-home` **A control has no obvious place.** A new user finds each control where the layout suggests it; if it fits nowhere, rethink the layout, not the corner.
- `border-or-seam` **A hard border or a visible seam.** Where two areas meet, use spacing or a soft divider: no extra frame and no seam.
- `content-exceeds-container` **Content is wider or taller than its container.** At every supported width, no block, table or chip row overflows or forces a sideways scroll.
- `incomplete-list-content` **A list leaves items out.** Compare each list and picker with its source; every item that exists is shown.
- `live-proof-missing` **Reported without a live run.** Before reporting, run the change in the running app and say what you saw.
- `next-context-hidden` **Facts needed for a choice are hidden.** Beside each choice, the user sees what it does and what they need to know to pick.
- `no-pictures-in-report` **The report lacks pictures of the change.** Attach a screenshot of every changed state, before and after.
- `numbers-do-not-match` **Shown numbers do not match the data.** Check counts, step numbers and rates against the data behind them, and show what a rate is out of.
- `off-brand-visual-style` **A treatment looks out of place.** Compare the new treatment with the app's own visual style; nothing looks borrowed from another brand.
- `proof-not-real-screen` **The proof is not the real screen.** The screenshot or capture shows the current app, at the asked size, in the asked flow.

## Sometimes

- `prose-where-list-fits` **Dense prose where a list or table reads easier.** Turn comparisons into a table and long passages into short text or a list.
- `same-fact-twice` **The same fact is shown twice.** One cue per state, and one place per count, status or step on a screen.
- `sparse-view-too-empty` **A view looks empty and unfinished.** A view with little content leaves no large blank area: size it to its content or fill it with something useful.
- `state-variant-layout-differs` **Another state switches layout.** Across states and sizes, the same sections and controls stay in place.
- `check-coverage-gap` **A platform, theme or flow was left unchecked.** List every platform, theme, flow and hidden screen the change reaches and check each one.
- `colour-wrong-contrast` **Text or an icon is hard to read.** Measure contrast against the real background behind it, in both themes.
- `component-too-large` **A component is bulkier than its role.** Compare its width, height and weight with how much it matters on the screen.
- `control-position-differs` **The same control sits in different places.** On equivalent screens and steps, an action keeps its position.
- `copy-internal-or-jargon` **Internal names or jargon in user text.** No identifier, development address or technical term in text the user reads.
- `copy-missing-guidance` **A needed hint is missing.** Where the user must know something to continue, a hint or label says it in its own place.
- `extra-control` **A control that is not needed, or appears twice.** Each action appears once per screen and only where it is used.
- `flow-missing-required-step` **The flow lacks a needed step.** Every confirmation, warning and option the flow needs is there.
- `icon-text-misaligned` **Icons and labels do not line up.** Icons share one column and sit on the centre line of their text, whatever the text size.
- `loading-state-faulty` **Loading is missing or never ends.** Slow the network: a placeholder shows, the view does not jump, and loading ends.
- `misplaced-emphasis` **The wrong element stands out.** The main action is the strongest thing on the screen and nothing competes with it.
- `missed-agreed-item` **An agreed item was left out.** Tick every page, rule, removal and section of the agreed list against the result.
- `missed-scope-changed` **More was changed than agreed.** Compare the diff with the agreed parts: nothing else changed and no rejected reference was followed.
- `motion-off` **Motion is missing, too faint or badly timed.** Watch each transition: it is noticeable, starts smoothly and repeats no more than needed.
- `partial-hit-area` **Only part of a control reacts.** Click and hover the whole control, not only its icon or text.
- `preview-too-small` **A preview or image is too small to read.** Each thumbnail, icon and picture shows what it stands for at a glance.
- `sample-data-unrealistic` **Placeholder sample data.** Mocks use the project's data, or realistic sample data marked as sample, not placeholders.
- `step-picture-missing` **A step lacks its picture.** Each step or page that explains something has the picture it needs, and none that adds nothing.
- `title-misplaced` **A title sits in the wrong place.** Titles and captions head their own block, at the top left unless the layout says otherwise.
- `uneven-row-edges` **Rows do not share an edge.** List, table and tab rows start on one left edge and keep one column line.
- `action-hover-visibility-wrong` **A row action shows at the wrong time.** Follow the app's pattern for which row actions stay visible and which appear on hover.
- `adjacent-actions-too-close` **Neighbouring buttons touch.** Every pair of adjacent actions has a clear gap.
- `card-preview-missing` **A choice card is plain text.** Selectable cards show a preview, logo or icon of what they offer.
- `colour-wrong-state-tone` **A colour gives the wrong meaning.** Danger, muted and success tones match what the state or action means.
- `empty-state-unfinished` **An empty state looks broken.** With no data, the view says it is empty on purpose, in the same layout.
- `next-wrong-destination` **A control opens the wrong place.** Each control does what its text says, on the scope its text names.
- `note-detached-from-context` **A note floats away from its block.** Warnings and notices sit inside or right beside the block they refer to.
- `waiting-state-not-held` **The interface does not wait for the user.** While the user must answer or choose, nothing moves on and the input stays locked.
- `action-missing-control` **A needed action is absent.** List the actions the screen or flow needs and find each one.
- `action-unlike-grouped` **Unlike actions are grouped together.** Actions with different effects sit in separate spots.
- `colour-missing-theme` **A screen lacks its light or dark variant.** Open every changed screen and embedded picker in both themes.
- `content-in-side-column` **Labels pushed into a side column.** Labels, tags and sub-titles sit above or inline with their content.
- `control-narrower-than-container` **A picker is narrower than its field.** Dropdowns and pickers fill the width of the field or window that holds them.
- `control-state-unmarked` **A pressed or selected state is not drawn.** Press and select each control; the state is clearly visible and complete.
- `cut-text-no-full-popup` **Cut text cannot be read whole.** Every truncated text shows its full value on hover and on focus.
- `extra-list-chrome` **A list repeats what its rows show.** No extra title, header or overlapping row above a list that already says it.
- `flow-wrong-surface` **A flow opens in the wrong surface.** A flow shows its page first; it does not jump into an overlay or start on its own.
- `label-wording-differs` **The same label is worded two ways.** Search the app for the same label or heading and use the existing wording.
- `link-does-not-open` **The link handed to the user does not open.** Open the address yourself, from the user's side, before sending it.
- `missing-choice-control` **Exclusive options are not one control.** Two options that exclude each other use one choice control, not a link or stacked sections.
- `screen-lags` **The screen lags or crashes.** With the new effects or rendering on, scroll and interact for a while; it stays smooth.
- `section-order-wrong` **Sections are in the wrong order.** Compare the order of sections and fields with the intended sequence.
- `state-coverage-missing` **Some states were never built.** List every reachable and designed state and open each one.
- `type-size-off-scale` **A text size is off the scale.** Every text size comes from the type scale and matches its neighbours of the same role.
- `ungrouped-filter-options` **A long flat option list.** Filters and dropdowns with many values group them into categories.
- `unintended-state-change` **An action changes something else.** After an answer or a failure, only the state the user touched has changed.

## How the list changes

The private log keeps the counts through `scripts/ui-misses.mjs`: `add` records a mistake the user named and `list`
ranks them. A mistake logged twice gets an entry, which goes at the end of **Sometimes**; an entry changes band only
when the script prints `move`; and past 100 entries the least frequent one leaves, among equals the lowest in the file.
While the log holds fewer different mistakes than the list has entries, no entry moves or leaves. The script prints
each change. Write an entry in general words: no quote, no project or person name, no count. Show the user the printed
change, with the full entry line for a new one, and make it only after their OK. Do not commit it: it waits for the
next commit of this repository.
