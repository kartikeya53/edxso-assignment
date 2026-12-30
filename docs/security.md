# Runbook
Triage (scope, severity) → Contain (rotate keys, block source, stop worker) → Preserve (`docker compose logs > incident.log`) → Remediate → Recover (deploy, smoke test) → Communicate (users, owner).
# Findings register (fill only with what you actually test)
|ID|Severity|Asset|Evidence|Impact|Fix|Owner|Retest|
|---|---|---|---|---|---|---|---|
# Tests to run
1. Bob requests Alice's job ID: expect 404.
2. Wrong key repeatedly: expect 401 and AuthFailureSpike.
3. 200 rapid requests: expect 429.
4. Check page source and network tab for secrets.
