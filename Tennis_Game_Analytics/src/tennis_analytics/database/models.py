"""Database tables for the SportRadar Tennis v3 data feeds."""

from sqlalchemy import Boolean, ForeignKey, Integer, PrimaryKeyConstraint, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class Category(Base):
    __tablename__ = "categories"
    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    country_code: Mapped[str | None] = mapped_column(String(8))
    competitions: Mapped[list["Competition"]] = relationship(back_populates="category")

class Competition(Base):
    __tablename__ = "competitions"
    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    name: Mapped[str] = mapped_column(String(250), nullable=False)
    category_id: Mapped[str | None] = mapped_column(ForeignKey("categories.id"))
    parent_id: Mapped[str | None] = mapped_column(String(100))
    competition_type: Mapped[str | None] = mapped_column(String(50))
    gender: Mapped[str | None] = mapped_column(String(30))
    level: Mapped[str | None] = mapped_column(String(50))
    category: Mapped[Category | None] = relationship(back_populates="competitions")

class Complex(Base):
    __tablename__ = "complexes"
    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    name: Mapped[str] = mapped_column(String(250), nullable=False)
    venues: Mapped[list["Venue"]] = relationship(back_populates="complex")

class Venue(Base):
    __tablename__ = "venues"
    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    complex_id: Mapped[str | None] = mapped_column(ForeignKey("complexes.id"))
    name: Mapped[str] = mapped_column(String(250), nullable=False)
    capacity: Mapped[int | None] = mapped_column(Integer)
    changed: Mapped[bool | None] = mapped_column(Boolean)
    city_id: Mapped[str | None] = mapped_column(String(100))
    city_name: Mapped[str | None] = mapped_column(String(150))
    country_code: Mapped[str | None] = mapped_column(String(8))
    country_name: Mapped[str | None] = mapped_column(String(100))
    map_coordinates: Mapped[str | None] = mapped_column(String(100))
    reduced_capacity: Mapped[bool | None] = mapped_column(Boolean)
    reduced_capacity_max: Mapped[int | None] = mapped_column(Integer)
    timezone: Mapped[str | None] = mapped_column(String(100))
    complex: Mapped[Complex | None] = relationship(back_populates="venues")

class Competitor(Base):
    __tablename__ = "competitors"
    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    name: Mapped[str] = mapped_column(String(250), nullable=False)
    country: Mapped[str | None] = mapped_column(String(100))
    country_code: Mapped[str | None] = mapped_column(String(8))
    abbreviation: Mapped[str | None] = mapped_column(String(30))
    gender: Mapped[str | None] = mapped_column(String(20))
    rankings: Mapped[list["CompetitorRanking"]] = relationship(back_populates="competitor")

class CompetitorRanking(Base):
    __tablename__ = "competitor_rankings"
    __table_args__ = (PrimaryKeyConstraint("competitor_id", "ranking_name", "type_id", "year", "week"),)
    competitor_id: Mapped[str] = mapped_column(ForeignKey("competitors.id"))
    ranking_name: Mapped[str] = mapped_column(String(30))
    type_id: Mapped[int] = mapped_column(Integer)
    year: Mapped[int] = mapped_column(Integer)
    week: Mapped[int] = mapped_column(Integer)
    gender: Mapped[str | None] = mapped_column(String(20))
    rank: Mapped[int | None] = mapped_column(Integer)
    movement: Mapped[int | None] = mapped_column(Integer)
    points: Mapped[int | None] = mapped_column(Integer)
    competitions_played: Mapped[int | None] = mapped_column(Integer)
    competitor: Mapped[Competitor] = relationship(back_populates="rankings")