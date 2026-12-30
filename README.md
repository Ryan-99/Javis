# Javis 🥔

## 今天先做哪件事？

**[Javis 个人助理](javis/SKILL.md)** 可以把不同项目里的个人待办放在一起。比如在项目 A 说「Javis，记下周五前核对发布清单」，到了项目 B 再问「Javis，今天先做什么？」。简报按逾期、今天、未来和未定日期排列。

### 四件可以交给 Javis 的事

| 你说 | 实际行为 |
| --- | --- |
| 记住我喜欢先看结论 | 按范围保存偏好，支持查询和遗忘 |
| 周五九点提醒我核对发布清单 | 保存带时区的提醒，宿主回调或前台监听负责通知 |
| 今天先做什么 | 统计逾期和今日事项，列前三项，宿主有授权时可补充日历和项目动态 |
| 上次踩的坑记一下 | 先存候选，修复案例与正常对照通过、用户确认后才作为建议复用 |

[命令及宿主接入说明](javis/PERSONAL.md) · [可复现的跨项目测试](test_personal.py)

在源码根目录运行 `python javis/scripts/tasks.py watch` 可在终端接收提醒。关闭即停止。不要与宿主轮询同时运行。定时简报和系统推送依赖宿主调度，安装本身不会开启。旧版升级请先把旧技能目录移到技能搜索路径之外备份，再安装新版。数据库独立保留。

### 安装到 Codex

使用 Python 3.10+，从当前源码安装。仓库内的 Javis-GitHub.zip 是早期工程版快照，不含个人助理。

```sh
git clone https://github.com/Ryan-99/Javis.git
cd Javis
python test_personal.py
python install.py
```

安装器把独立的 javis 目录复制到 ~/.agents/skills/javis，遇到同名目录会停止。重新启动 Codex，在新会话中试试「$javis 给我今天的待办简报」。也可把 javis 文件夹复制到支持 SKILL.md 的宿主技能目录。原来的 javis-stack 工程指令可独立使用。

个人待办保存在 ~/.javis-personal/tasks.sqlite3，明文、同一系统用户跨项目共享。相同标题和日期的未完成事项自动去重。完成后保留记录。卸载技能不会清空数据。不要录入秘密。偏好、经验及其验证数据也保存在同一明文库。请勿保存敏感内容。

### 不开模型也能实测

在仓库根目录执行。第一条会写入一条本机待办，完成时把最后一行的 1 换成刚返回的编号。

```sh
python javis/scripts/tasks.py add -- "核对发布清单"
python javis/scripts/tasks.py brief
python javis/scripts/tasks.py done 1
```

## 工程版的午夜故事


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
