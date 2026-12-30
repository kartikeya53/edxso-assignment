# Trust boundaries
```mermaid
flowchart LR
 subgraph Untrusted
  U[Users / AI agents / scrapers]
 end
 subgraph Edge
  E[Cloudflare: planned]
 end
 subgraph App
  A[API: key auth, ownership check, rate limit]
 end
 subgraph Private
  W[Worker + reconciler]
  R[(Redis)]
  D[(Postgres)]
  M[Prometheus / Grafana]
 end
 U -->|HTTPS| E -->|boundary 1| A
 A -->|boundary 2| R --> W --> D
 A --> D
 M -->|bearer token| A
 CI[GitHub CI: secret, dependency, image scans] -.-> A
```
# Attack surface
|Entry|Who|Data|
|---|---|---|
|`GET /`|anyone|static page|
|`POST /api/generate`|key holder|credits, jobs|
|`GET /api/jobs/{id}`|job owner|status|
|`GET /metrics`|token holder|operational counts|
|Grafana, Prometheus|localhost only|metrics|
|Postgres, Redis|internal network|all data, queue|

No file storage, admin role or third-party API exists in this demo.
# Risk map (from code review; verify by testing)
|Impact \ Likelihood|Low|Medium|High|
|---|---|---|---|
|High|Redis takeover (no password)|DB owner role used by app; API key theft| |
|Medium|Cross-user job access|Vulnerable dependency|No limit on bad-key guessing|
|Low| | |Page scraping|

|Asset|Threat|Control|Evidence to collect|
|---|---|---|---|
|API|abuse|rate limit|scrape test output|
|Jobs|cross-user read|owner filter|Bob gets 404|
|Secrets|leak|.gitignore, gitleaks|CI run|
|DB|over-privilege|none yet|role query|
