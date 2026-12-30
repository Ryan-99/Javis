"""Local personal data and notification outbox. Never execute saved text."""
import argparse
import json
import sqlite3
import time
from datetime import datetime, date, timezone
from pathlib import Path


def timestamp(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("include UTC offset, e.g. +08:00")
    return int(dt.timestamp())


def clean(value):
    value = value.strip()
    if not value or len(value) > 500 or not value.isprintable():
        raise ValueError("expected 1-500 printable characters")
    return value


def configure(sub):
    for name, fields in {
        "remember": "scope key value", "recall": "scope", "forget": "scope key",
        "learn": "scope key value", "review": "scope", "approve": "scope key report",
        "remind": "task when", "cancel": "task", "pending": "", "ack": "event",
        "daily": "day", "watch": ""
    }.items():
        cmd = sub.add_parser(name)
        for field in fields.split():
            kind = {"task": int, "event": int, "day": date.fromisoformat,
                    "when": timestamp, "report": Path}.get(field, clean)
            cmd.add_argument(field, type=kind)


def process(db, a):
    db.execute("BEGIN IMMEDIATE")
    db.execute("""CREATE TABLE IF NOT EXISTS notes(
        scope TEXT, key TEXT, value TEXT, state TEXT, evidence TEXT,
        PRIMARY KEY(scope,key))""")
    db.execute("""CREATE TABLE IF NOT EXISTS alarms(
        event INTEGER PRIMARY KEY AUTOINCREMENT, task INTEGER UNIQUE, at INTEGER)""")
    action = a.action
    if action in ("remember", "learn"):
        state = "preference" if action == "remember" else "candidate"
        db.execute("INSERT INTO notes VALUES(?,?,?,?,NULL)", (a.scope,a.key,a.value,state))
        return {"key": a.key, "state": state}
    if action in ("review","recall"):
        condition = "=" if action == "review" else "!="
        return [dict(r) for r in db.execute(
            f"SELECT key,value,state,evidence FROM notes WHERE scope=? AND state {condition} 'candidate' ORDER BY key",
            (a.scope,))]
    if action == "forget":
        return {"removed": db.execute("DELETE FROM notes WHERE scope=? AND key=?",
                                      (a.scope,a.key)).rowcount}
    if action == "approve":
        report = json.loads(a.report.read_text(encoding="utf-8-sig"))
        if not isinstance(report,dict) or report.get("scope") != a.scope or report.get("key") != a.key:
            raise ValueError("report must match scope and key")
        cases = report.get("cases")
        if not isinstance(cases,list) or len(cases)<2:
            raise ValueError("need a regression and a control")
        fixed = stable = False
        for c in cases:
            if not isinstance(c,dict) or not all(isinstance(c.get(k),str) and c[k].strip()
                                                for k in ("before","after","expected")):
                raise ValueError("invalid case")
            if c["after"] != c["expected"]:
                raise ValueError("failed check")
            fixed |= c["before"] != c["expected"]
            stable |= c["before"] == c["expected"]
        if not (fixed and stable):
            raise ValueError("missing fix or control")
        changed = db.execute("""UPDATE notes SET state='verified', evidence=?
            WHERE scope=? AND key=? AND state='candidate' AND value=?""",
            (json.dumps(cases),a.scope,a.key,report.get("value"))).rowcount
        if not changed:
            raise ValueError("candidate does not match report")
        return {"verified": a.key}
    if action == "remind":
        if not db.execute("SELECT 1 FROM tasks WHERE id=? AND done=0",(a.task,)).fetchone():
            raise ValueError("unknown or closed task")
        db.execute("INSERT OR IGNORE INTO alarms(task,at) VALUES(?,?)",(a.task,a.when))
        r = db.execute("SELECT * FROM alarms WHERE task=?",(a.task,)).fetchone()
        if r["at"] != a.when:
            raise ValueError("cancel previous reminder first")
        return dict(r)
    if action == "cancel":
        return {"cancelled":db.execute("DELETE FROM alarms WHERE task=?",(a.task,)).rowcount}
    if action == "ack":
        return {"acknowledged":db.execute("DELETE FROM alarms WHERE event=? AND at<=?",
                                          (a.event,int(time.time()))).rowcount}
    if action in ("pending","watch"):
        return [dict(r) for r in db.execute("""SELECT event,task,title,at FROM alarms
            JOIN tasks ON task=id WHERE done=0 AND at<=? ORDER BY at,event""",(int(time.time()),))]
    if action == "daily":
        day = a.day.isoformat()
        rows = [dict(r) for r in db.execute("""SELECT id,title,due,at FROM tasks
            LEFT JOIN alarms ON task=id WHERE done=0 ORDER BY due IS NULL,due,at IS NULL,at,id""")]
        counts = dict(overdue=0,today=0,upcoming=0,unscheduled=0)
        for row in rows:
            due = row["due"]
            counts["unscheduled" if not due else "overdue" if due<day else
                   "today" if due==day else "upcoming"] += 1
            if row["at"] is not None:
                row["at"] = datetime.fromtimestamp(row["at"],timezone.utc).isoformat()
        return dict(day=day,counts=counts,focus=rows[:3],tasks=rows)


def watch(db):
    while True:
        with db:
            events = process(db,argparse.Namespace(action="watch"))
            for event in events:
                print("\a"+json.dumps(event,ensure_ascii=False),flush=True)
                db.execute("DELETE FROM alarms WHERE event=?",(event["event"],))
        time.sleep(10)

