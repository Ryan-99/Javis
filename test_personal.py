import os
import subprocess
import sys
import tempfile
import json
from pathlib import Path

root = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as temp:
    home = Path(temp).resolve()
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
    a, b = home/"alpha", home/"beta"
    a.mkdir()
    b.mkdir()
    def run(folder, script, *args, ok=True):
        res = subprocess.run([sys.executable, str(script), *args], cwd=folder, env=env,
                             capture_output=True, text=True)
        assert (res.returncode == 0) == ok, res
        return res.stdout
    run(a, root/"install.py")
    run(b, root/"install.py", ok=False)
    base = home/".agents/skills/javis"
    assert (base/"SKILL.md").is_file()
    tool = base/"scripts/tasks.py"
    assert json.loads(run(a, tool, "brief")) == []
    for i, due in enumerate(["2026-12-29", "2026-12-30", "2027-01-01", None]):
        args = ["add"] + (["--due", due] if due else []) + ["--", "跟进发布 "+str(i)]
        assert json.loads(run(a,tool,*args))["created"]
        assert not json.loads(run(b,tool,*args))["created"]
    def brief():
        return json.loads(run(b, tool, "brief", "--day", "2026-12-30"))
    assert [r["status"] for r in brief()] == ["overdue","today","upcoming","unscheduled"]
    run(b,tool,"done","1")
    assert [r["id"] for r in brief()] == [2,3,4]
    run(a,tool,"done","1",ok=False)
    run(a,tool,"add","--due","2026-02-30","bad",ok=False)
    assert not list(a.iterdir()) and not list(b.iterdir())
    print("PASS: install, overwrite protection, two projects, dedup, briefing, completion, invalid date, isolation")
