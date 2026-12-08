# Contributing to ui-states

- A new state name needs a definition, a rule, a recovery pattern and a spec block in `references/state-catalogue.md`, and a line in the checker's `STATES` set.
- A new kind needs a row in the kinds table in `references/inventory-schema.md` and an entry in the checker's `REQUIRED` map.
- Keep the checker dependency-free and exit 0. Run `python -I scripts/check_states.py` on both samples before you open a change.
- Examples use neutral screen names. No product or person names.
