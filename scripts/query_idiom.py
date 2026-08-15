from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import add_paths, print_json, resolve
from db import IDIOM_FIELDS, connect_dictionary


def query_idiom(*, word=None, pinyin=None, abbreviation=None, dictionary_db=None, timezone="local"):
    cfg = resolve(timezone=timezone, dictionary_db=dictionary_db)
    conn = connect_dictionary(cfg["dictionary_db"])
    if word:
        where, value = "word = ?", word.strip()
    elif pinyin:
        where, value = "pinyin_r = ? OR pinyin = ?", (pinyin.strip(), pinyin.strip())
    elif abbreviation:
        where, value = "abbreviation = ?", abbreviation.strip()
    else:
        raise ValueError("word、pinyin、abbreviation 至少需要提供一个")
    rows = conn.execute(f"select {', '.join(IDIOM_FIELDS)} from idiom where {where} order by word", value if isinstance(value, tuple) else (value,)).fetchall()
    conn.close()
    return [dict(zip(IDIOM_FIELDS, row)) for row in rows]


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="查询成语词典")
    add_paths(parser, progress=False)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--word")
    group.add_argument("--pinyin")
    group.add_argument("--abbreviation")
    args = parser.parse_args(argv)
    result = query_idiom(word=args.word, pinyin=args.pinyin, abbreviation=args.abbreviation, dictionary_db=getattr(args, "dictionary_db", None), timezone=args.timezone or "local")
    print_json(result)


if __name__ == "__main__":
    main()
