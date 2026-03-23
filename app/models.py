from __future__ import annotations

import re
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


ACCEPT_LANGUAGE_PATTERN = re.compile(
    r"^[A-Za-z]{1,8}(?:-[A-Za-z0-9]{1,8})?(?:\s*;\s*q=(?:0(?:\.\d{1,3})?|1(?:\.0{1,3})?))?"
    r"(?:\s*,\s*[A-Za-z]{1,8}(?:-[A-Za-z0-9]{1,8})?(?:\s*;\s*q=(?:0(?:\.\d{1,3})?|1(?:\.0{1,3})?))?)*$"
)


class UserCreate(BaseModel):
    name: str = Field(min_length=1)
    email: EmailStr
    age: Optional[int] = Field(default=None, gt=0)
    is_subscribed: Optional[bool] = None


class Product(BaseModel):
    product_id: int
    name: str
    category: str
    price: float


class LoginRequest(BaseModel):
    username: str = Field(min_length=1)
    password: str = Field(min_length=1)


class UserProfile(BaseModel):
    user_id: str
    username: str
    authenticated: bool = True


class CommonHeaders(BaseModel):
    user_agent: str = Field(min_length=1)
    accept_language: str = Field(min_length=1)

    @field_validator("accept_language")
    @classmethod
    def validate_accept_language(cls, value: str) -> str:
        if not ACCEPT_LANGUAGE_PATTERN.fullmatch(value.strip()):
            raise ValueError(
                "Invalid Accept-Language format. Example: en-US,en;q=0.9,es;q=0.8"
            )
        return value
