# Javis 2.0 · 项目助手

项目入口是根目录 AGENTS.md。普通聊天不触发工程检查。需要时直接说“Javis，比较两个方案，先测再选”或“Javis，恢复上次任务，先核对证据”。模块名是项目内指令，未注册全局斜杠命令。迁移时复制 javis-stack 并合并 AGENTS.md，勿覆盖已有规则。Python 3.10+，无需第三方包。

## 取舍与验收

policy.json 是项目规则来源。P1 至 P5 为本版建议默认值，不代表用户长期偏好。更改规则时先添加会失败的测试或保留案例，运行全部检查，再决定是否长期保留。项目自身验收通过不表示具体业务已完成。

## 本地工具

在项目根目录运行以下命令。route 使用关键词建议，空列表时按语义判断。check 仅检查结构，测试需另跑。

~~~powershell
python javis-stack/javis.py route "实测性能优化"
python javis-stack/javis.py check
python -B -m unittest discover -s javis-stack -v
python javis-stack/javis.py bench javis-stack/example.csv
python javis-stack/javis.py log P2 "采用标准库实现" javis-stack/javis.py "复跑验收"
python javis-stack/javis.py resume
~~~

CSV 为演示数据。a_ms 和 b_ms 为同一负载下配对耗时，equal 是调用方比较结果后填写的 true 或 false。工具不执行候选程序，也无法核实伪造的相等标记。比值大于 1 表示这对数据中 B 更快。少于五对仅提示探索，更多数据也不保证显著性。

日志按行保存在项目 .javis/decisions.jsonl。只记非敏感摘要，简单过滤不能识别所有秘密。请勿提交日志。resume 读取最新一条并核对一份证据文件的内容摘要，变化或丢失时返回 2，需重验。不会自动执行日志文本、保存完整会话或后台运行。

## 来源与边界

三项核心思想参考 https://x.com/DDz9999/status/2137853633626518002 引述的 poteto 说明。以下六个模块为独立适配，保留 pstack 的 MIT 声明。没有复制云端执行器、多模型路由或 Cursor 插件接口。单代理模式可做串行原型和自审，不能声称独立评审。

- [architect](https://github.com/cursor/plugins/blob/main/pstack/skills/architect/SKILL.md)
- [arena](https://github.com/cursor/plugins/blob/main/pstack/skills/arena/SKILL.md)
- [interrogate](https://github.com/cursor/plugins/blob/main/pstack/skills/interrogate/SKILL.md)
- [swarm](https://github.com/cursor/plugins/blob/main/pstack/skills/swarm/SKILL.md)
- [benchmark-checklist](https://github.com/cursor/plugins/blob/main/pstack/skills/benchmark-checklist/SKILL.md)
- [show-me-your-work](https://github.com/cursor/plugins/blob/main/pstack/skills/show-me-your-work/SKILL.md)

## 22 workflows
- [investigation](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/investigation.md)
- [bug-fix](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/bug-fix.md)
- [perf-issue](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/perf-issue.md)
- [hillclimb](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/hillclimb.md)
- [runtime-forensics](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/runtime-forensics.md)
- [trace-forensics](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/trace-forensics.md)
- [feature](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/feature.md)
- [refactoring](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/refactoring.md)
- [prototype](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/prototype.md)
- [visual-parity](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/visual-parity.md)
- [authoring-a-skill](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/authoring-a-skill.md)
- [eval](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/eval.md)
- [babysit](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/babysit.md)
- [shipping](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/shipping.md)
- [autonomous-run](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/autonomous-run.md)
- [autopilot-full](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/autopilot-full.md)
- [autopilot-stack](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/autopilot-stack.md)
- [session-pickup](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/session-pickup.md)
- [pause-safely](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/pause-safely.md)
- [multi-phase-plan](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/multi-phase-plan.md)
- [worktree-cleanup](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/worktree-cleanup.md)
- [opening-a-pr](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/opening-a-pr.md)
