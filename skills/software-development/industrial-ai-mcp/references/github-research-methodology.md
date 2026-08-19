# GitHub工业AI研究方法论

## 搜索模式

直接用GitHub API，无需token（200OK即可搜索公开仓库）：

```bash
# 基础模板
curl -s "https://api.github.com/search/repositories?q=KEYWORDS&sort=stars&order=desc&per_page=15" \
  -o result.json
  
# 解析
python -c "
import json
with open('result.json') as f:
    data = json.load(f)
for r in data['items'][:15]:
    print(f'{r[\"stargazers_count\"]:>6}  {r[\"full_name\"]}')
    print(f'       {(r.get(\"description\") or \"\")[:150]}')
    print()
"
```

## 高效搜索关键词组合

| 方向 | 关键词 |
|------|--------|
| 工业AI通用 | `industrial+AI+edge+embedded` |
| PLC/AI集成 | `PLC+AI+agent OR siemens+AI+llm` |
| 边缘AI | `tinyML OR edge-llm OR embedded-AI` |
| 数字孪生 | `digital-twin+industrial+AI` |
| 工厂智能 | `industrial+copilot OR factory+AI OR manufacturing+LLM` |
| 特定厂商 | `siemens+AI OR rockwell+AI OR beckhoff+AI` |

## 时间过滤

- 最近一年: `created:>2025-07-01`（URL编码 `>` 为 `%3E`）
- 注意：GitHub API的`created`筛选可能漏掉老项目

## 深入分析流程

1. API搜项目列表 → `search/repositories`
2. 读README → `repos/{owner}/{repo}/readme`（base64解码）
3. 列文件树 → `git/trees/main?recursive=1`
4. 读关键源文件 → `raw.githubusercontent.com/{owner}/{repo}/main/path`
5. 搜issues/PR → 了解活跃度和社区反馈

## 注意事项

- Windows git-bash下curl写文件用Windows路径 `"D:/path/file.json"`，不用`/tmp`
- Python路径用完整路径：`D:/sofeware/python/cpython-3.11-windows-x86_64-none/python.exe`
- 代理先尝试，不通再用镜像（记忆中有Clash代理配置）
- GitHub API限流：未认证每小时60次，搜索限10次/分钟
