# EDXSO Assignment 1: reliable AI video jobs (all data fictional)
## Setup
`cp .env.example .env` (change every value), then `docker compose up -d --build`.
App :8000, Prometheus :9090 (see /alerts), Grafana :3000 (admin).
Scale: `docker compose up -d --scale worker=10`. Rollback: `git checkout <last-good-tag> && docker compose up -d --build`.
Load test: `KEY=<ALICE_KEY> k6 run loadtest/k6.js`
## Architecture
```mermaid
flowchart LR
 U[User] -->|untrusted| E[Edge: Cloudflare, planned] --> A[API: auth, rate limit]
 subgraph Private network
  A --> P[(Postgres)]
  A --> R[(Redis queue)] --> W[Worker] --> P
  C[Reconciler] --> P
  M[Prometheus] --> A
  G[Grafana] --> M
 end
```
## Credits
Reserved on create, deducted only on success, released on final failure. Settlement is one guarded status change, so retries cannot double-charge. Idempotency-Key stops duplicate jobs. The reconciler releases abandoned jobs.
## Known limitations
No Cloudflare config, TLS, Supabase/RLS or file storage. API keys stand in for login. Alerts show in Prometheus only (no notifications). The app uses the database owner role. No DB migrations.
## AI use
Claude (Anthropic) generated the first version of the code and docs. Verified by me: _fill in_.
