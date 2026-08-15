from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import add_paths, print_json, resolve
from db import connect_progress


def init_progress_db(timezone="local", progress_db=None):
    cfg = resolve(timezone=timezone, progress_db=progress_db)
    conn = connect_progress(cfg["progress_db"])
    conn.close()
    return {"progress_db": str(cfg["progress_db"]), "initialized": True}


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="初始化成语学习记录库")
    add_paths(parser, dictionary=False)
    args = parser.parse_args(argv)
    result = init_progress_db(timezone=args.timezone or "local", progress_db=getattr(args, "progress_db", None))
    print_json(result)


if __name__ == "__main__":
    main()
