import os, json, logging, psycopg
from redis import Redis
from rq import Queue
COST = 10
redis = Redis.from_url(os.environ["REDIS_URL"])
queue = Queue("gen", connection=redis)
def db(): return psycopg.connect(os.environ["DATABASE_URL"])
logging.basicConfig(level=logging.INFO, format="%(message)s")
def log(event, **kw): logging.info(json.dumps({"event": event, **kw}))
def settle(job_id, ok):
    """Idempotent: only the first final transition moves credits."""
    with db() as c:
        row = c.execute("UPDATE jobs SET status=%s, updated=now() WHERE id=%s AND status IN ('queued','running') RETURNING user_id",
                        ("done" if ok else "failed", job_id)).fetchone()
        if row:
            c.execute("UPDATE users SET reserved=reserved-%s, credits=credits-%s WHERE id=%s", (COST, COST if ok else 0, row[0]))
            log("job_settled", job_id=job_id, ok=ok)
