from datetime import datetime

from sqlalchemy import Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Date, DateTime, Float, Integer, String

from storage.db.models.base import Base


class Game(Base):
    __tablename__ = "games"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    image: Mapped[str] = mapped_column(String, nullable=True)
    url: Mapped[str] = mapped_column(String, nullable=True)
    platform: Mapped[str] = mapped_column(String, nullable=True)
    release_date: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    publisher: Mapped[str] = mapped_column(String, nullable=True)
    genres: Mapped[str] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    prices: Mapped[list["GamePrice"]] = relationship(
        "GamePrice", back_populates="game", cascade="all, delete-orphan"
    )


class GamePrice(Base):
    __tablename__ = "game_prices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    game_id: Mapped[int] = mapped_column(ForeignKey("games.id"), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=True)
    region: Mapped[str] = mapped_column(String, nullable=False)
    edition_title: Mapped[str] = mapped_column(String, nullable=False)
    original_price: Mapped[str] = mapped_column(String, nullable=True)
    discount_price: Mapped[str] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    game: Mapped["Game"] = relationship("Game", back_populates="prices")
