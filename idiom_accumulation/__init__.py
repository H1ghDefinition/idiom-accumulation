"""Idiom accumulation package - structured, testable interfaces."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent.parent / "scripts"


def _load_module(name: str, filename: str):
    path = _HERE / filename
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


# Load sibling modules inside the package with unique names to avoid cache conflicts
_query = _load_module("idiom_query_cli", "query_idiom.py")
_add = _load_module("idiom_add_cli", "add_idiom.py")
_list = _load_module("idiom_list_cli", "list_accumulated.py")
_review = _load_module("idiom_review_cli", "review_due.py")
_record = _load_module("idiom_record_cli", "record_review.py")
_stats = _load_module("idiom_stats_cli", "stats.py")
_export = _load_module("idiom_export_cli", "export_progress.py")
_config = _load_module("idiom_config_cli", "config.py")
_init = _load_module("idiom_init_cli", "init_progress_db.py")
_remove = _load_module("idiom_remove_cli", "remove_idiom.py")


# ---------------------------------------------------------------------------
# Unified error shape
# ---------------------------------------------------------------------------
class IdiomError(Exception):
    def __init__(self, error_type: str, message: str):
        super().__init__(message)
        self.error_type = error_type
        self.message = message

    def to_dict(self):
        return {"ok": False, "error": {"type": self.error_type, "message": self.message}}


def _safe_call(fn, *args, **kwargs):
    try:
        result = fn(*args, **kwargs)
        if isinstance(result, dict) and result.get("ok") is False:
            return result
        return {"ok": True, "data": result}
    except IdiomError as exc:
        return exc.to_dict()
    except ValueError as exc:
        return IdiomError("ValidationError", str(exc)).to_dict()
    except FileNotFoundError as exc:
        return IdiomError("FileNotFoundError", str(exc)).to_dict()
    except LookupError as exc:
        return IdiomError("NotFoundError", str(exc)).to_dict()
    except Exception as exc:  # noqa: BLE001
        return IdiomError(type(exc).__name__, str(exc)).to_dict()


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def query(*, word=None, pinyin=None, abbreviation=None, dictionary_db=None, timezone="local"):
    if not any([word, pinyin, abbreviation]):
        return {"ok": False, "error": {"type": "ValidationError", "message": "word、pinyin、abbreviation 至少需要提供一个"}}
    try:
        data = _query.query_idiom(word=word, pinyin=pinyin, abbreviation=abbreviation, dictionary_db=dictionary_db, timezone=timezone)
        return {"ok": True, "data": data}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": {"type": type(exc).__name__, "message": str(exc)}}


def add(
    word: str,
    note: str = "",
    tags=None,
    difficulty: str = "medium",
    timezone: str = "local",
    progress_db=None,
    dictionary_db=None,
    **dynamic_values,
):
    tags = _config._normalize_tags(tags)
    return _safe_call(_add.add_idiom, word=word, note=note, tags=tags, difficulty=difficulty, timezone=timezone, progress_db=progress_db, dictionary_db=dictionary_db, **dynamic_values)


def list_(status=None, tag=None, limit=None, timezone="local", progress_db=None):
    return _safe_call(_list.list_accumulated, status=status, tag=tag, limit=limit, timezone=timezone, progress_db=progress_db)


def review(date=None, limit=None, timezone="local", progress_db=None, dictionary_db=None):
    return _safe_call(_review.review_due, date=date, limit=limit, timezone=timezone, progress_db=progress_db, dictionary_db=dictionary_db)


def record(word: str, result: str, note: str = "", timezone: str = "local", progress_db=None):
    return _safe_call(_record.record_review, word=word, result=result, note=note, timezone=timezone, progress_db=progress_db)


def stats(timezone="local", progress_db=None):
    return _safe_call(_stats.show_stats, timezone=timezone, progress_db=progress_db)


def export_(fmt="json", output=None, timezone="local", progress_db=None):
    return _safe_call(_export.export_progress, fmt=fmt, output=output, timezone=timezone, progress_db=progress_db)


def init(timezone="local", progress_db=None):
    return _safe_call(_init.init_progress_db, timezone=timezone, progress_db=progress_db)


def remove(word: str, timezone="local", progress_db=None):
    return _safe_call(_remove.remove_idiom, word=word, timezone=timezone, progress_db=progress_db)


__all__ = [
    "query",
    "add",
    "list_",
    "review",
    "record",
    "stats",
    "export_",
    "init",
    "remove",
]
