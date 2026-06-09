import pytest
from agent.tool_handlers.state import store_bookstore, get_stored_bookstores, _store


def setup_function():
    _store.clear()


def test_store_bookstore_success():
    result = store_bookstore({"name": "Aardvark Books", "region": "georgia_usa"})
    assert result["status"] == "stored"
    assert result["total"] == 1


def test_store_bookstore_duplicate():
    store_bookstore({"name": "Aardvark Books", "region": "georgia_usa"})
    result = store_bookstore({"name": "Aardvark Books", "region": "georgia_usa"})
    assert result["status"] == "duplicate"


def test_store_bookstore_different_regions():
    store_bookstore({"name": "Aardvark Books", "region": "georgia_usa"})
    result = store_bookstore({"name": "Aardvark Books", "region": "ottawa_canada"})
    assert result["status"] == "stored"
    assert result["total"] == 2


def test_store_bookstore_invalid_region():
    result = store_bookstore({"name": "Aardvark Books", "region": "mars"})
    assert result["status"] == "error"


def test_get_stored_bookstores_empty():
    result = get_stored_bookstores()
    assert result["total"] == 0
    assert result["by_region"] == {}


def test_get_stored_bookstores_populated():
    store_bookstore({"name": "Book A", "region": "georgia_usa"})
    store_bookstore({"name": "Book B", "region": "georgia_usa"})
    store_bookstore({"name": "Book C", "region": "ottawa_canada"})
    result = get_stored_bookstores()
    assert result["total"] == 3
    assert result["by_region"]["georgia_usa"]["count"] == 2
    assert result["by_region"]["ottawa_canada"]["count"] == 1
