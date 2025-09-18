from sqlalchemy import (
    Column, Integer, BigInteger, String, Text, Float, Boolean, ForeignKey, JSON
)
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func
from sqlalchemy.types import DateTime

Base = declarative_base()

class TelegramUser(Base):
    __tablename__ = "telegram_users"

    id = Column(Integer, primary_key=True)
    telegram_id = Column(BigInteger, unique=True, nullable=False)
    username = Column(String, nullable=True)

    grass_accounts = relationship("GrassAccount", back_populates="owner", cascade="all, delete-orphan")

class Proxy(Base):
    __tablename__ = "proxies"

    id = Column(Integer, primary_key=True)
    host = Column(String, nullable=False)
    port = Column(Integer, nullable=False)
    username = Column(String, nullable=True)
    password = Column(String, nullable=True)
    is_taken = Column(Boolean, default=False)

    grass_accounts = relationship("GrassAccount", back_populates="proxy")

class Fingerprint(Base):
    __tablename__ = "fingerprints"

    id = Column(Integer, primary_key=True)
    user_agent = Column(Text, nullable=False)
    tls_fingerprint = Column(Text, nullable=False)
    other_data = Column(JSON, nullable=True)

    grass_accounts = relationship("GrassAccount", back_populates="fingerprint")

class GrassAccount(Base):
    __tablename__ = "grass_accounts"

    id = Column(Integer, primary_key=True)
    owner_id = Column(Integer, ForeignKey("telegram_users.id", ondelete="CASCADE"), nullable=False)
    email = Column(String, nullable=False)
    access_token = Column(Text, nullable=True)
    refresh_token = Column(Text, nullable=True)
    user_id_grass = Column(String, nullable=True)
    proxy_id = Column(Integer, ForeignKey("proxies.id"), nullable=True)
    fingerprint_id = Column(Integer, ForeignKey("fingerprints.id"), nullable=True)
    points = Column(Float, default=0.0)

    owner = relationship("TelegramUser", back_populates="grass_accounts")
    proxy = relationship("Proxy", back_populates="grass_accounts")
    fingerprint = relationship("Fingerprint", back_populates="grass_accounts")
