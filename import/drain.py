import sys, time, traceback, os
os.chdir(r"D:\MJ Electricals\POS\backend")
sys.path.insert(0, r"D:\MJ Electricals\POS\backend")
os.environ["POS_MODE"] = "local"
os.environ["LOCAL_DATABASE_URL"] = "sqlite:///D:/MJ Electricals/POS/backend/data/mjpos_local.db"
os.environ["PYTHONUTF8"] = "1"
from app.core import dns_cache; dns_cache.install()
from sqlalchemy.orm import Session
from app.core.database import engine
from app.services import sync

_, CS = sync._cloud()
round_ = 0
while True:
    left = sync.pending_count()
    print(time.strftime("%H:%M:%S"), "pending", left, flush=True)
    if left == 0:
        break
    ldb = Session(engine); cdb = CS()
    t0 = time.time()
    try:
        n = sync.push_outbox(ldb, cdb)
        print("  pushed", n, "in", round(time.time() - t0, 1), "s", flush=True)
    except Exception:
        traceback.print_exc()
        time.sleep(5)
    finally:
        ldb.close(); cdb.close()
print("DONE", flush=True)
