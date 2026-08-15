from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import add_paths, print_json, resolve, _normalize_tags
from db import connect_dictionary, connect_progress, DYNAMIC_COLUMNS
from time_utils import iso, next_review, now


def _load_json_file(path: str) -> dict:
    p = Path(path).expanduser()
    if not p.is_file():
        raise SystemExit(f"JSON 文件不存在: {p}")
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"JSON 文件解析失败: {exc}") from exc
    if not isinstance(data, dict):
        raise SystemExit("JSON 文件内容必须是对象")
    return data


def add_idiom(
    word: str,
    note: str = "",
    tags=None,
    difficulty: str = "medium",
    timezone: str = "local",
    dictionary_db=None,
    progress_db=None,
    json_file=None,
    **dynamic_values,
):
    tags = _normalize_tags(tags)
    if isinstance(tags, list):
        tags = ",".join(tags)
    else:
        tags = str(tags or "")
    json_path = None
    try:
        if json_file:
            json_path = Path(json_file).expanduser()
            data = _load_json_file(json_file)
            word = data.get("word", word)
            note = data.get("note", note)
            tags = data.get("tags", tags)
            difficulty = data.get("difficulty", difficulty)
            dynamic_values = {col: data.get(col) for col in DYNAMIC_COLUMNS if data.get(col) is not None}
        if not word.strip():
            raise ValueError("缺少必填参数: word")
        cfg = resolve(timezone=timezone, dictionary_db=dictionary_db, progress_db=progress_db)
        dictionary = connect_dictionary(cfg["dictionary_db"])
        found = dictionary.execute("select word from idiom where word = ?", (word.strip(),)).fetchone()
        dictionary.close()
        if not found:
            raise ValueError(f"词典中不存在成语: {word.strip()}")
        conn = connect_progress(cfg["progress_db"])
        current = now(cfg["timezone"])
        existing = conn.execute("select word, status, added_at, next_review_at from learning_items where word = ?", (word.strip(),)).fetchone()
        if existing:
            set_clauses = ["note = ?", "tags = ?", "difficulty = ?", "updated_at = ?"]
            set_values: list = [note, tags, difficulty, iso(current)]
            for col, value in dynamic_values.items():
                set_clauses.append(f"{col} = ?")
                set_values.append(value)
            set_values.append(word.strip())
            conn.execute(f"update learning_items set {', '.join(set_clauses)} where word = ?", set_values)
            action = "updated"
        else:
            cols = ["word", "added_at", "status", "difficulty", "note", "tags", "next_review_at", "source_dictionary", "updated_at"]
            placeholders = ["?", "?", "?", "?", "?", "?", "?", "?", "?"]
            values: list = [word.strip(), iso(current), "learning", difficulty, note, tags, iso(next_review("forgot", current)), str(cfg["dictionary_db"]), iso(current)]
            for col, value in dynamic_values.items():
                cols.append(col)
                placeholders.append("?")
                values.append(value)
            conn.execute(f"insert into learning_items({', '.join(cols)}) values ({', '.join(placeholders)})", values)
            action = "added"
        conn.commit()
        row = conn.execute("select word, status, added_at, next_review_at from learning_items where word = ?", (word.strip(),)).fetchone()
        conn.close()
        return {"action": action, "word": row[0], "status": row[1], "added_at": row[2], "next_review_at": row[3]}
    finally:
        if json_path and json_path.is_file():
            try:
                os.remove(json_path)
            except OSError:
                pass


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="加入个人成语积累")
    add_paths(parser)
    parser.add_argument("--word", default="")
    parser.add_argument("--note", default="")
    parser.add_argument("--tags", default="")
    parser.add_argument("--difficulty", choices=("easy", "medium", "hard"), default="medium")
    for col in DYNAMIC_COLUMNS:
        parser.add_argument(f"--{col}", default=None)
    parser.add_argument("--json-file", default=None)
    args = parser.parse_args(argv)
    result = add_idiom(word=args.word, note=args.note, tags=args.tags, difficulty=args.difficulty, timezone=args.timezone or "local", dictionary_db=getattr(args, "dictionary_db", None), progress_db=getattr(args, "progress_db", None), json_file=args.json_file)
    print_json(result)


if __name__ == "__main__":
    main()
