# Hermes 工作流闭环指南

## 闭环公式

一个完整的 Hermes 闭环 = **cron job（定时触发） + 验证步骤（如何判断完成）+ 停止条件（何时停下）+ delegate_task（并行加速）**

## 已验证的闭环模式

### 模式 1：信息摄入闭环

定时扫描 → 筛选 → 总结 → 推送

```
cronjob(every 6h) → web_search(GitHub API) → 过滤 → 简报 → deliver
```

示例：每日 AI 生态简报
- 触发：每天早上 8 点 cron
- 动作：GitHub API 搜 agent/workflow/mcp + HN topstories 筛选
- 验证：抓到 ≥3 个有价值项目
- 输出：一条消息总结今日亮点
- 用 agent-ecosystem-scanner 技能的搜索策略

### 模式 2：代码质量闭环

定时检查 → 发现问题 → 修复 → 验证 → 提交

```
cronjob(daily) → ruff/安全检查 → 修复 → 跑测试 → git commit
```

### 模式 3：服务健康闭环

健康检查 → 发现异常 → 尝试恢复 → 通知结果

```
cronjob(every 30m) → curl/ping 检查 → 异常则重启 → 验证恢复 → 通知
```

适用于 companion_bot_v3、mcp gateway 等常驻服务。

### 模式 4：项目进度闭环

扫描工作区 → 统计变更 → 生成报告

```
cronjob(daily) → git log --since → 统计commit/文件变更 → 报告
```

### 模式 5：短视频创作闭环

选题挖掘 → 脚本生成 → 视频生成 → 发布 → 数据复盘 →

```
cronjob(daily) → 扫描热点(GitHub/HN/微博) → LLM写脚本 → Seedance API生成视频 → 自动发布 → 24h后拉数据复盘 → 调整策略
```

关键工具链：
- 选题：GitHub API + HN Firebase（已有）
- 脚本：LLM（已有）
- 生成：Seedance API（字节跳动，2.5版原生4K + 真实人脸）
- 发布：待定（抖音/快手 API 或浏览器自动化）
- 复盘：平台数据 API

参考 Loopy #026 Infinite Clickbait（缩略图迭代）+ #060 Weekly Content Experiment（格式实验）

## Loopy 的闭环设计四问

从 Loopy 借鉴的核心方法论，每个闭环都必须回答：

1. Agent 要完成什么？（目标）
2. 怎么知道最新尝试成功了？（验证）
3. 学到的东西怎么用？（反馈）
4. 什么时候停下来或求助？（停止条件）

### Loopy 公开目录 (已验证)

不安装 Loopy 也能直接查阅所有已发布的闭环模板：

| 格式 | URL | 用途 |
|------|-----|------|
| 网页 | https://signals.forwardfuture.com/loop-library/ | 浏览器浏览 |
| JSON | https://signals.forwardfuture.com/loop-library/catalog.json | 程序读取，含 schema/元信息 |
| 纯文本 | https://signals.forwardfuture.com/loop-library/catalog.txt | 全文搜索，grep 友好 |
| Agent指令 | https://signals.forwardfuture.com/loop-library/llms.txt | 直接喂给 Agent |

目录共 63+ 个经过验证的闭环，覆盖工程、内容、运维、评测、研究五大类别。

### 与短视频相关的 Loopy 闭环

| 编号 | 名称 | 类别 | 启发 |
|------|------|------|------|
| #026 | Infinite Clickbait | Design | 缩略图迭代：生成10个→评分→取前三改进→迭代到阈值。可改编为封面设计闭环 |
| #060 | Weekly Content Experiment | Content | 六周格式实验：每周只改一个变量，用回复/收藏衡量效果 |
| #018 | Product Update Podcast | Content | 自动播客生成：每晚扫描更新→脚本→音频→核验 |
| #061 | Weekly Content Format Finder | Content | 文案格式A/B测试，与 #060 配套使用 |

## 实现方式

- 简单闭环：单个 cronjob + prompt
- 复杂闭环：cronjob 链（job A 收集数据 → job B 处理 → job C 推送），用 context_from 串联
- 并行闭环：cronjob 内用 delegate_task 并行多个子任务

## 注意事项

- 闭环不是让 Agent 无限循环，必须有明确的停止条件
- cronjob 的 enabled_toolsets 要最小化（只给需要的工具，省 token）
- 生产环境的闭环要设为 deliver='local'，先验证再开放推送
