from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import add_paths, print_json, resolve
from db import connect_progress, DYNAMIC_COLUMNS


FIELDS = ("word", "added_at", "status", "difficulty", "note", "tags", "review_count", "last_reviewed_at", "next_review_at") + tuple(DYNAMIC_COLUMNS.keys())


def export_progress(fmt="json", output=None, timezone="local", progress_db=None):
    cfg = resolve(timezone=timezone, progress_db=progress_db)
    out = Path(output).expanduser() if output else cfg["export_dir"] / f"idiom-progress.{'md' if fmt == 'markdown' else fmt}"
    out.parent.mkdir(parents=True, exist_ok=True)
    conn = connect_progress(cfg["progress_db"])
    rows = [dict(zip(FIELDS, row)) for row in conn.execute(f"select {', '.join(FIELDS)} from learning_items order by added_at")]
    conn.close()
    if fmt == "json":
        out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    elif fmt == "csv":
        with out.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
    else:
        lines = ["# 成语积累", "", f"共 {len(rows)} 个成语", ""]
        for row in rows:
            lines.extend([
                f"## {row['word']}",
                f"- 状态：{row['status']}",
                f"- 难度：{row['difficulty']}",
                f"- 标签：{row['tags']}",
                f"- 笔记：{row['note']}",
                f"- 拼音：{row.get('pinyin', '')}",
                f"- 释义：{row.get('explanation', '')}",
                f"- 例句：{row.get('example', '')}",
                f"- 综合摘要：{row.get('comprehensive_summary', '')}",
                f"- 下次复习：{row['next_review_at']}",
                "",
            ])
        out.write_text("\n".join(lines), encoding="utf-8")
    return {"output": str(out), "count": len(rows), "format": fmt}


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="导出个人成语积累")
    add_paths(parser, dictionary=False)
    parser.add_argument("--format", choices=("json", "csv", "markdown"), default="json")
    parser.add_argument("--output")
    args = parser.parse_args(argv)
    result = export_progress(fmt=args.format, output=args.output, timezone=args.timezone or "local", progress_db=getattr(args, "progress_db", None))
    print_json(result)


if __name__ == "__main__":
    main()
