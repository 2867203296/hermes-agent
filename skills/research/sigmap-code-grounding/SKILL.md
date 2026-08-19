---
name: sigmap-code-grounding
description: SigMap 代码接地层：用确定性签名地图替代 embedding/RAG，实现 97% token 缩减、87.8% 文件命中率。核心理念是"AI 不需要你的代码，只需要你的结构"。
triggers:
  - 代码上下文压缩 / token 优化
  - AI 编码会话 token 溢出
  - 替代 embedding 的确定性检索方案
  - SigMap / 代码签名地图
  - 代码库接地层 / grounding layer
  - AI 回答幻觉验证
---

# SigMap 代码接地层

## 核心理念

**LLM 不需要完整代码，只需要代码结构。** 一个函数签名 `export function loginUser(email: string, password: string): Promise<Token>` 替代了 80 行实现体。把整个代码库的函数/类/接口签名建成一张紧凑地图，AI 只看地图就能精准导航。

## 为什么不用 Embedding/RAG

| 方案 | SigMap | Embedding/RAG |
|------|--------|---------------|
| 原理 | TF-IDF 对代码签名 | 向量语义相似度 |
| 确定性 | 相同输入永远相同输出 | 非确定性，不可复现 |
| 可解释性 | 能解释每个文件为什么排这个名次 | 黑盒，无法解释 |
| 依赖 | 零依赖，纯离线 | 需要向量数据库、embedding 模型 |
| 适用场景 | 代码（函数名/类名/导出） | 自然语言文档、非结构化文本 |

TF-IDF 在函数和类标识符上出奇有效：搜 "authentication"，包含 `authenticateUser`、`validateToken`、`hashPassword` 的文件得分远高于 `formatDate` 或 `parseQuery`。不需要模型，纯数学。

## 四步工作流

### 1. 生成签名地图
```
npx sigmap
```
扫描项目所有源码文件，提取函数签名、类声明、接口、导出关系，生成 `.context/` 目录下的紧凑签名地图。

### 2. 提问获取精准上下文
```
sigmap ask "认证流程在哪里实现的"
```
用 TF-IDF 对签名地图做查询匹配，输出排名前 5 的精准文件列表 + `.context/query-context.md`（可直接粘贴给 AI）。450 token 替代 972K token。

### 3. 验证覆盖度
```
sigmap validate --query "auth login token"
```
检查提供的上下文是否覆盖了查询涉及的关键文件。

### 4. 判断回答可靠性
```
sigmap judge --response answer.txt --context .context/query-context.md
```
打分：AI 的回答是否基于真实代码而不是幻觉。

## 实测数据（v8.7.0, 2026-07-05）

- Token 缩减：97.0%（972K → 450 tokens 典型场景）
- 检索命中率 hit@5：87.8%（随机只有 13.6%）
- 完成任务所需 prompt 数：2.84 → 1.43（减半）
- 任务成功率：10% → 68.9%
- GPT-4o 上下文溢出仓库：16/21 → 0/21
- 支持 33 种语言，零原生依赖

## 对 Hermes 的启示

### 可以直接用的
1. **安装 SigMap MCP server**：`npx sigmap` 自带 MCP 模式，配到 config.yaml 就能让 Hermes 用 `sigmap ask` 精准检索代码上下文
2. **cron job 自动更新签名地图**：每次代码变更后 `npx sigmap` 重新生成，保证上下文永远最新

### 可以借鉴的思路
1. **Hermes skill 系统本身就是"签名地图"**：每个 SKILL.md 的 triggers + description = 函数签名，tool 工具名 + 参数 = 接口声明。不需要 embedding，用 TF-IDF 做 skill 检索已经够用
2. **代码库探索改签名优先**：Hermes 读代码时先提取签名（函数名/类名/导出），再按需读实现体，不一次性吞 500 行
3. **上下文预算可视化**：像 SigMap 的 coverage/risk/cost 字段一样，每次工具调用后显示 token 消耗和上下文命中率
4. **查询扩展（query expansion）**：auth→authentication、db→database、ctx→context 的同义词桥接，在 Hermes 的文件搜索中加这一层

### SigMap 不适合的场景
- 纯自然语言文档、Markdown 笔记 → 用 embedding 更好
- 需要语义理解而不是关键词匹配的检索 → embeddings 更好
- 非代码项目 → SigMap 针对代码签名优化

## 参考资料

- 官网：https://sigmap.io
- GitHub：https://github.com/manojmallick/sigmap
- 对比页：https://sigmap.io/guide/compare-alternatives.html
- 构建故事：https://sigmap.io/guide/how-i-built-sigmap.html
