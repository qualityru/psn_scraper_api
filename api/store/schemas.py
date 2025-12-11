from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel


class GameSort(str, Enum):
    title = "title"
    platform = "platform"
    release_date = "release_date"


class Order(str, Enum):
    asc = "asc"
    desc = "desc"


class Platform(str, Enum):
    ps4 = "PS4"
    ps5 = "PS5"
    ps4_pas5 = "PS4, PS5"


class PriceSchema(BaseModel):
    edition_title: str
    original_price: str
    discount_price: str
    region: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


class GameSchema(BaseModel):
    id: int
    title: str
    release_date: Optional[datetime]
    image: Optional[str]
    platform: Optional[str]
    publisher: Optional[str]
    release_date: Optional[datetime]
    genres: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime
    prices: List[PriceSchema]


class PaginatedGamesSchema(BaseModel):
    page: int
    page_size: int
    total: int
    pages: int
    items: List[GameSchema]


class GamesSchema(BaseModel):
    items: List[GameSchema]
