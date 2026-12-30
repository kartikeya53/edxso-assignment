# Load test report
**Method:** k6, 50 virtual users, 50 job creations (`loadtest/k6.js`). Jobs sleep 30–90 s. Reset with `docker compose down -v` between runs.
**Environment:** CPU ___, RAM ___, OS ___, Docker ___, k6 ___
|Metric|1 worker|10 workers|
|---|---|---|
|Requests/s| | |
|p95 response (ms)| | |
|Failed requests| | |
|Peak queue length| | |
|Time to drain| | |

**What broke first:** ___
**Change made:** ___
**Expectation to check, not a result:** one worker averaging 60 s per job needs about 50 minutes for 50 jobs; ten need about 5.
