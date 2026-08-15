# 个人学习库表

| 字段 | 说明 |
| --- | --- |
| id | 主键 |
| word | 成语 |
| added_at | 加入时间 |
| status | 学习中 / 熟悉 / 已掌握 |
| difficulty | 简单 / 中等 / 困难 |
| note | 备注 |
| tags | 标签 |
| review_count | 复习次数 |
| last_reviewed_at | 最近复习时间 |
| next_review_at | 下次复习时间 |
| source_dictionary | 词典来源 |
| updated_at | 更新时间 |

## 动态扩展字段

学习库支持按需扩展以下字段，首次使用时由 `db.py` 自动迁移创建：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| pinyin | TEXT | 拼音 |
| abbreviation | TEXT | 拼音缩写 |
| explanation | TEXT | 释义 |
| derivation | TEXT | 出处 |
| example | TEXT | 例句 |
| comprehensive_summary | TEXT | Agent 或用户补充的摘要，不属于原始词典字段 |
