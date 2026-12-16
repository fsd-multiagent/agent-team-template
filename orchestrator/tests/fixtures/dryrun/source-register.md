# Source register (dry-run fixture)

A copy of the real register's table shape. `shop.example` is approved for tests only; the other
rows keep their real status.

| Supplier | Domain | Status | Notes |
|---|---|---|---|
| Example shop | `shop.example` | Approved 2026-11-16 | Fixture only |
| supplier-a.example | `supplier-a.example` | Proposed | Not approved: stories that need it are blocked |
| Supplier D | `supplier-d.example` | Rejected | Decision D2 |
