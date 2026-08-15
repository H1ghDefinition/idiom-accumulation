from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import add_paths, resolve
from db import connect_progress, DYNAMIC_COLUMNS


def list_accumulated(status=None, tag=None, limit=None, timezone="local", progress_db=None):
    cfg = resolve(timezone=timezone, progress_db=progress_db)
    conn = connect_progress(cfg["progress_db"])
    clauses, values = [], []
    if status:
        clauses.append("status = ?")
        values.append(status)
    if tag:
        clauses.append("(',' || tags || ',') like ?")
        values.append(f"%,{tag},%")
    where = (" where " + " and ".join(clauses)) if clauses else ""
    limit_clause = f" limit {int(limit)}" if limit and int(limit) > 0 else ""
    base_cols = ("word", "added_at", "status", "difficulty", "note", "tags", "next_review_at")
    dynamic_cols = tuple(DYNAMIC_COLUMNS.keys())
    all_cols = base_cols + dynamic_cols
    rows = conn.execute(f"select {', '.join(all_cols)} from learning_items{where} order by added_at desc{limit_clause}", values).fetchall()
    total = conn.execute("select count(*) from learning_items").fetchone()[0]
    conn.close()
    return {"total": total, "items": [dict(zip(all_cols, row)) for row in rows]}


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="查看个人成语积累")
    add_paths(parser, dictionary=False)
    parser.add_argument("--status")
    parser.add_argument("--tag")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args(argv)
    result = list_accumulated(status=args.status, tag=args.tag, limit=args.limit, timezone=args.timezone or "local", progress_db=getattr(args, "progress_db", None))
    from config import print_json
    print_json(result)


if __name__ == "__main__":
    main()
