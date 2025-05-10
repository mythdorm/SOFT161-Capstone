from sqlalchemy import (
    create_engine, Column, Integer, String,
    ForeignKey, Date, Float
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker

Persisted = declarative_base()

class User(Persisted):
    __tablename__ = 'users'
    user_id   = Column(Integer, primary_key=True)
    user_name = Column(String(265), unique=True, nullable=False)
    crypto_portfolio = relationship("CryptoPortfolio", back_populates="user", cascade="all, delete-orphan")
    watchlist = relationship("Watchlist", back_populates="user", cascade="all, delete-orphan")
    watch_cryptos = relationship('UserWatchCrypto',back_populates='user', cascade='all, delete-orphan')

class CryptoCurrencies(Persisted):
    __tablename__ = 'crypto_currencies'
    crypto_id      = Column(Integer, primary_key=True)
    name           = Column(String(265), nullable=False)
    symbol         = Column(String(265), nullable=False, unique=True)
    current_price  = Column(Float, nullable=False)
    previous_value = Column(Float)
    percent_change = Column(Float)
    portfolio_entry = relationship("PortfolioEntry", back_populates="crypto", cascade="all, delete-orphan")

class PortfolioEntry(Persisted):
    __tablename__ = 'portfolio_entry'
    entry_id = Column(Integer, primary_key=True)
    crypto_id = Column(Integer, ForeignKey('crypto_currencies.crypto_id', ondelete='CASCADE'), nullable=False)
    quantity = Column(Float, nullable=False)
    date = Column(Date, nullable=False)
    purchase_price = Column(Float, nullable=False)
    crypto = relationship('CryptoCurrencies', back_populates='portfolio_entry')
    crypto_portfolios = relationship('CryptoPortfolio', back_populates='entry', cascade="all, delete-orphan")

class CryptoPortfolio(Persisted):
    __tablename__ = 'crypto_portfolio'
    entry_id = Column(Integer, ForeignKey('portfolio_entry.entry_id', ondelete='CASCADE'), primary_key=True)
    user_id  = Column(Integer, ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    user  = relationship('User',           back_populates='crypto_portfolio')
    entry = relationship('PortfolioEntry', back_populates='crypto_portfolios')

class Watchlist(Persisted):
    __tablename__ = 'watchlist'
    id           = Column(Integer, primary_key=True)
    symbol       = Column(String(265), nullable=False)
    name         = Column(String(265), nullable=False)
    target_price = Column(Float)
    last_price   = Column(Float)
    user_id      = Column(Integer, ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    user = relationship("User", back_populates="watchlist")

class WatchCryptoMaster(Persisted):
    __tablename__ = 'watch_crypto_master'
    id             = Column(Integer, primary_key=True)
    name           = Column(String(256), nullable=False)
    symbol         = Column(String(32), nullable=False, unique=True)
    current_price  = Column(Float, nullable=False)

class UserWatchCrypto(Persisted):
    __tablename__ = 'user_watch_crypto'
    user_id   = Column(Integer, ForeignKey('users.user_id', ondelete='CASCADE'), primary_key=True)
    crypto_id = Column(Integer, ForeignKey('watch_crypto_master.id', ondelete='CASCADE'), primary_key=True)
    target_price = Column(Float)
    user   = relationship('User', back_populates='watch_cryptos')
    crypto = relationship('WatchCryptoMaster')

class UserCrypto(Persisted):
    __tablename__ = 'user_crypto'
    user_id   = Column(Integer, ForeignKey('users.user_id', ondelete='CASCADE'), primary_key=True)
    crypto_id = Column(Integer, ForeignKey('crypto_currencies.crypto_id', ondelete='CASCADE'), primary_key=True)
    user   = relationship("User",           back_populates="user_cryptos")
    crypto = relationship("CryptoCurrencies", back_populates="user_cryptos")

User.user_cryptos = relationship("UserCrypto", back_populates="user", cascade="all, delete-orphan")
CryptoCurrencies.user_cryptos = relationship("UserCrypto", back_populates="crypto", cascade="all, delete-orphan")

class UsersDatabase:
    @staticmethod
    def construct_mysql_url(authority, port, database, user, password):
        return f'mysql+mysqlconnector://{user}:{password}@{authority}:{port}/{database}'

    @staticmethod
    def construct_in_memory_url():
        return 'sqlite://'

    def __init__(self, url):
        self.engine  = create_engine(url)
        self.Session = sessionmaker(bind=self.engine)

    def ensure_tables_exist(self):
        Persisted.metadata.create_all(self.engine)

    def create_session(self):
        return self.Session()