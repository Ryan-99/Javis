"""A local inbox shared by projects under one OS user."""
import argparse
import personal
import json
import sqlite3
from datetime import date
from pathlib import Path


def day(value):
    return date.fromisoformat(value).isoformat()


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    add = sub.add_parser("add")
    add.add_argument("--due", type=day)
    add.add_argument("title")
    sub.add_parser("brief").add_argument("--day", type=day, default=date.today().isoformat())
    sub.add_parser("done").add_argument("id", type=int)
    personal.configure(sub)
    args = parser.parse_args()
    home = Path.home() / ".javis-personal"
    path = home / "tasks.sqlite3"
    if home.resolve() != home.absolute() or path.is_symlink():
        parser.error("redirected storage")
    if args.action == "brief" and not path.exists():
        print("[]")
        return
    home.mkdir(mode=0o700, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, title TEXT, due TEXT, done INTEGER DEFAULT 0)")
        if args.action == "add":
            title = args.title.strip()
            if not title or len(title) > 500:
                parser.error("expected 1 to 500 characters")
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT id FROM tasks WHERE title=? AND due IS ? AND done=0",
                             (title, args.due)).fetchone()
            key = row[0] if row else db.execute("INSERT INTO tasks(title,due) VALUES(?,?)",
                                                (title, args.due)).lastrowid
            result = dict(id=key, title=title, due=args.due, created=row is None)
        elif args.action == "done":
            if not db.execute("UPDATE tasks SET done=1 WHERE id=? AND done=0", (args.id,)).rowcount:
                parser.error("no such open task")
            result = dict(id=args.id, done=True)
        elif args.action == "watch":
            personal.watch(db)
            return
        elif args.action != "brief":
            result = personal.process(db,args)
        else:
            result = [dict(r) for r in db.execute("""
                SELECT id,title,due,CASE WHEN due IS NULL THEN 'unscheduled'
                WHEN due < ? THEN 'overdue' WHEN due = ? THEN 'today' ELSE 'upcoming' END AS status
                FROM tasks WHERE done=0 ORDER BY due IS NULL,due,id""", (args.day,args.day))]
    db.close()
    print(json.dumps(result))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, sqlite3.Error, OSError) as exc:
        raise SystemExit(str(exc))
