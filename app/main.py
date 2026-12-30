import os, time, uuid, hashlib
from fastapi import FastAPI, Header, HTTPException, Request, Response
from fastapi.responses import FileResponse
from prometheus_client import Counter, Histogram, Gauge, generate_latest
from rq import Retry, Worker
from core import COST, db, redis, queue, log, settle

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
REQ = Counter("http_requests_total", "requests", ["route", "status"])
LAT = Histogram("http_request_seconds", "latency", ["route"])
AUTH = Counter("auth_failures_total", "bad keys")
LIMITED = Counter("rate_limited_total", "429s")
PAGES = Counter("page_views_total", "page loads")
QLEN, WORKERS, JOBS = Gauge("queue_length", "q"), Gauge("workers", "w"), Gauge("jobs", "j", ["status"])
h = lambda k: hashlib.sha256(k.encode()).hexdigest()

@app.on_event("startup")
def init():
    with db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS users(id text PRIMARY KEY, key_hash text UNIQUE, credits int CHECK(credits>=0), reserved int DEFAULT 0)")
        c.execute("CREATE TABLE IF NOT EXISTS jobs(id text PRIMARY KEY, user_id text REFERENCES users, idem text, status text, updated timestamptz DEFAULT now(), UNIQUE(user_id,idem))")
        for u in ("alice", "bob"):
            c.execute("INSERT INTO users VALUES(%s,%s,1000) ON CONFLICT DO NOTHING", (u, h(os.environ[f"{u.upper()}_KEY"])))

@app.middleware("http")
async def observe(request: Request, call_next):
    rid, start, status = str(uuid.uuid4()), time.time(), 500
    try:
        res = await call_next(request); status = res.status_code
        res.headers["X-Request-ID"] = rid
        return res
    finally:
        r = request.scope.get("route"); route = r.path if r else "other"
        REQ.labels(route, status).inc(); LAT.labels(route).observe(time.time() - start)
        log("request", request_id=rid, route=route, status=status)

def user(key):
    with db() as c:
        row = c.execute("SELECT id FROM users WHERE key_hash=%s", (h(key or ""),)).fetchone()
    if not row: AUTH.inc(); raise HTTPException(401, "unauthorized")
    n = redis.incr(f"rl:{row[0]}:{int(time.time()//60)}"); redis.expire(f"rl:{row[0]}:{int(time.time()//60)}", 120)
    if n > int(os.getenv("RATE_LIMIT", "60")): LIMITED.inc(); raise HTTPException(429, "slow down")
    return row[0]

@app.post("/api/generate", status_code=202)
def generate(x_api_key: str = Header(None), idempotency_key: str = Header(..., max_length=100)):
    uid = user(x_api_key); jid = str(uuid.uuid4())
    with db() as c:
        c.execute("SELECT 1 FROM users WHERE id=%s FOR UPDATE", (uid,))
        old = c.execute("SELECT id FROM jobs WHERE user_id=%s AND idem=%s", (uid, idempotency_key)).fetchone()
        if old: return {"job_id": old[0]}
        if not c.execute("UPDATE users SET reserved=reserved+%s WHERE id=%s AND credits-reserved>=%s RETURNING id", (COST, uid, COST)).fetchone():
            raise HTTPException(402, "not enough credits")
        c.execute("INSERT INTO jobs(id,user_id,idem,status) VALUES(%s,%s,%s,'queued')", (jid, uid, idempotency_key))
    try:
        queue.enqueue("tasks.generate", jid, job_id=jid, job_timeout=180, retry=Retry(max=2))
    except Exception:
        settle(jid, False); raise HTTPException(503, "queue unavailable")
    log("job_created", job_id=jid)
    return {"job_id": jid}

@app.get("/api/jobs/{jid}")
def job(jid: str, x_api_key: str = Header(None)):
    uid = user(x_api_key)
    with db() as c:
        row = c.execute("SELECT status FROM jobs WHERE id=%s AND user_id=%s", (jid, uid)).fetchone()
    if not row: raise HTTPException(404, "not found")
    return {"job_id": jid, "status": row[0]}

@app.get("/metrics")
def metrics(authorization: str = Header(None)):
    if authorization != f"Bearer {os.environ['METRICS_TOKEN']}": raise HTTPException(404)
    QLEN.set(len(queue)); WORKERS.set(len(Worker.all(connection=redis)))
    with db() as c: counts = dict(c.execute("SELECT status,count(*) FROM jobs GROUP BY status").fetchall())
    for s in ("queued", "running", "done", "failed"): JOBS.labels(s).set(counts.get(s, 0))
    return Response(generate_latest(), media_type="text/plain")

@app.get("/")
def home(): PAGES.inc(); return FileResponse("index.html")
