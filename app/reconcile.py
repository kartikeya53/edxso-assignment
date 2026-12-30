import time
from core import db, settle
while True:
    try:
        with db() as c:
            stale = c.execute("SELECT id FROM jobs WHERE (status='running' AND updated < now()-interval '8 min') OR (status='queued' AND updated < now()-interval '2 hour')").fetchall()
        for (j,) in stale: settle(j, False)
    except Exception as e: print(e, flush=True)
    time.sleep(60)
