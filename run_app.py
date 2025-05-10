import os
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager
from sqlalchemy import inspect, text

from installer.database import UsersDatabase, User, Persisted
from main_app.main_app import LoginScreen, MainNavigationScreen, AboutScreen
from portfolio_app.portfolio_app import (
    PortfolioHomeScreen, NewCryptoScreen, NewPortfolioScreen,
    PortfolioValueScreen, EntryDeleteScreen, CryptoDeleteScreen
)
from watchlist_app.watchlist_app import (
    MenuScreen, NewEntryScreen, ViewWatchlistScreen, RefreshPricesScreen
)

class IntegratedApp(App):
    session      = None
    current_user = None
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        url = UsersDatabase.construct_mysql_url(
            'localhost', 3306, 'users', 'root', 'password'
        )
        db = UsersDatabase(url)
        db.ensure_tables_exist()
        engine = db.engine
        insp   = inspect(engine)
        cols   = [c["name"] for c in insp.get_columns("portfolio_entry")]
        if "purchase_price" not in cols:
            with engine.connect() as conn:
                conn.execute(text("""ALTER TABLE portfolio_entry ADD COLUMN purchase_price DOUBLE NOT NULL DEFAULT 0 AFTER date"""))
                conn.commit()
        self.session = db.create_session()

    def switch_user(self, username):
        self.session.commit()
        usr = (
            self.session.query(User)
            .filter_by(user_name=username)
            .first()
        )
        if not usr:
            usr = User(user_name=username)
            self.session.add(usr)
            self.session.commit()
        self.current_user = usr
        for s in self.sm.screens:
            if hasattr(s, "refresh_user_data"):
                s.refresh_user_data()

    def build(self):
        kv_path = os.path.join(os.path.dirname(__file__), "user_interface.kv")
        root = Builder.load_file(kv_path)
        self.sm = root
        return root

    def on_stop(self):
        for table in reversed(Persisted.metadata.sorted_tables):
            self.session.execute(table.delete())
        self.session.commit()
        print("✔ Cleared all data on shutdown.")

if __name__ == "__main__":
    IntegratedApp().run()
