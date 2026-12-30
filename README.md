# Javis 🥔

**凌晨两点，AI 说「快了 20 倍」。你终于可以放心睡了吗？**

> 你：等等，新版返回了几条数据？  
> Javis：零条。  
> 你：旧版呢？  
> Javis：一万条。今晚先别发版。

这段对话是虚构的。下面这个拒绝给错误结果算加速比的小实验，你可以自己跑。

Javis 是给 Codex 用的一套工程技能和 Python 小工具。你可以让它比较方案、追查故障、核对验收条件，也可以在第二天接着昨天的证据往下查。

**[9 个技能](javis-stack/SKILL.md) · [22 条工作流](javis-stack/workflows.md) · [5 个命令](javis-stack/README.md) · Python 3.10+ · 只用标准库**

## 先骗它一次

下载并解压仓库，在根目录运行下面的命令。Windows 使用 `python`，需要时换成 `python3`。

```sh
python javis-stack/javis.py bench wrong-answer.csv
```

[这份演示数据](wrong-answer.csv)里，A 用了 100 毫秒，B 只用了 5 毫秒。但最后一栏写着 `false`，说明两次输出不同。你应该看到这句报错，退出码为 2。

```text
output mismatch or missing comparison
```

再给它一份输出相同的[演示数据](javis-stack/example.csv)。

```sh
python javis-stack/javis.py bench javis-stack/example.csv
```

三轮里 B 赢了两轮，配对耗时比的中位数是 1.2。工具仍然标记 `exploratory: true`。样本只有三对，先别急着改发布文案。

**这里有个诚实约定。** 你的测试程序负责比较真实输出，填写 `equal`。Javis 检查这列数据，无法发现有人把假结果填成了真。

## 让 Codex 接手

在这个仓库里打开 Codex，[AGENTS.md](AGENTS.md) 已经指向项目入口。移植到已有项目时，复制 `javis-stack/`，把入口段落合并到已有规则中，保留项目原来的约定。

试试直接说这三句话。

| 你说 | Javis 应该交回什么 |
| --- | --- |
| 「这个登录问题改了两次还没好，先别改第三次。」 | 两次修改共享的假设，以及能推翻它的最小实验 |
| 「缓存和批处理只能选一个，你来拍板。」 | 同一负载下的比较、选择的代价，以及什么结果会让它改主意 |
| 「我要下班了，给明天的我留个线索。」 | 一条决策记录、证据文件和下一步 |

想看看工具会推荐哪些技能？试试 `python javis-stack/javis.py route "实测性能优化"`。它按关键词给建议，不会自己启动代理。

## 给明天的自己留一张便签

```sh
python javis-stack/javis.py log P3 "只有三对数据，暂缓宣布提速" javis-stack/example.csv "增加真实负载并核对输出"
python javis-stack/javis.py resume
```

第一次应看到 `unchanged`。如果证据被改过，状态变成 `changed`。文件丢了则是 `missing`。后两种情况都会返回退出码 2，提醒接班的人重新验证。

记录只保存在本项目的 `.javis/`，默认由 Git 忽略。别把口令写进便签。恢复命令只核对最新记录的一份证据文件，不会恢复整个会话或自动执行便签里的文字。

## 拆开看看

- **怎么拍板** · [决策原则](javis-stack/skills/design-principles/SKILL.md)、[项目目标](javis-stack/skills/project-goals/SKILL.md)、[实证研究](javis-stack/skills/empirical-research/SKILL.md)
- **怎么挑刺** · [架构设计](javis-stack/skills/architect/SKILL.md)、[方案擂台](javis-stack/skills/arena/SKILL.md)、[反证审查](javis-stack/skills/interrogate/SKILL.md)
- **怎么交班** · [协作分工](javis-stack/skills/swarm/SKILL.md)、[基准检查](javis-stack/skills/benchmark-checklist/SKILL.md)、[决策记录](javis-stack/skills/show-me-your-work/SKILL.md)

技能是给助手读的工作方法。多代理协作需要宿主支持和明确授权。想改 Javis 做决定的习惯，先看 [policy.json](javis-stack/policy.json)。

## 验收 Javis 自己

```sh
python javis-stack/javis.py check
python -B -m unittest discover -s javis-stack -v
```

第一条核对模块和工作流结构，第二条跑自动化测试。你的业务能不能发版，还得看你的业务测试。

## 为什么有颗土豆？

工程方法受到 Lauren Tan（[@poteto](https://x.com/poteto)）的 [pstack](https://github.com/cursor/plugins/tree/main/pstack) 启发，三个核心技能也参考了[这篇讨论](https://x.com/DDz9999/status/2137853633626518002)。Javis 是独立适配，保留了 [pstack 的 MIT 声明](javis-stack/LICENSE-pstack.txt)。

愿每次「已修复」后面，都跟着一条你能亲手跑的命令。
