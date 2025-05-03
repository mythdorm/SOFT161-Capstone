import sys

from sqlalchemy.exc import SQLAlchemyError

from database import UsersDatabase

def add_starter_data(session):
    pass # If anything needs data to function the first start-up, then that can be added here

def main():
    try:
        url = UsersDatabase.construct_mysql_url('localhost', 3306, 'users', 'root', 'MPathy09*') # Change this according to personal machine
        user_database = UsersDatabase(url)
        user_database.ensure_tables_exist()
        print("Tables created")
        session = user_database.create_session()
        add_starter_data(session)
        session.commit()
        print("Data successfully created")
    except SQLAlchemyError as exception:
        print("Database setup failed", file=sys.stderr)
        print(f"Cause: {exception}", file=sys.stderr)


if __name__ == '__main__':
    main()