#!/usr/bin/env python3
"""Check a UI state inventory (JSON): which required states each component is
missing, and which present states have no recovery action.

Usage:
    python check_states.py inventory.json

Inventory keys (see references/inventory-schema.md):
    screen, route (optional), components: [
        {name, kind, states: [{state, status, recovery, evidence, visual, reason}]}
    ]
Kinds: data_view, screen, form, action, content.

Output: one line per item. OK means satisfied, WARN means kept with a note,
FAIL means missing or unrecoverable. Score is satisfied items over all required
items times 100, minus one point per WARN (maximum deduction 10).
Exit code is always 0.
"""
import argparse
import json
import sys

STATES = {
    "loading", "empty", "error", "partial", "offline",
    "permission_denied", "long_content", "many_items", "success",
}
REQUIRED = {
    "data_view": ["loading", "empty", "error", "partial", "offline",
                  "permission_denied", "long_content", "many_items"],
    "screen": ["loading", "empty", "error", "partial", "offline",
               "permission_denied", "long_content", "many_items"],
    "form": ["loading", "error", "offline", "permission_denied", "success"],
    "action": ["loading", "error", "permission_denied"],
    "content": ["long_content"],
}
RECOVERY = {"empty", "error", "partial", "offline", "permission_denied"}
SKELETON_KINDS = {"data_view", "screen"}


def norm(name):
    return str(name or "").strip().lower().replace(" ", "_").replace("-", "_")


def finish(out, component_count):
    fails = sum(1 for s, _ in out if s == "FAIL")
    warns = sum(1 for s, _ in out if s == "WARN")
    oks = sum(1 for s, _ in out if s == "OK")
    print(f"Counts: OK {oks}, WARN {warns}, FAIL {fails}, components {component_count}")


def main():
    ap = argparse.ArgumentParser(description="Audit a UI state inventory.")
    ap.add_argument("inventory", help="path to inventory.json")
    args = ap.parse_args()

    try:
        with open(args.inventory, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL cannot read inventory: {exc}")
        print("Score: 0/100")
        print("Suggested status: BLOCKED")
        return 0

    out = []
    satisfied = 0
    total = 0
    screen = data.get("screen", "(unnamed screen)") if isinstance(data, dict) else "(unnamed)"
    components = data.get("components") if isinstance(data, dict) else None
    print(f"Screen: {screen}")

    if not isinstance(components, list) or not components:
        out.append(("FAIL", "no components listed"))

    for comp in components or []:
        if not isinstance(comp, dict):
            out.append(("FAIL", "a component entry is not an object"))
            continue
        name = str(comp.get("name", "(unnamed)"))
        kind = norm(comp.get("kind"))
        if kind not in REQUIRED:
            out.append(("FAIL", f"{name}: unknown kind '{comp.get('kind')}'"))
            continue

        entries = {}
        for st in comp.get("states") or []:
            if not isinstance(st, dict):
                out.append(("WARN", f"{name}: a state entry is not an object"))
                continue
            key = norm(st.get("state"))
            if key not in STATES:
                out.append(("WARN", f"{name}: unknown state '{st.get('state')}'"))
                continue
            if key in entries:
                out.append(("WARN", f"{name}: state {key} listed twice, last entry used"))
            entries[key] = st

        comp_sat = 0
        required = REQUIRED[kind]
        for state in required:
            total += 1
            st = entries.get(state)
            status = norm(st.get("status") or "present") if st else "missing"
            if st is None or status == "missing":
                out.append(("FAIL", f"{name}: missing {state}"))
                continue
            if status == "na":
                if str(st.get("reason", "")).strip():
                    satisfied += 1
                    comp_sat += 1
                    out.append(("OK", f"{name}: {state} not applicable ({st.get('reason')})"))
                else:
                    out.append(("FAIL", f"{name}: {state} marked not applicable with no reason"))
                continue
            if status != "present":
                out.append(("WARN", f"{name}: {state} has unknown status '{status}'"))
                continue
            if state in RECOVERY and not str(st.get("recovery", "")).strip():
                out.append(("FAIL", f"{name}: {state} has no recovery action"))
                continue
            satisfied += 1
            comp_sat += 1
            if not str(st.get("evidence", "")).strip():
                out.append(("WARN", f"{name}: {state} present with no evidence (file:line or frame)"))
            else:
                out.append(("OK", f"{name}: {state} present, evidence {st.get('evidence')}"))
            if state == "loading" and kind in SKELETON_KINDS:
                visual = norm(st.get("visual"))
                if visual == "spinner":
                    out.append(("WARN", f"{name}: loading is a spinner on a {kind}; use a skeleton "
                                        f"with the loaded layout"))
                elif not visual:
                    out.append(("WARN", f"{name}: loading visual not stated (skeleton expected)"))

        out.append(("OK" if comp_sat == len(required) else "INFO",
                    f"{name} ({kind}): {comp_sat}/{len(required)} required states satisfied"))

    for status, msg in out:
        if status == "INFO":
            print(f"     {msg}")
        else:
            print(f"{status:4} {msg}")

    fails = sum(1 for s, _ in out if s == "FAIL")
    warns = sum(1 for s, _ in out if s == "WARN")
    finish(out, len(components or []))
    if total:
        base = 100.0 * satisfied / total
    else:
        base = 0.0
    score = max(0, round(base - min(10, warns)))
    print(f"Score: {score}/100")
    if fails:
        status = "BLOCKED"
    elif warns:
        status = "DONE_WITH_CONCERNS"
    else:
        status = "DONE"
    print(f"Suggested status: {status}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
