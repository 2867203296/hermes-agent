# python-docx 简历编辑实战

## 适用场景
用 python-docx 对已有 .docx 文件做程序化内容替换（不改模板格式）。

## 基础模式

```python
from docx import Document
doc = Document("input.docx")

# 替换段落文本，保留原 run 格式
for p in doc.paragraphs:
    if "old text" in p.text:
        runs = p.runs
        if runs:
            for r in runs: r.text = ""    # 清空所有 run
            runs[0].text = "new text"      # 写在第1个 run 上
        else:
            p.text = "new text"

doc.save("output.docx")
```

## 坑：槽位数量必须匹配

修改已有文档时，新内容条目数必须等于原有段落槽位数。如果新增了分段标题，必须合并到已有行中，否则内容溢出到不相关的段落。

**错误做法**：
- 原有19个项目段落，新内容22条（加了3个分段标题）→ 溢出3条

**正确做法**：
```python
project_paras = [(i, p) for i, p in enumerate(doc.paragraphs) if in_project_section(p)]
assert len(new_content) == len(project_paras), f"{len(new_content)} vs {len(project_paras)}"
# 多出的分段标题合并到第一个项目标题行：
# "▎AI Agent + 工业自动化（核心）— Hermes AI Agent | 2026.06-至今 | 独立开发"
```

## 坑：技能映射跨区污染

批量替换技能段落时，同一个关键词可能出现在不同区域（如"工业协议"同时出现在技能区和项目区），必须用区域边界守卫：

```python
in_skills = False
for p in doc.paragraphs:
    if p.text.strip() == "相关技能":
        in_skills = True
        continue
    if in_skills:
        if p.text.strip() == "荣誉证书":
            break   # 区域边界守卫
        # 执行替换...
```

## 坑：文件被 Word 锁住导致 PermissionError

当 .docx 文件在 Word 中打开时，`doc.save(path)` 会报 `PermissionError: [Errno 13] Permission denied`。

**解决**：另存为临时文件，等用户关掉 Word 后覆盖。

```python
tmp_path = path.replace('.docx', '_tmp.docx')
doc.save(tmp_path)
print(f'已保存到 {tmp_path}，请关闭 Word 中的文件后通知我')
```

之后用 terminal 执行：`mv tmp_resume.docx "原文件名.docx"`

**注意**：即使 Word 开着，`Document(path)` 读文件通常不报错——锁只在写操作生效。

## 坑：Python 字符串中的中文引号

当简历正文包含中文双引号如 `"场景优先"` 时，用单引号包裹 Python 字符串，或用 `\u201c` / `\u201d` 转义：

```python
# 错误：Python 把中文引号当成字符串边界
text = "形成"场景优先"测试方法论"

# 正确
text = '形成\u201c场景优先\u201d测试方法论'
```

## 坑：中文词组被拆分到不同 run

Word 会随机把相邻汉字拆到不同的 `<w:r>` 标签中，如 "工作经历" 可能变成 `run[0]='工作' run[1]='经历'`（甚至是 `run[0]='' run[1]='' run[2]='工作' run[3]='经历'`）。用 `'关键词' in run.text` 可能匹配不到。

**解决**：先用 `p.text` 判断段落，再逐 run 替换：

```python
if '工作经历' in p.text:  # 段落级判断
    for run in p.runs:
        run.text = run.text.replace('工作', '').replace('经历', '')
```

## 坑：段落操作后索引全部漂移

每次删除/插入/移动段落后，后续所有段落的索引都会变化。**不要缓存索引列表再批量操作**。

```python
# 反模式：先记索引再操作
targets = [21, 60, 61]  # 操作完21后，60和61的索引已变！
for i in targets:
    modify(doc.paragraphs[i])

# 正确：每次操作前重新扫描
for i, p in enumerate(doc.paragraphs):
    if is_target(p.text):
        modify(p)
        break  # 只操作一个，下次调用重新扫
```

## 坑：移动段落（XML deepcopy + addnext）

python-docx 没有 `move_paragraph()`，需要在 XML 层操作：

```python
from copy import deepcopy

paras_to_move = [doc.paragraphs[i] for i in range(src_start, src_end + 1)]
anchor = doc.paragraphs[insert_after_idx]

# 从后往前插入保持顺序
for para in reversed(paras_to_move):
    new_elem = deepcopy(para._element)
    anchor._element.addnext(new_elem)

# 清空原位置
for i in range(src_start, src_end + 1):
    for run in doc.paragraphs[i].runs:
        run.text = ''
```

## 坑：清空段落用 .text 赋值会丢格式

`p.text = ''` 会移除所有 run 的格式信息。更安全的做法是只清空 run 文本：

```python
for run in p.runs:
    run.text = ''  # 保留格式，只清文本
```

## 验证

```bash
# 读取改后的 docx 内容验证
python -c "
from docx import Document
doc = Document('output.docx')
for p in doc.paragraphs:
    if p.text.strip():
        print(p.text.strip())
"
```

## 致命坑：p.text setter 在 WPS/Word 生成的 docx 上追加新段落

**症状**：`doc.paragraphs[7].text = '新内容'` 后，旧内容保留在原段落，新内容出现在紧邻的新段落中。导致全文出现大量重复行（新旧并存）。

**根因**：WPS/Word 保存的 docx 中，部分段落可能包含特殊 XML 结构（分节符、修订标记残留等），python-docx 的 `.text` setter 在这些段落上行为异常。

**复现判断**：修改后读取验证，如果发现相邻两行内容分别是旧版和新版（如 `[7] 旧求职意向` `[8] 新求职意向`），说明触发了此 bug。

**解决方案**：
```python
# 不要用
p.text = '新内容'

# 改用逐 run 清空 + 写首个 run
for run in p.runs:
    run.text = ''
if p.runs:
    p.runs[0].text = '新内容'
else:
    # 极少数情况无 run，才用 text setter
    p.text = '新内容'
```

**教训**：修改 WPS/Word 源 docx 后，务必 `save()` → `Document()` 重读 → 遍历验证，确认没有重复行。

## 策略：纯文本修改，不动结构

当 docx 来源复杂（WPS 生成、含修订标记、格式嵌套深）时，采用保守策略：

- **只做文本替换**：修改现有段落的文本内容，不动段落数量
- **不移动段落**：不尝试把 A 段移到 B 段前面——XML deepcopy+addnext 极易触发索引混乱
- **不删除段落**：多余的段落用 `run.text = ''` 清空而非 remove element
- **不插入新段落**：需要加新行时，找可以复用的空段落来改写

排版调整（项目排序、板块合并等）交给用户在 Word 中手动完成。
