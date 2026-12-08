# Inventory schema

The inventory is one JSON file per screen. The checker reads it. Save it next to the screen's notes as `inventory.json`.

## Shape

```json
{
  "screen": "Orders",
  "route": "/orders",
  "components": [
    {
      "name": "OrdersTable",
      "kind": "data_view",
      "states": [
        {"state": "loading", "status": "present", "visual": "skeleton",
         "evidence": "src/orders/OrdersTable.tsx:41"},
        {"state": "empty", "status": "present", "recovery": "Create order button",
         "evidence": "src/orders/OrdersTable.tsx:58"},
        {"state": "error", "status": "present", "recovery": "Retry button",
         "evidence": "src/orders/useOrders.ts:22"},
        {"state": "partial", "status": "missing"},
        {"state": "offline", "status": "missing"},
        {"state": "permission_denied", "status": "na", "reason": "route guard handles access before the table"},
        {"state": "long_content", "status": "present", "recovery": "Full name in detail page",
         "evidence": "src/orders/OrderRow.tsx:19"},
        {"state": "many_items", "status": "present", "recovery": "Pages of 50",
         "evidence": "src/orders/useOrders.ts:9"}
      ]
    }
  ]
}
```

## Top-level keys

| Key | Required | Meaning |
|---|---|---|
| screen | yes | Screen name, used in the output. |
| route | no | Route or URL, for the report. |
| components | yes | List of components on the screen. An empty list fails. |

## Component keys

| Key | Required | Meaning |
|---|---|---|
| name | yes | Component name as it appears in code or design. |
| kind | yes | One of `data_view`, `screen`, `form`, `action`, `content`. |
| states | yes | List of state entries. |

## Kinds and their required states

| Kind | Required states | Typical components |
|---|---|---|
| data_view | loading, empty, error, partial, offline, permission_denied, long_content, many_items | tables, lists, feeds, dashboard panels |
| screen | loading, empty, error, partial, offline, permission_denied, long_content, many_items | a full page that composes data views |
| form | loading, error, offline, permission_denied, success | forms, dialogs with submit |
| action | loading, error, permission_denied | buttons and menu actions that call the server |
| content | long_content | static text blocks, cards with fixed fields |

## State entry keys

| Key | Required | Meaning |
|---|---|---|
| state | yes | One of the nine names: loading, empty, error, partial, offline, permission_denied, long_content, many_items, success. Spaces and hyphens are accepted and normalised. |
| status | no (default `present`) | `present`, `missing` or `na`. |
| evidence | yes for `present` | File and line, or design frame id. A WARN is raised when it is missing. |
| recovery | yes for `present` in empty, error, partial, offline, permission_denied | The action the user can take now. |
| visual | no | For loading: `skeleton`, `spinner` or `none`. A spinner on a data view is a WARN. |
| reason | yes for `na` | Why the state cannot happen. A missing reason is a FAIL. |

## Scoring

- Each required state for each component is one item.
- An item is satisfied when the state is `present` and, for recovery states, has a recovery; or when it is `na` with a reason.
- Score is the satisfied items over all items, times 100, minus 1 point per WARN line (to a maximum deduction of 10).
- Any FAIL means the status is `BLOCKED`. Any WARN with no FAIL means `DONE_WITH_CONCERNS`. Otherwise `DONE`.
