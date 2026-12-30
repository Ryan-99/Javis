---
name: javis-stack
description: Use for engineering work in this project, including debugging, features, performance, research, review, operations, and delivery. Skip casual chat.
---
# Javis Stack
先明确可观察的目标、约束和最小改动。按任务选workflows.md 中的流程，可组合。简单修改直接执行并做针对性检查。复杂工作先追踪调用者、数据流和失败边界。只读请求保持只读。常规问答不加载工程流程。

## 通用原则
- 从数据结构和不变量开始。外部输入在边界校验，内部用类型或状态机排除非法组合。设计重试时保证幂等，优先隔离共享写入。
- 先删冗余再加逻辑，复用已有实现，减少单次包装和隐藏可变状态。迁移清点全部调用方，验证后移除旧接口。保留用户改动，不顺手扩大范围。
- 把重复劳动变为可重跑脚本，把重复犯错变为测试或检查。分阶段验证实际产物，断言用户可见行为。审查 diff 和反例，区分已证实、推断和未测。交付只讲结果、关键证据、局限。
- 不确定设计可用隔离原型比较。获明确授权时才用多代理，按文件划分所有权，独立提案用相同验收标准评选，争议先寻找反证。没有独立复核时明确是自审。长日志先筛选再总结。
- 服从宿主权限。不自动发送消息、发布、合并、删除、改全局配置或强推。敏感值脱敏。缺失工具时改用本地可验证步骤，说明未覆盖范围。不得虚构后台运行。

## Javis 2
简单问答直接回答。仅按需读取相关模块。用户点名模块时优先使用。涉及方案取舍时读 design-principles，交付前按 project-goals 验收，新技术主张先按 empirical-research 验证。三者可组合。项目默认规则见 policy.json。遇到真实反例先更新本次判断，只有明确授权才修改长期规则。

- [design-principles](skills/design-principles/SKILL.md) — 决定取舍、依赖和自动化边界
- [project-goals](skills/project-goals/SKILL.md) — 确定项目和子模块怎样算完成
- [empirical-research](skills/empirical-research/SKILL.md) — 新想法、因果判断、故障定位和优化
- [architect](skills/architect/SKILL.md) — 跨模块改动、状态或接口设计
- [arena](skills/arena/SKILL.md) — 多个候选实现或昂贵决策
- [interrogate](skills/interrogate/SKILL.md) — 对已有设计或代码做反证审查
- [swarm](skills/swarm/SKILL.md) — 已授权的多代理协作或分工规划
- [benchmark-checklist](skills/benchmark-checklist/SKILL.md) — 评估速度、吞吐或回归主张
- [show-me-your-work](skills/show-me-your-work/SKILL.md) — 长期任务、暂停恢复、需要决策记录

在项目根目录运行 python javis-stack/javis.py route "任务" 可列出建议模块，工具只做提示，不能替代语义判断。check 只检查 Javis 自身。日志只存项目必要信息。读操作不写日志。
