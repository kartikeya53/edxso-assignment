import os, random, time
from rq import get_current_job
from core import db, log, settle
def generate(job_id):
    with db() as c:
        if not c.execute("UPDATE jobs SET status='running', updated=now() WHERE id=%s AND status IN ('queued','running') RETURNING id", (job_id,)).fetchone():
            return
    try:
        time.sleep(random.randint(30, 90))
        if random.random() < float(os.getenv("FAIL_RATE", "0")): raise RuntimeError("simulated failure")
    except Exception as e:
        log("job_attempt_failed", job_id=job_id, error=str(e))
        if not get_current_job().retries_left: settle(job_id, False)
        raise
    settle(job_id, True)
