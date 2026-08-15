from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import add_paths, resolve
from db import connect_progress
from time_utils import iso, next_review, now


def record_review(word: str, result: str, note: str = "", timezone: str = "local", progress_db=None):
    cfg = resolve(timezone=timezone, progress_db=progress_db)
    conn = connect_progress(cfg["progress_db"])
    row = conn.execute("select status, review_count from learning_items where word = ?", (word.strip(),)).fetchone()
    if not row:
        conn.close()
        raise ValueError(f"尚未积累成语: {word.strip()}")
    current = now(cfg["timezone"])
    status = "mastered" if result == "mastered" else ("learning" if result in ("forgot", "vague") else "familiar")
    conn.execute(
        "update learning_items set status = ?, review_count = ?, last_reviewed_at = ?, next_review_at = ?, note = case when ? = '' then note else ? end, updated_at = ? where word = ?",
        (status, row[1] + 1, iso(current), iso(next_review(result, current)), note, note, iso(current), word.strip()),
    )
    conn.execute("insert into review_logs(word, reviewed_at, result, old_status, new_status, note) values (?, ?, ?, ?, ?, ?)", (word.strip(), iso(current), result, row[0], status, note))
    conn.commit(); conn.close()
    return {"word": word.strip(), "result": result, "status": status, "next_review_at": iso(next_review(result, current))}


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="记录成语复习结果")
    add_paths(parser, dictionary=False)
    parser.add_argument("--word", required=True)
    parser.add_argument("--result", choices=("forgot", "vague", "remembered", "mastered"), required=True)
    parser.add_argument("--note", default="")
    args = parser.parse_args(argv)
    result = record_review(word=args.word, result=args.result, note=args.note, timezone=args.timezone or "local", progress_db=getattr(args, "progress_db", None))
    from config import print_json
    print_json(result)


if __name__ == "__main__":
    main()
