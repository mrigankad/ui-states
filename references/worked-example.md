# Worked example: the orders screen

This example is illustrative. The screen, the search results and the specs show the method; they are not a run on a real codebase. The audit runs in five steps on a screen with an orders table, a create dialog and an export button.

## 1. Scope gate

- Screen: Orders, route `/orders`.
- Components: `OrdersTable` (data_view), `CreateOrderDialog` (form), `ExportButton` (action).
- Question from the owner: "Is the table ready for the Q2 release?" Scope is the table and the dialog. The export button is included because it calls the server.

## 2. Inventory with evidence

Commands run, with match counts:

```
grep -rn "isLoading" src/orders          -> 3 matches
grep -rn "EmptyState" src/orders         -> 1 match (OrdersTable.tsx:58)
grep -rn "onError" src/orders            -> 2 matches (useOrders.ts:22, CreateOrderDialog.tsx:64)
grep -rn "offline" src                   -> 1 match (useOffline.ts:12)
grep -rn "403" src/orders                -> 0 matches
grep -rn "Skeleton" src/orders           -> 0 matches
```

What the search showed:
- The table has a loading flag, but it renders a centred spinner (`visual: spinner`). The checker flags this.
- Empty state exists, but its action button is empty in the first draft (`recovery: ""`).
- The error branch in the hook is there, but the table does not render a retry action.
- No partial state. No 403 handling. The offline hook is global and not wired to the table.

The first draft of the inventory is `scripts/examples/inventory.bad.json`, which has the same faults.

## 3. Checker run, first pass

Output of `python -I scripts/check_states.py scripts/examples/inventory.bad.json`, which carries the same faults as the first draft:

```
WARN OrdersTable: unknown state 'rate limited'
WARN OrdersTable: loading present with no evidence (file:line or frame)
WARN OrdersTable: loading is a spinner on a data_view; use a skeleton with the loaded layout
FAIL OrdersTable: empty has no recovery action
FAIL OrdersTable: error has no recovery action
FAIL OrdersTable: missing partial
FAIL OrdersTable: missing offline
FAIL OrdersTable: permission_denied marked not applicable with no reason
FAIL OrdersTable: missing long_content
     OrdersTable (data_view): 2/8 required states satisfied
FAIL CreateOrderDialog: missing offline
FAIL CreateOrderDialog: missing permission_denied
FAIL StatusBadge: unknown kind 'table'
Score: 35/100
Suggested status: BLOCKED
```

The bad file also has a `rate limited` state that the checker does not know, a spinner on a data view, and a component with an invalid kind. Each one is a line in the output above.

## 4. Written specs

Two of the missing states are shown here as specs. The rest follow the same template: one block per state, under 10 lines.

Spec A, the missing permission state on the table:

```
Component: OrdersTable
State: permission_denied
Trigger: GET /orders returns 403
Shows: notice panel in place of the table, same width, no skeleton
Copy: "Your role can view orders but not approve them. Ask an account admin."
Action: link "Request access" to /access/request?scope=orders
Focus: moves to the notice heading on render
Test: mock 403, expect heading "Orders" and the copy text, no table role
```

Spec B, the skeleton for loading:

```
Component: OrdersTable
State: loading
Trigger: query is pending and no cached rows exist
Shows: eight grey rows at the real row height, same column widths
Copy: none
Action: none; after 10 s show "Still loading. Retry." with a Retry button
Focus: unchanged, the table keeps its place in the tab order
Test: hold the request pending, expect eight rows with aria-busy="true"
```

## 5. Check and fix, second pass

After the specs were built, the inventory was updated. Each new state points to the line that renders it, and the na reasons were written for the two states that cannot happen. The result is `scripts/examples/inventory.sample.json`.

```
Counts: OK 19, WARN 0, FAIL 0, components 3
Score: 100/100
Suggested status: DONE
```

## Status

`DONE`. The table, the dialog and the button have every required state with evidence. The offline state is wired to the table, which the code search confirmed at `src/orders/useOffline.ts:12`.
