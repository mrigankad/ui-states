---
name: ui-states
description: |
  Audits a screen or component for every state it can be in (loading as a skeleton, empty with a next action, error with recovery, partial, offline, permission denied, long content, many items), then writes the missing states as specs.
  Runs a checker on a component state inventory JSON that reports missing states per component and any state with no recovery action.
  Use when someone says "what states does this need", "empty state", "error state", "loading state", "skeleton", "offline state", "permission denied", "states audit", or shows a screen that only has its success view.
metadata:
  version: "1.0.0"
---

# UI states

## Why it exists
A screen that only shows its success view looks finished in a design review and breaks on the first slow network, the first empty account or the first expired session. Users meet the other states far more often than the designed one. Most of the support tickets for a new screen come from a blank panel, a spinner that never stops, or an error with no way out.

This skill turns "does it handle the edge cases" into a list that can be counted. Each component gets a kind, each kind has required states, and each present state either has evidence in the code or it is marked missing.

## Working rules
- Audit what exists first, then write what is missing. Do not invent a state that the screen never reaches without saying so.
- Read the branch, not the name. A component called `ErrorBoundary` may not render anything for a failed request. Check the code path that the state would take.
- Every state entry in the inventory carries evidence: a file and line in the code, or a frame in the design file. "Looks like it has one" is not evidence.
- Use the nine state names in `references/state-catalogue.md`. Do not invent new names for the same thing.
- Write copy for each state. A state with no words is not written.
- Use the product's own words for copy. If the product calls them "orders", do not write "items" in an empty state.
- Components that appear only inside an audited component are listed under that component, not as a separate screen.
- Recovery means an action the user can take now: a button, a link, a keyboard shortcut or a documented wait time with a retry.
- Keep the states inside the same components the user already uses. A new error component is a last resort.
- Evidence is per state. A shared file that renders several states gives each state its own line number, at the branch that renders it. One line for the whole component is not evidence.
- A state that exists only in a design frame is `present` in the design and `missing` in the code. Record which one the audit checked.
- Keep the inventory in step with the code. When a spec is built, update its entry in the same pass, so the checker reads the real state.

## How to work
1. **Scope gate.** Name the screen and its route. List the components on it. For each, choose a kind: `data_view`, `screen`, `form`, `action` or `content` (see `references/inventory-schema.md`). If the scope is unclear (for example, the whole app or one dialog), ask which part to audit before going on.
2. **Inventory with evidence.** For each component, go through its required states. For each one, search the code or the design for the state and write the result in the inventory: `present` with `evidence` (file:line), `missing`, or `na` with a reason. Use `grep` or a search for words such as `isLoading`, `EmptyState`, `onError`, `offline`, `403`. Record the command you ran and its match count in the return.
3. **Run the checker.** `python scripts/check_states.py inventory.json`. Read every FAIL and WARN.
4. **Write the missing states.** For each missing state, write a spec from `references/state-catalogue.md`: trigger, what shows, copy, recovery action, focus behaviour, test. Then implement or hand the spec to the build step. Keep each spec under 10 lines.
5. **Check and fix.** Update the inventory to `present` only for states you wrote with evidence. Re-run the checker. Repeat until there are no FAIL lines and the score is at least 95. Any WARN you keep needs one sentence on why.
6. **Return** the inventory path, the checker output, the list of specs written and the status line.

## Output spec
- **Scope**: screen name, route, components with their kinds.
- **Inventory**: `inventory.json`, saved next to the screen's notes.
- **Findings**: one line per FAIL or WARN, each with the component and the state.
- **Specs**: one block per written state: trigger, shows, copy, action, focus, test.
- **Check**: the checker score and the WARN lines kept with reasons.
- **Evidence log**: the search commands run, in order, each with its match count.
- **Status**: `DONE`, `DONE_WITH_CONCERNS` or `BLOCKED`, as the last line of the return.

## 1. Name the kind before the states
Trigger: any component on the screen.
Do: pick the kind first. A table and a button do not need the same states. A static text block needs only long content.
Good: "OrdersTable is a data_view; its header action button is an action."
Bad: "Check all states on everything."

## 2. Use the nine states and no others
Trigger: writing inventory entries.
Do: use `loading`, `empty`, `error`, `partial`, `offline`, `permission_denied`, `long_content`, `many_items` and `success`. If a case fits none of them, it is a variant of one of these, not a new state.
Good: a rate limit banner is `error` with a `recovery` of "Wait 30 s, then Retry".
Bad: `rate_limited_state`, which the checker cannot match to a rule.

## 3. Loading is a skeleton with the real layout
Trigger: a data view or screen that fetches.
Do: draw the skeleton at the same height and columns as the loaded content. A spinner is acceptable only for an action (a button or a dialog submit) and for a region under 200 px tall.
Good: "Eight grey rows, same height as the real rows, columns match, no layout shift."
Bad: a centred spinner in an empty table, which jumps when the rows arrive.

