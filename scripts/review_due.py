from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import add_paths, resolve
from db import connect_dictionary, connect_progress, DYNAMIC_COLUMNS
from time_utils import iso, next_review, now


def review_due(date=None, limit=None, timezone="local", progress_db=None, dictionary_db=None):
    cfg = resolve(timezone=timezone, progress_db=progress_db, dictionary_db=dictionary_db)
    moment = now(cfg["timezone"]) if not date else __import__("datetime").datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=now(cfg["timezone"]).tzinfo)
    progress = connect_progress(cfg["progress_db"])
    limit_clause = f" limit {int(limit)}" if limit and int(limit) > 0 else ""
    rows = progress.execute(f"select word, status, difficulty, note, tags, review_count, next_review_at from learning_items where next_review_at <= ? order by next_review_at asc{limit_clause}", (iso(moment),)).fetchall()
    dictionary = connect_dictionary(cfg["dictionary_db"])
    dynamic_cols = list(DYNAMIC_COLUMNS.keys())
    result = []
    for row in rows:
        data = dictionary.execute("select pinyin, explanation, derivation, example from idiom where word = ?", (row[0],)).fetchone()
        progress_row = progress.execute("select " + ", ".join(dynamic_cols) + " from learning_items where word = ?", (row[0],)).fetchone()
        dynamic_data = dict(zip(dynamic_cols, progress_row)) if progress_row else {}
        item = dict(zip(("word", "status", "difficulty", "note", "tags", "review_count", "next_review_at", "pinyin", "explanation", "derivation", "example"), (*row, *(data or (None, None, None, None)))))
        for key, value in dynamic_data.items():
            if value not in (None, ""):
                item[key] = value
        result.append(item)
    dictionary.close(); progress.close()
    return {"date": moment.date().isoformat(), "count": len(result), "items": result}


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="生成到期复习清单")
    add_paths(parser)
    parser.add_argument("--date")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args(argv)
    result = review_due(date=args.date, limit=args.limit, timezone=args.timezone or "local", progress_db=getattr(args, "progress_db", None), dictionary_db=getattr(args, "dictionary_db", None))
    from config import print_json
    print_json(result)


if __name__ == "__main__":
    main()
