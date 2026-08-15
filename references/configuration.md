# 配置参考

所有脚本支持命令行参数、环境变量和默认值，优先级为：命令行 > 环境变量 > `IDIOM_CONFIG_FILE` > 默认值。

| 变量 | 默认值 |
| --- | --- |
| `IDIOM_DICTIONARY_DB` | Skill 根目录 `assets/idioms.db` |
| `IDIOM_ACCUMULATION_HOME` | Windows `%LOCALAPPDATA%/idiom-accumulation`；macOS `~/Library/Application Support/idiom-accumulation`；Linux `~/.local/share/idiom-accumulation` |
| `IDIOM_PROGRESS_DB` | `$IDIOM_ACCUMULATION_HOME/progress.db` |
| `IDIOM_EXPORT_DIR` | `$IDIOM_ACCUMULATION_HOME/exports` |
| `IDIOM_TIMEZONE` | `local`（系统本地时区） |
| `IDIOM_LOG_LEVEL` | `WARNING` |
| `IDIOM_CONFIG_FILE` | 未设置 |

`IDIOM_CONFIG_FILE` 支持 JSON 和 Python 3.11+ 的 TOML，键名对应 `dictionary_db`、`home`、`progress_db`、`export_dir`、`timezone`。
