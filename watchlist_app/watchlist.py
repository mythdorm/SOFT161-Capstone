from sqlalchemy import create_engine, Integer, Column, String, ForeignKey, Date, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Relationship, relationship, sessionmaker

Persisted = declarative_base()


class User(Persisted):
    __tablename__ = 'users'
    user_id = Column(Integer, primary_key=True)
    user_name = Column(String(265), nullable=False)
    password = Column(String(256), nullable=False)
    data = relationship('UserData', uselist=True, back_populates='user')


class UserData(Persisted):
    __tablename__ = 'user_data'
    user_id = Column(Integer, ForeignKey('users.user_id', ondelete='CASCADE'), primary_key=True)
    portfolio_data = Column(Integer, ForeignKey('crypto_portfolio.entry_id', ondelete='CASCADE'), nullable=False)

    user = relationship('User', back_populates='data')
    portfolio = relationship('CryptoPortfolio', back_populates='data')


class CryptoPortfolio(Persisted):
    __tablename__ = 'crypto_portfolio'
    entry_id = Column(Integer, ForeignKey('portfolio_entry.entry_id', ondelete='CASCADE'), primary_key=True)
    user_id = Column(Integer, ForeignKey('user_data.user_id', ondelete='CASCADE'))

    data = relationship('UserData', back_populates='portfolio')
    entry = relationship('PortfolioEntry', back_populates='portfolio')


class PortfolioEntry(Persisted):
    __tablename__ = 'portfolio_entry'
    entry_id = Column(Integer, primary_key=True)
    crypto_id = Column(Integer, ForeignKey('crypto_currencies.crypto_id', ondelete='CASCADE'), nullable=False)
    quantity = Column(Integer, nullable=False)
    date = Column(Date, nullable=False)

    crypto = relationship('CryptoCurrencies', back_populates='entries')
    portfolio = relationship('CryptoPortfolio', back_populates='entry')


class CryptoCurrencies(Persisted):
    __tablename__ = 'crypto_currencies'
    crypto_id = Column(Integer, primary_key=True)
    name = Column(String(265), nullable=False)
    symbol = Column(String(265))
    current_price = Column(Integer, nullable=False)
    previous_value = Column(Integer)
    percent_change = Column(Integer)

    entries = relationship('PortfolioEntry', back_populates='crypto')


class Watchlist(Persisted):
    __tablename__ = 'watchlist'
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    symbol = Column(String(10), nullable=False, unique=True)
    last_price = Column(Float)
    target_price = Column(Float, nullable=True)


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
