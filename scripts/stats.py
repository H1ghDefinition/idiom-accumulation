from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import add_paths, print_json, resolve
from db import connect_progress
from time_utils import iso, now


def show_stats(timezone="local", progress_db=None):
    cfg = resolve(timezone=timezone, progress_db=progress_db)
    conn = connect_progress(cfg["progress_db"])
    total = conn.execute("select count(*) from learning_items").fetchone()[0]
    statuses = dict(conn.execute("select status, count(*) from learning_items group by status").fetchall())
    due = conn.execute("select count(*) from learning_items where next_review_at <= ?", (iso(now(cfg["timezone"])),)).fetchone()[0]
    reviews = conn.execute("select count(*) from review_logs").fetchone()[0]
    dynamic_stats = {}
    for col in ("pinyin", "explanation", "comprehensive_summary"):
        try:
            dynamic_stats[col] = conn.execute(f"select count(*) from learning_items where {col} is not null and {col} != ''").fetchone()[0]
        except Exception:
            pass
    conn.close()
    result = {"total": total, "by_status": statuses, "due": due, "review_count": reviews}
    result.update(dynamic_stats)
    return result


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="查看成语积累统计")
    add_paths(parser, dictionary=False)
    args = parser.parse_args(argv)
    result = show_stats(timezone=args.timezone or "local", progress_db=getattr(args, "progress_db", None))
    print_json(result)


if __name__ == "__main__":
    main()
