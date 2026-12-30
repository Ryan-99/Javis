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
    import time
    from datetime import datetime,timezone
    def call(*args):
        return json.loads(run(b,tool,*args))
    run(a,tool,"remember","personal","format","简短")
    assert call("recall","personal")[0]["value"]=="简短"
    assert not call("recall","work")
    assert call("forget","personal","format")["removed"]==1
    assert not call("recall","personal")
    assert call("daily","2026-12-30")["counts"]==dict(overdue=0,today=1,upcoming=1,unscheduled=1)
    run(a,tool,"remind","2","2026-12-30T08:00",ok=False)
    def when(offset):
        return datetime.fromtimestamp(time.time()+offset,timezone.utc).isoformat()
    call("remind","2",when(3600))
    assert not call("pending")
    assert call("cancel","2")["cancelled"]
    event=call("remind","2",when(-1))["event"]
    assert call("pending")==call("pending") and call("pending")[0]["event"]==event
    assert call("ack",str(event))["acknowledged"]
    assert not call("pending")
    call("remind","3",when(-1))
    call("done","3")
    assert not call("pending")
    call("remind","4",when(-1))
    watcher=subprocess.Popen([sys.executable,str(tool),"watch"],cwd=a,env=dict(env,PYTHONIOENCODING="utf-8"),
                             stdout=subprocess.PIPE)
    try:
        for _ in range(20):
            time.sleep(.2)
            if not call("pending"):
                break
        assert not call("pending")
    finally:
        watcher.terminate()
        output=watcher.communicate(timeout=5)[0]
    assert "跟进发布 3" in output.decode()
    call("learn","work","case","use casefold")
    assert not call("recall","work") and call("review","work")
    report=home/"report.json"
    data=dict(scope="work",key="case",value="use casefold",cases=[])
    for raw,expected in [("Straße","strasse"),("ABC","abc")]:
        data["cases"].append(dict(before=raw.lower(),after=raw.casefold(),expected=expected))
    report.write_text(json.dumps(data),encoding="utf8")
    assert call("approve","work","case",str(report))["verified"]=="case"
    assert call("recall","work")[0]["state"]=="verified"
    call("learn","work","bad","use casefold")
    data["key"]="bad"
    data["cases"][1]["after"]="broken"
    report.write_text(json.dumps(data),encoding="utf8")
    run(a,tool,"approve","work","bad",str(report),ok=False)
    assert len(call("recall","work"))==1
    print("PASS: memory, forgetting, daily, queue, ack, foreground delivery, lessons and regression rejection")

