from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base, Watchlist
engine = create_engine('mysql+mysqlconnector://root:29052006@localhost/crypto_watchlist')
Base.metadata.bind = engine

DBSession = sessionmaker(bind=engine)
session = DBSession()


if __name__ == '__main__':
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    starter_data = [
        Watchlist(name="Bitcoin", symbol="BTC", last_price=0.0),
        Watchlist(name="Ethereum", symbol="ETH", last_price=0.0)
    ]

    session.add_all(starter_data)
    session.commit()
    print("Installer completed successfully.")
