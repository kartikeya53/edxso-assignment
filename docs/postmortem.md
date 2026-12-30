# Blameless postmortem: video generation outage (fictional)
## Summary
A manual Friday-morning frontend deploy shipped with the API address `http://localhost:8000/api`. Each Generate click failed in the user's browser setup while credits were still deducted. The old version was restored manually.
## Impact
- 312 generations failed and their credits had not been refunded at recovery.
- About 3h50m from first failure (10:20) to restore (14:10).
- Sign-ups continued, so new users met a broken product. Number of affected users: unknown until the data is queried.
## Timeline (IST)
|Time|Event|
|---|---|
|10:05|Frontend deployed manually|
|10:20|Sign-ups continue; generations fail; credits deducted|
|12:40|First complaint by WhatsApp (2h20m after failures began)|
|13:30|Developer finds the localhost address (50 min later)|
|14:10|Old version restored manually|
## Root cause and contributing factors
The direct cause was a development API address in a production build. It reached users because nothing checked the built frontend, deployment was manual with no smoke test, and rollback was not automated. Credit loss was a separate design fault: charging did not depend on a successful result.

The incident does not explain how credits were deducted if requests never reached the production API. A separate charging call is one hypothesis; confirm it from billing logs.
## Detection gap
No alert covered "users are active but no generate requests arrive". Server error rates can stay normal when requests never reach the server. Detection depended on a customer.
## What went well / badly
Well: an old version was available. Badly: slow detection, slow diagnosis, no refund process.
## Corrective actions
|Action|Owner (fictional)|Priority|Done when|
|---|---|---|---|
|Relative API URL, CI check|Frontend lead|P0|CI fails on localhost|
|Charge only on success|Backend lead|P0|failure test shows no charge|
|Refund affected users|Support + Backend|P0|ledger total verified|
|Smoke test after deploy|DevOps|P0|bad release is stopped|
|No-generate-traffic alert|DevOps|P1|fires within 5 min in a drill|
|Automated deploy and rollback|DevOps|P1|rollback rehearsed|
|Deploy approval, avoid Fridays without cover|Engineering manager|P2|policy adopted|
## Reconciliation and refunds
1. Freeze changes to the billing records and take a backup.
2. Select charges between 10:05 and 14:10 that have no successful generation.
3. Compare with the 312 failures and investigate differences.
4. Refund in one transaction per job, keyed by job ID so reruns cannot refund twice.
5. Check balances, then message affected users with the amount returned.
## Prevention
The CI check and smoke test would block the release. The traffic alert (4-minute window) is designed to detect it within five minutes, but needs a drill to confirm. Success-only charging limits harm if something similar slips through.
