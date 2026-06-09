import pytest
from agent.models import Bookstore


def test_valid_bookstore():
    b = Bookstore(name="Test Books", region="georgia_usa", email="info@test.com")
    assert b.name == "Test Books"
    assert b.region == "georgia_usa"
    assert b.email == "info@test.com"


def test_invalid_region():
    with pytest.raises(Exception):
        Bookstore(name="Test Books", region="invalid_region")


def test_invalid_email_returns_none():
    b = Bookstore(name="Test Books", region="georgia_usa", email="not-an-email")
    assert b.email is None


def test_url_normalization():
    b = Bookstore(name="Test Books", region="ottawa_canada", website="testbooks.ca")
    assert b.website == "https://testbooks.ca"


def test_dedup_key():
    b = Bookstore(name="  The Book Nook  ", region="georgia_usa")
    assert b.dedup_key() == "georgia_usa::the book nook"


def test_to_sheet_row():
    b = Bookstore(
        name="Book Nook",
        region="georgia_usa",
        address="123 Main St",
        phone="555-1234",
    )
    row = b.to_sheet_row("Georgia, USA")
    assert row[0] == "Georgia, USA"
    assert row[1] == "Book Nook"
    assert row[2] == "123 Main St"
    assert row[4] == "555-1234"
    assert len(row) == 10
