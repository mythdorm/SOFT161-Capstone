import os
from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

Persisted = declarative_base()

# User model
class UserData(Persisted):
    __tablename__ = 'user_data'
    user_id = Column(Integer, primary_key=True)
    username = Column(String(255), unique=True, nullable=False)

    watchlist = relationship("Watchlist", back_populates="user", cascade="all, delete-orphan")

# Watchlist model
class Watchlist(Persisted):
    __tablename__ = 'watchlist'

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    symbol = Column(String, nullable=False)
    target_price = Column(Float)
    last_price = Column(Float)
    user_id = Column(Integer, ForeignKey('user_data.user_id'), nullable=False)

    user = relationship("UserData", back_populates="watchlist")

# Watchlist database handler
class WatchlistDatabase:
    @staticmethod
    def construct_mysql_url(authority, port, database, username, password):
        return f'mysql+mysqlconnector://{username}:{password}@{authority}:{port}/{database}'

    @staticmethod
    def construct_in_memory_url():
        return 'sqlite:///'

    def __init__(self, url):
        self.engine = create_engine(url)
        self.Session = sessionmaker()
        self.Session.configure(bind=self.engine)

    def ensure_tables_exist(self):
        Persisted.metadata.create_all(self.engine)

    def create_session(self):
        return self.Session()

# Compute shared DB path relative to this file's location
db_path = os.path.join(os.path.dirname(__file__), '..', 'watchlist_app.db')
engine = create_engine(f'sqlite:///{os.path.abspath(db_path)}')
Session = sessionmaker(bind=engine)
session = Session()

if __name__ == '__main__':
    Persisted.metadata.drop_all(engine)
    Persisted.metadata.create_all(engine)


# Ensure all tables are created
Persisted.metadata.create_all(engine)

# Create a default user if not exists
default_user = session.query(UserData).filter_by(username="default_user").first()
if not default_user:
    default_user = UserData(username="default_user")
    session.add(default_user)
    session.commit()

# Make default user globally accessible for app logic
current_user = session.query(UserData).filter_by(username="default_user").first()

# Clear only the current user's watchlist
def reset_watchlist_for_user(user):
    session.query(Watchlist).filter_by(user_id=user.user_id).delete()
    session.commit()
