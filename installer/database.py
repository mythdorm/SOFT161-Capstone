from sqlalchemy import create_engine, Integer, Column, String, ForeignKey, Date, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Relationship, relationship, sessionmaker

Persisted = declarative_base()


class User(Persisted):
    __tablename__ = 'users'
    user_id = Column(Integer, primary_key=True)
    user_name = Column(String(265), nullable=False)
    # password = Column(String(256), nullable=True)
    # data = relationship('UserData', uselist=True, back_populates='user')
    user_data = relationship("UserData", back_populates="user")
    crypto_portfolio = relationship("CryptoPortfolio", back_populates="user")


class UserData(Persisted):
    __tablename__ = 'user_data'
    user_id = Column(Integer, ForeignKey('users.user_id', ondelete='CASCADE'), primary_key=True)
    portfolio_data = Column(Integer, ForeignKey('crypto_portfolio.entry_id', ondelete='CASCADE'), nullable=True)

    user = relationship('User', back_populates='user_data', foreign_keys=user_id)
    crypto_portfolio = relationship('CryptoPortfolio', back_populates='user_data', foreign_keys=portfolio_data)
    watchlist = relationship("Watchlist", back_populates="user_data", cascade="all, delete-orphan")


class CryptoPortfolio(Persisted):
    __tablename__ = 'crypto_portfolio'
    entry_id = Column(Integer, ForeignKey('portfolio_entry.entry_id', ondelete='CASCADE'), primary_key=True)
    user_id = Column(Integer, ForeignKey('users.user_id', ondelete='CASCADE'))

    user = relationship('User', back_populates='crypto_portfolio', foreign_keys=user_id)
    entry = relationship('PortfolioEntry', back_populates='crypto_portfolio', foreign_keys=entry_id)
    user_data = relationship('UserData', back_populates='crypto_portfolio')


class PortfolioEntry(Persisted):
    __tablename__ = 'portfolio_entry'
    entry_id = Column(Integer, primary_key=True)
    crypto_id = Column(Integer, ForeignKey('crypto_currencies.crypto_id', ondelete='CASCADE'), nullable=False)
    quantity = Column(Integer, nullable=False)
    date = Column(Date, nullable=False)

    crypto = relationship('CryptoCurrencies', back_populates='portfolio_entry', foreign_keys=crypto_id)
    crypto_portfolio = relationship('CryptoPortfolio', back_populates='entry')


class CryptoCurrencies(Persisted):
    __tablename__ = 'crypto_currencies'
    crypto_id = Column(Integer, primary_key=True)
    name = Column(String(265), nullable=False)
    symbol = Column(String(265))
    current_price = Column(Integer, nullable=False)
    previous_value = Column(Integer)
    percent_change = Column(Integer)

    portfolio_entry = relationship('PortfolioEntry', back_populates='crypto')
class Watchlist(Persisted):
    __tablename__ = 'watchlist'

    id = Column(Integer, primary_key=True)
    name = Column(String(265), nullable=False)
    symbol = Column(String(265), nullable=False)
    target_price = Column(Float)
    last_price = Column(Float)
    user_id = Column(Integer, ForeignKey('user_data.user_id'), nullable=False)

    user = relationship("UserData", back_populates="watchlist")
    user_data = relationship("UserData", back_populates="watchlist")

class UsersDatabase(object):
    @staticmethod
    def construct_mysql_url(authority, port, database, user, password):
        return f'mysql+mysqlconnector://{user}:{password}@{authority}:{port}/{database}'

    @staticmethod
    def construct_in_memory_url():
        return 'sqlite://'

    def __init__(self, url):
        self.engine = create_engine(url)
        self.Session = sessionmaker()
        self.Session.configure(bind=self.engine)

    def ensure_tables_exist(self):
        Persisted.metadata.create_all(self.engine)

    def create_session(self):
        return self.Session()