## 4. Empty always has a next action
Trigger: any list, table, panel or search with zero results.
Do: separate "nothing exists yet" from "your filter matched nothing". The first gets a create or import action. The second gets a clear-filters action and the active filters listed.
Good: "No orders yet. Create order. (Filter matched nothing: Clear filters, 2 active.)"
Bad: "No data." (no words that tell the user what to do.)

## 5. Error has a recovery and keeps the input
Trigger: any request that can fail.
Do: show what failed in plain words, a Retry or other action, and a reference (request id or time). Keep the user's input, the selection and the scroll position when the error is recoverable.
Good: "Could not load orders. Retry. Request 7F3A, 14:02."
Bad: "Something went wrong." with no button, which leaves the user with a refresh that loses the form.

## 6. Partial says what is missing
Trigger: a screen where some data loaded and some failed, or a page is capped.
Do: name the missing part, show what is loaded, and give the action that loads the rest.
Good: "Showing 50 of 412 orders. Load more. Billing summary failed to load. Retry."
Bad: a blank card next to a full card with no explanation.

## 7. Offline keeps the last data and says so
Trigger: any screen that can be opened without a connection.
Do: show the last loaded data with its time, a banner that says the app is offline, and state which actions are blocked. Writes are blocked or queued, and the UI says which.
Good: "Offline. Showing data from 13:40. Save is disabled until you reconnect."
Bad: an empty screen, or a save button that appears to work and then silently fails.

## 8. Permission denied says why and who can fix it
Trigger: a screen or action the current role cannot use.
Do: say what the role cannot do, who can grant it, and what the user can do instead. Hide actions the role can never use. Show disabled actions only when the user can get the permission.
Good: "Your role can view orders but not approve them. Ask an account admin."
Bad: a blank page, or a 403 code with nothing else.

## 9. Long content never breaks the layout
Trigger: any text, name, id or cell that can grow.
Do: set a line or width limit, truncate with an ellipsis, and provide the full value in a tooltip, expanded row or detail page. Test with the longest realistic value from the data, not the design sample.
Good: "Customer name truncated at two lines, full name in the detail header."
Bad: a card that grows to 900 px because one name is 140 characters.

## 10. Many items need a bound
Trigger: a list that can exceed about 100 rows.
Do: pick one: paging with the page size stated, virtualization with the row height stated, or a server filter that caps the result. Always show the count.
Good: "Pages of 50. Footer: Showing 50 of 412."
Bad: rendering 5,000 rows into the DOM and calling it a list.

## 11. Not applicable needs a reason
Trigger: any state the component cannot reach.
Do: write `na` with a reason a reviewer can check: "read-only static page, no request", "fixed set of four status codes, cannot overflow".
Good: `{"state": "long_content", "status": "na", "reason": "four fixed status labels"}`.
Bad: leaving the state off the list, which looks the same as forgetting it.

## 12. Every state has a test that renders it
Trigger: the state is written.
Do: write one test per state that renders it by mocking the data or the error, then looks for the visible text and the recovery button by role.
Good: "Mock 403 on orders, expect the text 'Ask an account admin' and no table."
Bad: a test that only checks the success render.

## 13. A spec is more than markup
Trigger: writing a missing state.
Do: write the trigger, what shows, copy, the recovery action, where focus goes, and the test. Markup comes after the spec.
Good: the spec block in `references/state-catalogue.md`, under 10 lines.
Bad: a JSX snippet with no copy and no focus rule.

## 14. Recovery uses the normal control
Trigger: an error or empty action.
Do: use the same button component and the same handler as the normal path. A retry calls the same fetch; a create action opens the same dialog.
Good: "Retry calls refetchOrders(), the same function the initial load uses."
Bad: a separate "reload data" function that skips the cache key and shows stale rows.

## When not to act
- The screen is a design mock with no code and no states drawn. Write the states as a spec list, and say the inventory has no evidence yet.
- The user asks for one state only ("just the empty state"). Audit that one state and skip the rest, marking the others as out of scope in the inventory.
- The component is third-party and its states cannot be changed. Record what it shows and file a note for the owner.
- The product has a legal or regulatory copy requirement for a state. Use the wording from the owner and check only the structure.

## What to return
- The inventory path and the scope (screen, components, kinds).
- The checker output, with its score line.
- One line per spec written: component, state, file where it lives.
- The commands you ran during the inventory, with their match counts, as evidence.
- The status line, last: `DONE`, `DONE_WITH_CONCERNS` (name each open WARN) or `BLOCKED` (name what stopped the audit).

## References
- `references/state-catalogue.md`: the nine states with definitions, spec block, copy patterns and recovery actions.
- `references/inventory-schema.md`: the JSON schema, kinds and the required states for each kind.
- `references/worked-example.md`: a full audit of an orders screen with the inventory, checker output and two written specs.
- `scripts/check_states.py`: dependency-free checker. Run `python scripts/check_states.py inventory.json`. Samples are in `scripts/examples/`.
