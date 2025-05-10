import sys
from sqlalchemy.exc import SQLAlchemyError
from database import UsersDatabase, Persisted


def add_starter_data(session):
    pass

def main():
    try:
        url = UsersDatabase.construct_mysql_url(
            'localhost', 3306, 'users', 'root', 'password'
        )
        user_db = UsersDatabase(url)
        user_db.ensure_tables_exist()
        print("Tables created")
        session = user_db.create_session()
        add_starter_data(session)
        session.commit()
        print("Starter data done")
    except SQLAlchemyError as e:
        print("Database setup failed", file=sys.stderr)
        print(f"Cause: {e}", file=sys.stderr)

if __name__ == '__main__':
    main()