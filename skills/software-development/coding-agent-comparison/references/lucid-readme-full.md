# LUCID 完整 README 摘要

> 仓库：https://github.com/AnwarDebes/lucid
> 提取时间：2026-06-30
> 镜像：ghfast.top/https://raw.githubusercontent.com/AnwarDebes/lucid/main/README.md

## 定位

LUCID 是 ARC-AGI-3 的玻璃盒子、安全护盾 Agent。纯 NumPy + CPU，零 LLM、零 GPU、决策时零网络。

## 快速开始

```bash
pip install -e ".[experiments,dev]"
cp .env.example .env          # ARC-AGI-3 key
python -m pytest              # 离线单元测试
python demo/quickstart.py LS20  # 单局演示
python experiments/run_all.py --agent lucid --budget 800  # 全部25关
python experiments/run_all.py --agent random --budget 800  # 基线
python scripts/compute_scores.py  # RHAE 评分
```

## 代码结构

| 路径 | 内容 |
|------|------|
| `lucidkit/client.py` | ARC-AGI-3 API 客户端 (X-API-Key, cookie affinity, retries) |
| `lucidkit/perception.py` | 对象分割、在线 HUD 移除、状态签名 |
| `lucidkit/agent.py` | 玻璃盒子策略级联 + 学习动力学 + BFS 规划器 + 安全护盾 |
| `lucidkit/baselines.py` | 随机基线 |
| `lucidkit/runner.py` | 评估运行器（每级动作核算 RHAE） |
| `experiments/` | 在线探索 + 完整评估驱动 |
| `scripts/` | RHAE 评分、图表、论文数据 |
| `tests/` | 离线单元测试（感知 + 策略，无网络） |
| `paper/lucid.tex` | 论文源码 |

## 关键特性

- **自包含**：决策时无托管 LLM、无 GPU、无网络（满足比赛沙箱规则）
- **可解释**：对象中心感知、人类可读世界模型 (`ACTION1: disp=(-4,0)` = 向上)、每步决策轨迹（哪个规则触发、为什么、发生了什么）
- **防御性**：显式安全护盾，不安全动作集在线学习，**证明从不重复导致 GAME_OVER 的动作**（论文命题1）
- **透明级联**：shield → exploit → goal-seek (BFS) → curiosity (计数新颖性)

## Python API

```python
from lucidkit import ArcClient, LucidAgent, run_game
c = ArcClient()                              # 读 ARC_API_KEY
game = c.list_games()[0]
card = c.open_scorecard(tags=["demo"])
agent = LucidAgent(seed=0)
res = run_game(c, agent, game, card, budget=800)
print(res.max_levels, res.model_summary["action_effects"])  # 可解释模型
for d in agent.trace[:10]:
    print(d.rule, d.reason, "->", d.effect)  # 可审计轨迹
```

## 成绩

公开 25 关完成 2 关，RHAE 0.083%（对比：GPT-5.4 0.26%, Grok-4 0.00%）。所有数据实测，无模拟。
