from unittest import TestCase
from installer.database import UsersDatabase, User, CryptoCurrencies, PortfolioEntry, CryptoPortfolio, Watchlist, WatchCryptoMaster, UserWatchCrypto, UserCrypto
from run_app import IntegratedApp
from portfolio_app.portfolio_app import NewCryptoScreen

class TestDatabase(TestCase):
    def test_create_user(self):
        url = UsersDatabase.construct_in_memory_url()
        user_database = UsersDatabase(url)
        user_database.ensure_tables_exist()
        session = user_database.create_session()

        user_name = "test_user"
        IntegratedApp._create_user(session, user_name)
        actual = session.query(User).filter(User.user_name == "test_user").count()
        self.assertEqual(actual, 1)
        session.close()

    def test_get_users(self):
        url = UsersDatabase.construct_in_memory_url()
        user_database = UsersDatabase(url)
        user_database.ensure_tables_exist()
        session = user_database.create_session()

        IntegratedApp._create_user(session, "test_user1")
        IntegratedApp._create_user(session, "test_user2")
        IntegratedApp._create_user(session, "test_user3")
        actual = IntegratedApp._get_users(session)
        self.assertEqual( [('test_user1',), ('test_user2',), ('test_user3',)], actual)
        session.close()

    def test_add_crypto(self):
        url = UsersDatabase.construct_in_memory_url()
        user_database = UsersDatabase(url)
        user_database.ensure_tables_exist()
        session = user_database.create_session()

        NewCryptoScreen._add_crypto(session, "zzz", "zzz", "120")
        actual = session.query(CryptoCurrencies).filter(CryptoCurrencies.crypto_id == 1).one()
        self.assertEqual(actual.name, "zzz")
        self.assertEqual(actual.symbol, "zzz")
        self.assertEqual(actual.current_price, 120)
