"""Javis project tools. Python 3.10+, standard library only."""
import argparse
import csv
import hashlib
import json
import math
import re
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent
LOG = PROJECT / ".javis" / "decisions.jsonl"
POLICY = json.loads((ROOT / "policy.json").read_text(encoding="utf-8-sig"))
ROUTES = {
    "design-principles": "选型|取舍|决策|选择|方案|choose|tradeoff",
    "project-goals": "验收|目标|交付|实现|修复|优化|开发|goal|build|fix",
    "empirical-research": "调研|研究|实测|验证|故障|优化|修复|bug|benchmark|research",
    "architect": "架构|重构|接口设计|迁移|refactor",
    "arena": "候选|方案对比|对比方案|比选|原型",
    "interrogate": "审查|反例|质疑|评审|review",
    "swarm": "并行|分工|多代理|多智能体|multi-agent",
    "benchmark-checklist": "性能|提速|耗时|吞吐|基准|benchmark|latency",
    "show-me-your-work": "交接|恢复任务|暂停|决策记录|长任务|handoff",
}

def route(text):
    text = text.lower()
    return [k for k, pattern in ROUTES.items() if k in text or re.search(pattern, text)]

def check():
    index = (ROOT / "SKILL.md").read_text(encoding="utf-8-sig")
    flows = (ROOT / "workflows.md").read_text(encoding="utf-8-sig")
    failures = []
    for k in ROUTES:
        path = f"skills/{k}/SKILL.md"
        body = (ROOT / path).read_text(encoding="utf-8-sig")
        if path not in index or f"name: {k}\n" not in body or "description: " not in body:
            failures.append(k)
    names = set(re.findall(r"^- \*\*([a-z-]+)\*\*", flows, re.M))
    if len(names) != 22:
        failures.append("workflows")
    for goal in POLICY["goals"]:
        if not goal["check"] or not goal["target"]:
            failures.append(goal["id"])
    if failures:
        raise ValueError(failures)
    return dict(modules=len(ROUTES), workflows=len(names), goals=POLICY["goals"])

def bench(path):
    pairs = []
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if (row["equal"] or "").lower() != "true":
                raise ValueError("output mismatch or missing comparison")
            pair = [float(row[k]) for k in ("a_ms", "b_ms")]
            if not all(math.isfinite(x) and x > 0 for x in pair):
                raise ValueError("expected finite positive milliseconds")
            pairs.append(pair)
    if not pairs:
        raise ValueError("empty benchmark")
    ratios = [a/b for a,b in pairs]
    return dict(n=len(pairs), median_ms=list(map(statistics.median, zip(*pairs))),
                paired_a_over_b=statistics.median(ratios), ratio_range=[min(ratios), max(ratios)],
                b_faster=sum(x>1 for x in ratios), exploratory=len(pairs)<5)

def evidence(name):
    p = (PROJECT / name).resolve()
    if not p.is_relative_to(PROJECT) or p == PROJECT or p.is_relative_to(PROJECT / ".javis"):
        raise ValueError("evidence must be a project file outside .javis")
    return p

def digest(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def journal():
    if LOG.resolve() != LOG:
        raise ValueError("redirected journal")
    return LOG

def log(principle, choice, proof, next_step):
    if principle not in POLICY["principles"] or not choice.strip() or not next_step.strip():
        raise ValueError("missing choice, next step or invalid principle")
    if re.search(r"(?i)(password|token|api[_-]?key|secret|密码)\s*[:=]|bearer\s+", choice+" "+next_step+" "+proof):
        raise ValueError("redact sensitive fields")
    p = evidence(proof)
    record = dict(time=datetime.now(timezone.utc).isoformat(), principle=principle, choice=choice,
                  proof=p.relative_to(PROJECT).as_posix(), sha256=digest(p), next_step=next_step)
    path = journal()
    path.parent.mkdir(exist_ok=True)
    with path.open("a", encoding="utf8") as f:
        f.write(json.dumps(record, ensure_ascii=False)+"\n")
    return record

def resume():
    lines = journal().read_text(encoding="utf8").splitlines()
    if not lines:
        raise ValueError("empty journal")
    record = json.loads(lines[-1])
    p = evidence(record["proof"])
    record["evidence"] = ("missing" if not p.is_file() else
                          "unchanged" if digest(p)==record["sha256"] else "changed")
    return record

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    for fn, args in [(check,()),(route,("task",)),(bench,("csv",)),
                     (log,("principle","choice","proof","next_step")),(resume,())]:
        cmd = commands.add_parser(fn.__name__)
        cmd.set_defaults(fn=fn, keys=args)
        for arg in args:
            cmd.add_argument(arg)
    opts = parser.parse_args()
    try:
        result = opts.fn(*(getattr(opts,k) for k in opts.keys))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if opts.fn == resume and result["evidence"] != "unchanged":
            sys.exit(2)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))

