from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship


Persisted = declarative_base()

class CryptoCurrency(Persisted):
    __tablename__ = 'crypto_currency'
    crypto_id = Column(Integer, primary_key=True)
    name = Column(String(256), nullable=False)
    symbol = Column(String(9), nullable=False)
    current_price = Column(Integer,nullable=False)

    entry = relationship("PortfolioEntry" , uselist=True, back_populates = "crypto_currency")

class PortfolioEntry(Persisted):
    __tablename__ = 'portfolio_entry'
    entry_id = Column(Integer, primary_key=True)
    Crypto_id = Column(Integer, ForeignKey('crypto_currency.crypto_id'))
    quantity = Column(Integer)
    date = Column(DateTime)

    crypto = relationship("CryptoCurrency", back_populates="entry")
    value = relationship("ValueCheck", uselist= True, back_populates="entry")

class ValueCheck(Persisted):
    __tablename__ = 'value_check'
    value_id = Column(Integer, primary_key=True)
    entry_id = Column(Integer, ForeignKey('portfolio_entry.entry_id'))
    previous_value = Column(Integer)
    percent_change = Column(Integer)

    entry = relationship("PortfolioEntry", back_populates="value")
    portfolio = relationship("CryptoPortfolio", uselist=True, back_populates="value")

class CryptoPortfolio(Persisted):
    __tablename__ = 'crypto_portfolio'
    entry_id = Column(Integer, ForeignKey('portfolio_entry.entry_id', ondelete='CASCADE'), primary_key=True)
    value_id = Column(Integer, ForeignKey('value_check.entry_id', ondelete='CASCADE'))

    value = relationship("ValueCheck", back_populates="portfolio")

class PortfolioDatabase(object):
    @staticmethod
    def construct_mysql_url(authority, port, database, username, password):
        return f'mysql+mysqlconnector://{username}:{password}@{authority}:{port}/{database}'

    @staticmethod
    def construct_in_memory_url():
        return 'sqlite:///'

    def __init__(self, url):
        self.engine = create_engine(url)  # an engine is like an endpoint, something to connect to
        self.Session = sessionmaker()  # create a class for connections to that endpoint / pylint: disable=invalid-name
        self.Session.configure(bind=self.engine)  # associate the class with the endpoint

    def ensure_tables_exist(self):
        Persisted.metadata.create_all(self.engine)  # create tables for all subclasses of Persisted

    def create_session(self):
        return self.Session()  # create a new session, which is like a connection to the database


