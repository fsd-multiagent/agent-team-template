# Source register

- **Owner:** TEMPLATE: your name (the only person who approves an external system)
- **Maintained by:** Aglaia (Knowledge Keeper), who changes facts only; rows drafted by Veronel (Security & Compliance)
- **Read by:** the guard hook (`.claude/hooks/guard.py`, rule G4), Zamolxe (Orchestrator) when it decides which stories may run, and Veronel (Security & Compliance) at stages 3, 4 and 7

An external system is any service, API or site the product contacts that the team does not own. Not legal advice: this register records what was checked, when, and who decided.

## How an external system gets approved

1. Veronel (Security & Compliance) or a person checks its terms, published limits (API quota, robots.txt) and whether the product's use is allowed.
2. If every check passes, the row's Status becomes `Proposed`. Otherwise it stays `Not checked`, or becomes `Rejected` with a reason.
3. **Only the owner** changes Status to `Approved YYYY-MM-DD`, by editing this file by hand in their own PR. Agents are blocked from doing it (guard rule G5, `security-compliance.md` S-1).
4. Until a row says `Approved`, agent sessions cannot reach that domain (guard rule G4), stories that list it in `sources` stay blocked, and the product must not call it (S-1).
5. To stop using one, set Status to `Retired YYYY-MM-DD` and turn on its kill switch (S-8). Never delete a row.

| Status | Meaning |
|---|---|
| `Not checked` | No complete check yet. Blocked |
| `Proposed` | All checks passed; waiting for the owner. Blocked |
| `Approved YYYY-MM-DD` | The owner approved it |
| `Rejected` | Fails a check; the reason is in Notes. Blocked |
| `Retired YYYY-MM-DD` | Was approved, no longer used. Blocked |

## External systems

The guard and the orchestrator read the `Domain` and `Status` columns. Keep one domain per row, with no scheme and no `www.`. Leave the table empty if the product contacts nothing external.

| System | Domain | Status | Terms | Limits | Checked | Notes |
|---|---|---|---|---|---|---|
