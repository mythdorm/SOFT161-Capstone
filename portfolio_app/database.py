from datetime import datetime
from sys import stderr

from sqlalchemy.exc import SQLAlchemyError

from portfolio import PortfolioDatabase, CryptoCurrency, Persisted,  PortfolioEntry, ValueCheck, CryptoPortfolio





'''

import  

url = "https://api.coingecko.com/api/v3/ping"

headers = {
    "accept": "application/json",
    "x-cg-demo-api-key": "CG-kzdgQSUHvrkJnXGFkJwaeHHD"
}

response = requests.get(url, headers=headers)

print(response.text)
'''


def already_has_data(session):
    return any(session.query(table).first() is not None for table in Persisted.metadata.sorted_tables)


def add_starter_data(session):
    pass
    # s_coin = CryptoCurrency(name = "S_Coin", symbol = "SC", current_price = 400)
    #session.add(s_coin)

def main():
    try:
        url = PortfolioDatabase.construct_mysql_url('localhost', 3306, 'portfolio', 'root', 'Mpathy09*')
        portfolio_base = PortfolioDatabase(url)
        portfolio_base.ensure_tables_exist()
        print('Tables created.')
        session = portfolio_base.create_session()
        if already_has_data(session):
            print('Not creating records because some already exist.')
        else:
            add_starter_data(session)
            session.commit()
            print('Records created.')
    except SQLAlchemyError as exception:
        print('Database setup failed!', file=stderr)
        print(f'Cause: {exception}', file=stderr)
        exit(1)


if __name__ == '__main__':
    main()