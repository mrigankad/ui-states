# State catalogue

Nine states. Use these names in the inventory. Each entry gives the definition, the rule, copy patterns, a recovery pattern and a spec block to fill in.

## loading
- **Definition**: a request is in flight and nothing from it is on screen yet.
- **Rule**: data views and screens show a skeleton with the loaded layout (same rows, columns and heights). Actions show a pending state on the button. Regions under 200 px may show a spinner.
- **Recovery**: not required, but set a limit. After 10 s show "Still loading. Cancel or Retry", so the user is never stuck.
- **Copy**: none for the skeleton. For the timeout: "Still loading. Retry."

## empty
- **Definition**: the request succeeded and returned zero items, or a filter removed all items.
- **Rule**: two variants. "Nothing exists yet" gets a create or import action. "Filter matched nothing" gets a clear-filters action and lists the active filters.
- **Recovery**: required.
- **Copy patterns**: "No orders yet. Create order." / "No orders match. 2 filters active. Clear filters."

## error
- **Definition**: the request or action failed for a reason other than permission or connection.
- **Rule**: say what failed in plain words, give one action, show a reference (request id or time), keep the user's input.
- **Recovery**: required. Retry for transient errors. Contact or reload for persistent ones. Never a bare message.
- **Copy patterns**: "Could not load orders. Retry. Request 7F3A." / "Could not save. Your changes are kept. Try again."

## partial
- **Definition**: some of the data or sections loaded and some did not, or the view is capped by a server limit.
- **Rule**: name the missing part, show what is loaded, and give the action that loads the rest.
- **Recovery**: required.
- **Copy patterns**: "Showing 50 of 412. Load more." / "Billing summary did not load. Retry."

## offline
- **Definition**: the device has no connection, or the app detects the request cannot reach the server.
- **Rule**: keep the last loaded data with its time, show an offline banner, and disable or queue writes with a visible label.
- **Recovery**: required, usually "Retry when online" with automatic retry on reconnect.
- **Copy patterns**: "You are offline. Showing data from 13:40." / "Save is disabled until you reconnect."

## permission_denied
- **Definition**: the current user's role does not allow the view or the action.
- **Rule**: say what the role cannot do and who can grant it. Hide actions the role can never use. Show disabled actions only when a grant is possible.
- **Recovery**: required, a route to the person or form that grants access, or the view the user can use instead.
- **Copy patterns**: "Your role can view orders but not approve them. Ask an account admin." / "You need the billing role to see invoices."

## long_content
- **Definition**: text or a value is longer than the space designed for it.
- **Rule**: limit lines or width, truncate with an ellipsis, and keep the full value reachable (tooltip, expand, detail page). Test with the longest real value.
- **Recovery**: a path to the full value. Not required by the checker, but the spec must name it.
- **Copy patterns**: "Customer name, two lines, full name in the header of the detail page."

## many_items
- **Definition**: the collection is large enough to slow the screen or overflow the page (about 100 rows or more).
- **Rule**: paging with a stated size, virtualization with a stated row height, or a server filter. Always show the count.
- **Recovery**: a way to narrow or move through the set (page, filter, search).
- **Copy patterns**: "Showing 1 to 50 of 5,412." / "Filter by status to narrow the list."

## success
- **Definition**: the data is loaded and the action completed.
- **Rule**: state what changed, and move focus to the changed item. Success messages use a live region, not a modal.
- **Recovery**: not applicable.
- **Copy patterns**: "Order 1042 saved." with focus on the row.

## Spec block

Fill this for every missing state. Keep it under 10 lines.

```
Component: <name>
State: <one of the nine names>
Trigger: <the condition in the code or data>
Shows: <layout or visual, one line>
Copy: "<exact words>"
Action: <button or link, and the handler it calls>
Focus: <where focus goes when the state appears or after the action>
Test: <role and visible text the test looks for>
```

## Example spec

```
Component: OrdersTable
State: permission_denied
Trigger: GET /orders returns 403
Shows: the table area replaced by a notice panel, same width, no skeleton
Copy: "Your role can view orders but not approve them. Ask an account admin."
Action: link "Request access" to /access/request?scope=orders, handler navigates
Focus: moves to the notice heading on render
Test: mock 403, expect role heading "Orders" with the copy text and no table role
```
