from typing import Optional
from pydantic import BaseModel, field_validator
import re


VALID_REGIONS = {"georgia_usa", "ottawa_canada"}


class Bookstore(BaseModel):
    name: str
    region: str
    address: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    facebook: Optional[str] = None
    instagram: Optional[str] = None
    tiktok: Optional[str] = None

    @field_validator("region")
    @classmethod
    def validate_region(cls, v: str) -> str:
        if v not in VALID_REGIONS:
            raise ValueError(f"region must be one of {VALID_REGIONS}, got {v!r}")
        return v

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        v = v.strip().lower()
        if not re.match(r"[^@]+@[^@]+\.[^@]+", v):
            return None
        return v

    @field_validator("website", "facebook", "instagram", "tiktok")
    @classmethod
    def normalize_url(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        v = v.strip()
        if v and not v.startswith(("http://", "https://")):
            v = "https://" + v
        return v or None

    def dedup_key(self) -> str:
        return f"{self.region}::{self.name.lower().strip()}"

    def to_sheet_row(self, region_label: str) -> list[str]:
        from datetime import datetime, timezone

        return [
            region_label,
            self.name,
            self.address or "",
            self.email or "",
            self.phone or "",
            self.website or "",
            self.facebook or "",
            self.instagram or "",
            self.tiktok or "",
            datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        ]
