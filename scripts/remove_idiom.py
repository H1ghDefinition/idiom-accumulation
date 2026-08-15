from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import add_paths, print_json, resolve
from db import connect_progress


def remove_idiom(word: str, timezone: str = "local", progress_db=None):
    normalized_word = word.strip()
    if not normalized_word:
        raise ValueError("word 不能为空")
    cfg = resolve(timezone=timezone, progress_db=progress_db)
    conn = connect_progress(cfg["progress_db"])
    row = conn.execute("select word from learning_items where word = ?", (normalized_word,)).fetchone()
    if not row:
        conn.close()
        raise ValueError(f"尚未积累该成语: {normalized_word}")
    conn.execute("delete from review_logs where word = ?", (normalized_word,))
    conn.execute("delete from learning_items where word = ?", (normalized_word,))
    conn.commit()
    conn.close()
    return {"action": "removed", "word": normalized_word}


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="移除个人成语积累")
    add_paths(parser, dictionary=False)
    parser.add_argument("--word", required=True)
    args = parser.parse_args(argv)
    result = remove_idiom(word=args.word, timezone=args.timezone or "local", progress_db=getattr(args, "progress_db", None))
    print_json(result)


if __name__ == "__main__":
    main()
