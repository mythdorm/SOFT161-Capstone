from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base
engine = create_engine('mysql+mysqlconnector://root:29052006@localhost/crypto_watchlist')
Base.metadata.bind = engine
DBSession = sessionmaker(bind=engine)
session = DBSession()
