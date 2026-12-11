"""Opt-in local organic campaign slices using the existing worker and durable lease."""
import hashlib
import os
from pathlib import Path
import re
import time

from .contract import load, Rejected
from .queue import count_env

MIN_MEMORY=384*1024**2
MIN_FREE=256*1024**2
HASH=re.compile(r"[0-9a-f]{64}")
STAGE=re.compile(r"(wood-v1|foliage-v1|rock-v1)-(surface|geometry|distribution)-(fit|evaluate)")
TERMINAL={"completed","failed","timeout","start_failed","invalid_state"}


def enabled():
    return os.environ.get("A7_ORGANIC_ENABLED","0")=="1"


def available_memory():
    try:
        root=Path("/sys/fs/cgroup")
        limit=int((root/"memory.max").read_text())
        used=int((root/"memory.current").read_text())
        return limit>=MIN_MEMORY and limit-used>=MIN_FREE
    except (OSError,ValueError):
        return False


class Schedule:
    def __init__(self,queue,task_timeout):
        self.queue=queue
        self.sha=os.environ.get("A7_ORGANIC_CONFIG_SHA","")
        if not HASH.fullmatch(self.sha):
            raise Rejected("organic campaign requires pinned config SHA256")
        self.config=queue.root/"organic-input"/"campaign.json"
        self.output=queue.root/"organic-campaigns"/self.sha
        self.interval=count_env("A7_ORGANIC_INTERVAL",60,10,86400)
        self.timeout=task_timeout
        with queue.transaction() as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS organic_schedule(
                id INTEGER PRIMARY KEY CHECK(id=1), config_sha TEXT NOT NULL,
                running INTEGER NOT NULL DEFAULT 0, next_at INTEGER NOT NULL DEFAULT 0,
                result TEXT NOT NULL DEFAULT 'waiting')""")
            conn.execute("INSERT OR IGNORE INTO organic_schedule(id,config_sha) VALUES(1,?)",(self.sha,))
            conn.execute("""UPDATE organic_schedule SET config_sha=?,running=0,next_at=0,result='waiting'
                            WHERE id=1 AND config_sha<>?""",(self.sha,self.sha))

    def config_ok(self):
        try:
            if self.config.is_symlink() or not self.config.resolve().is_relative_to(self.queue.root):
                return False
            if self.config.stat().st_size>65536:
                return False
            raw=self.config.read_bytes()
            cfg=load(raw,65536)
            return (hashlib.sha256(raw).hexdigest()==self.sha
                    and cfg["schema"]=="A7_ORGANIC_CAMPAIGN_V1"
                    and type(cfg["timeoutSeconds"]) is int
                    and 1<=cfg["timeoutSeconds"]<=self.timeout-5)
        except (OSError,ValueError,KeyError,TypeError):
            return False

    def claim(self):
        if not self.config_ok() or not available_memory():
            return False
        now=int(time.time())
        with self.queue.transaction() as conn:
            if any(self.queue.controls(conn).values()):
                return False
            if conn.execute("SELECT 1 FROM jobs WHERE status IN ('queued','running') LIMIT 1").fetchone():
                return False
            for table,query in (("drive_active","SELECT count(*) FROM drive_active"),
                                ("neural_schedule","SELECT running FROM neural_schedule WHERE id=1")):
                if conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(table,)).fetchone():
                    row=conn.execute(query).fetchone()
                    if row and row[0]:
                        return False
            return conn.execute("""UPDATE organic_schedule SET running=1,result='running',next_at=?
               WHERE id=1 AND config_sha=? AND running=0 AND next_at<=?
               AND result IN ('waiting','interrupted')""",(now+self.interval,self.sha,now)).rowcount==1

    def arguments(self):
        args=["--config",str(self.config),"--config-sha",self.sha,
              "--output",str(self.output),"--stage-limit","1"]
        # Resume also covers an empty directory left by interrupted startup.
        # The executor reconciles it under its exclusive lock, not here.
        if self.output.exists():
            args.append("--resume")
        return args

    def progress(self):
        path=self.output/"state.json"
        if not path.exists():
            return None
        if path.is_symlink() or path.stat().st_size>65536:
            raise Rejected("invalid organic state")
        data=load(path.read_bytes(),65536)
        steps=data["steps"]; completed=data["completed"]; current=data["current"]
        if (data["schema"]!="A7_ORGANIC_CAMPAIGN_STATE_V1"
                or data["configSha256"]!=self.sha
                or not isinstance(steps,list) or not 1<=len(steps)<=18
                or any(not isinstance(s,str) or not STAGE.fullmatch(s) for s in steps)
                or len(set(steps))!=len(steps) or not isinstance(completed,dict)
                or set(completed)!=set(steps[:len(completed)])
                or current is not None and current not in steps
                or data["status"] not in ("running","waiting","failed","completed")
                or data["status"]=="completed" and len(completed)!=len(steps)):
            raise Rejected("invalid organic state")
        return {"completed":len(completed),"total":len(steps),"current":current,
                "status":data["status"]}

    def finish(self,result):
        if result=="success":
            try:
                progress=self.progress()
                result=progress["status"] if progress else "invalid_state"
                if result not in ("completed","waiting"):
                    result="invalid_state"
            except (OSError,ValueError,KeyError,TypeError):
                result="invalid_state"
        with self.queue.transaction() as conn:
            conn.execute("""UPDATE organic_schedule SET running=0,result=?
                            WHERE id=1 AND config_sha=? AND running=1""",(result,self.sha))

    def status(self):
        with self.queue.transaction() as conn:
            row=conn.execute("SELECT running,next_at,result FROM organic_schedule WHERE id=1").fetchone()
        try:
            progress=self.progress()
        except (OSError,ValueError,KeyError,TypeError):
            progress=None
        state=row["result"]
        if state=="waiting" and not self.config_ok():
            state="waiting_config"
        return {"version":1,"enabled":True,"state":state,"running":bool(row["running"]),
                "nextAt":row["next_at"],"completed":progress["completed"] if progress else 0,
                "total":progress["total"] if progress else None,
                "current":progress["current"] if progress else None,
                "configSha256":self.sha}
