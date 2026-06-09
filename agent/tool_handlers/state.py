import logging
from typing import Any
from agent.models import Bookstore

logger = logging.getLogger(__name__)

_store: dict[str, Bookstore] = {}
_write_counter: int = 0
WRITE_EVERY = 10


def store_bookstore(data: dict[str, Any]) -> dict[str, Any]:
    global _write_counter
    try:
        bookstore = Bookstore(**data)
    except Exception as exc:
        return {"status": "error", "message": str(exc)}

    key = bookstore.dedup_key()
    if key in _store:
        return {"status": "duplicate", "id": key}

    _store[key] = bookstore
    _write_counter += 1
    logger.info("Stored bookstore: %s (%s)", bookstore.name, bookstore.region)

    return {
        "status": "stored",
        "id": key,
        "total": len(_store),
        "suggest_write": _write_counter >= WRITE_EVERY,
    }


def get_stored_bookstores() -> dict[str, Any]:
    by_region: dict[str, list[dict]] = {}
    for b in _store.values():
        by_region.setdefault(b.region, []).append(
            {"name": b.name, "address": b.address or ""}
        )
    return {
        "total": len(_store),
        "by_region": {r: {"count": len(v), "bookstores": v} for r, v in by_region.items()},
    }


def get_all_bookstores() -> list[Bookstore]:
    return list(_store.values())


def reset_write_counter() -> None:
    global _write_counter
    _write_counter = 0
