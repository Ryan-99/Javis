---
name: benchmark-checklist
description: 评估速度、吞吐或回归主张
---
# benchmark-checklist

先对照正确性和实际瓶颈。固定输入、运行环境和工作量，预热后交替先后，多次配对测量。失败不丢弃。用 bench 分析 CSV，包含 a_ms,b_ms,equal 三列，equal 由真实输出比较生成。

报告样本数、单位、中位数、波动和适用范围。输出不等则拒绝比较。单次或样本不足仅视为探索，微基准不代表端到端收益。
