from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from db_session import session
from database import Watchlist
import requests

def is_valid_symbol(symbol, name):
    try:
        response = requests.get("https://api.coingecko.com/api/v3/coins/list")
        if response.status_code != 200:
            return False
        coins = response.json()

        for coin in coins:
            if coin['symbol'].lower() == symbol.lower() and coin['name'].lower() == name.lower():
                return True
        return False
    except Exception as e:
        print("CoinGecko check error:", e)
        return False

class MenuScreen(Screen):
    pass


class NewEntryScreen(Screen):
    def add_coin(self):
        name = self.ids.name_input.text.strip()
        symbol = self.ids.symbol_input.text.strip().lower()

        if not name or not symbol:
            self.ids.feedback_label.text = "Please enter both name and symbol."
            return

        if not is_valid_symbol(symbol, name):
            self.ids.feedback_label.text = " Invalid symbol or name. Please try again."
            return

        existing = session.query(Watchlist).filter_by(symbol=symbol.upper()).first()
        if existing:
            self.ids.feedback_label.text = " Coin already exists in your watchlist."
            return

        new_coin = Watchlist(name=name, symbol=symbol.upper(), last_price=0.0)
        session.add(new_coin)
        session.commit()
        self.ids.feedback_label.text = f" {symbol.upper()} added successfully!"


class ViewWatchlistScreen(Screen):
    def on_pre_enter(self, *args):
        coins = session.query(Watchlist).all()
        content = "\n".join([f"{coin.name} ({coin.symbol}): ${coin.last_price}" for coin in coins])
        self.ids.watchlist_label.text = content if content else "No coins added yet."


class RefreshPricesScreen(Screen):
    def on_pre_enter(self, *args):
        self.ids.refresh_feedback.text = ""

    def refresh_prices(self):
        try:
            coins = session.query(Watchlist).all()
            symbols = [coin.symbol.lower() for coin in coins]
            if not symbols:
                self.ids.refresh_feedback.text = "No coins in your watchlist."
                return

            url = f"https://api.coingecko.com/api/v3/simple/price"
            params = {
                "ids": "",
                "vs_currencies": "usd"
            }
            coin_list = requests.get("https://api.coingecko.com/api/v3/coins/list").json()
            symbol_to_id = {}
            for coin in coin_list:
                if coin["symbol"].lower() in symbols:
                    symbol_to_id[coin["symbol"].lower()] = coin["id"]

            for coin in coins:
                symbol = coin.symbol.lower()
                coin_id = symbol_to_id.get(symbol)
                if not coin_id:
                    continue
                params["ids"] = coin_id
                response = requests.get(url, params=params)
                price_data = response.json()
                coin.last_price = price_data.get(coin_id, {}).get("usd", 0.0)

            session.commit()
            self.ids.refresh_feedback.text = "Prices refreshed successfully!"
        except Exception as e:
            print("Error refreshing prices:", e)
            self.ids.refresh_feedback.text = "Failed to refresh prices."

class WatchlistApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(MenuScreen(name='menu'))
        sm.add_widget(NewEntryScreen(name='new_entry'))
        sm.add_widget(ViewWatchlistScreen(name='view_watchlist'))
        sm.add_widget(RefreshPricesScreen(name='refresh_prices'))
        return sm


if __name__ == '__main__':
    WatchlistApp().run()
