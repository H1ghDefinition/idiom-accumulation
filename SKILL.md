---
name: idiom-accumulation
description: >
  查询中文成语词典并管理个人成语积累、笔记、掌握状态、复习计划、统计与导出。
  适用于查询成语释义、出处、例句和拼音，将成语加入个人积累，回查积累数量，
  生成到期复习清单，记录复习结果以及导出学习记录。
---

# 成语积累

使用本 Skill 完成“查询 → 加入积累 → 回查 → 复习”的闭环。词典数据库只读，个人学习记录写入独立 SQLite 文件。

## 工作模式

- **lookup**：查询成语资料。
- **add**：确认词典条目后加入个人积累。
- **remove**：移除个人积累及对应复习历史。
- **list**：查看积累列表、数量和筛选结果。
- **review**：生成到期复习清单。
- **record**：记录复习结果并安排下次复习。
- **stats**：查看学习统计。
- **export**：导出 JSON、CSV 或 Markdown。

## 执行规则

1. **优先调用 `idiom_accumulation` 提供的结构化 Python 接口。**
2. 先运行 `query(word=...)` 查询词典；不得凭空编造释义或例句。
3. 用户说“积累/加入/收藏”时，查询成功后运行 `add(word=..., note=..., tags=..., difficulty=...)`；这只写入个人学习库，不修改词典库。
4. 用户明确要求删除积累时，先确认成语和删除意图，再运行 `remove(word=...)`；该操作会删除学习记录和复习历史，但不影响词典。
5. 用户询问“我积累了哪些/多少个”时运行 `list_(...)`。
6. 用户询问今日或到期复习时运行 `review(...)`。
7. 用户提供复习结果后运行 `record(word=..., result=..., note=...)`。
8. 需要统计或备份时分别运行 `stats(...)` 和 `export_(...)`。
9. 首次使用前运行 `init()`；脚本会幂等创建学习库。
10. 查询成功后展示：成语、拼音、释义、出处、例句、拼音缩写，以及当前积累状态（如已有记录）。缺少字段时明确显示“词典暂无”，不得静默替换来源。
11. 默认只展示词典中的例句。只有用户明确要求“造句”或“给我一个新例句”时，才生成额外例句，并明确标注为“示例造句”。

## 结构化接口

```python
from idiom_accumulation import query, add, remove, list_, review, record, stats, export_, init

# Query
result = query(word="蟾宫折桂")

# Add
result = add(word="蟾宫折桂", note="考试成功", tags=["考试", "祝贺"], difficulty="medium")

# Remove (confirm with the user first)
result = remove(word="蟾宫折桂")

# List
result = list_(status="learning", tag="考试", limit=10)

# Review due
result = review(date="2026-08-15", limit=20)

# Record review
result = record(word="蟾宫折桂", result="mastered", note="已掌握")

# Stats
result = stats()

# Export
result = export_(fmt="json", output="~/idioms.json")

# Init
result = init()
```

## 接口约定

- 所有接口统一返回 `{"ok": True, "data": ...}` 或 `{"ok": False, "error": {"type": ..., "message": ...}}`。
- `tags` 接受 `list[str] | str`，内部自动规范化为逗号分隔字符串。
- 涉及词典的接口支持 `dictionary_db=None`；涉及个人学习记录的接口支持 `progress_db=None`，用于显式指定数据库路径。
- 查询接口 `query()` 必须至少提供 `word`、`pinyin`、`abbreviation` 之一。

## 实现细节

结构化接口通过 `idiom_accumulation/__init__.py` 提供。该包：
- 直接调用 `scripts/*.py` 中提取的纯业务函数
- 统一捕获异常并转换为标准化错误格式
- 对 agent 完全透明，看起来就是普通 Python 函数调用

## 资源

- 词典：`assets/idioms.db`
- 数据结构：`references/database-schema.md`
- 配置：`references/configuration.md`
- 复习规则：`references/review-policy.md`
