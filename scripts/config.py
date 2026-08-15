"""Resolve portable dictionary and progress database configuration."""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any


def _platform_home() -> Path:
    if os.name == "nt":
        return Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support"
    return Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))


def default_home() -> Path:
    return _platform_home() / "idiom-accumulation"


def bundled_dictionary() -> Path:
    return Path(__file__).resolve().parents[1] / "assets" / "idioms.db"


def _load_config_file() -> dict[str, Any]:
    path = os.environ.get("IDIOM_CONFIG_FILE")
    if not path:
        return {}
    config_path = Path(path).expanduser()
    if not config_path.is_file():
        raise FileNotFoundError(f"配置文件不存在: {config_path}")
    if config_path.suffix.lower() == ".json":
        data = json.loads(config_path.read_text(encoding="utf-8"))
    else:
        try:
            import tomllib
        except ImportError as exc:
            raise RuntimeError("读取 TOML 配置需要 Python 3.11+") from exc
        data = tomllib.loads(config_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("配置文件根节点必须是对象")
    return data


def resolve(
    timezone: str = "local",
    dictionary_db=None,
    progress_db=None,
    export_dir=None,
    args: argparse.Namespace | None = None,
) -> dict[str, Any]:
    file_config = _load_config_file()
    home = Path(os.environ.get("IDIOM_ACCUMULATION_HOME", file_config.get("home", default_home()))).expanduser()
    dictionary = Path(os.environ.get("IDIOM_DICTIONARY_DB", file_config.get("dictionary_db", bundled_dictionary()))).expanduser()
    progress = Path(os.environ.get("IDIOM_PROGRESS_DB", file_config.get("progress_db", home / "progress.db"))).expanduser()
    export = Path(os.environ.get("IDIOM_EXPORT_DIR", file_config.get("export_dir", home / "exports"))).expanduser()
    tz = os.environ.get("IDIOM_TIMEZONE", file_config.get("timezone", "local"))
    if args:
        if getattr(args, "dictionary_db", None):
            dictionary = Path(args.dictionary_db).expanduser()
        if getattr(args, "progress_db", None):
            progress = Path(args.progress_db).expanduser()
        if getattr(args, "export_dir", None):
            export = Path(args.export_dir).expanduser()
        if getattr(args, "timezone", None) and args.timezone != "local":
            tz = args.timezone
    if dictionary_db:
        dictionary = Path(dictionary_db).expanduser()
    if progress_db:
        progress = Path(progress_db).expanduser()
    if export_dir:
        export = Path(export_dir).expanduser()
    if timezone and timezone != "local":
        tz = timezone
    return {"home": home, "dictionary_db": dictionary, "progress_db": progress, "export_dir": export, "timezone": tz}


def add_paths(parser: argparse.ArgumentParser, *, dictionary: bool = True, progress: bool = True) -> None:
    if dictionary:
        parser.add_argument("--dictionary-db", help="词典 SQLite 路径")
    if progress:
        parser.add_argument("--progress-db", help="学习记录 SQLite 路径")
    parser.add_argument("--timezone", help="复习日期时区，默认 local")


def print_json(value: Any) -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(value, ensure_ascii=False, indent=2, default=str))


def _normalize_tags(value) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        return ",".join(str(v).strip() for v in value if str(v).strip())
    return str(value).strip()
