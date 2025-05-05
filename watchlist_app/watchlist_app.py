from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from watchlist import session,current_user
from watchlist import Watchlist
from pycoingecko import CoinGeckoAPI
from kivy.uix.popup import Popup
from kivy.uix.label import Label
import time



def is_valid_symbol(symbol, name):
    try:
        cg = CoinGeckoAPI()
        coins = cg.get_coins_list()
        for coin in coins:
            if coin['symbol'].lower() == symbol.lower() and coin['name'].lower() == name.lower():
                return True
        return False
    except Exception as e:
        print("CoinGecko check error:", e)
        return False

class MenuScreen(Screen):
    def on_pre_enter(self):
        coins = session.query(Watchlist).all()
        reached_targets = [coin for coin in coins if coin.target_price and coin.last_price >= coin.target_price]
        self.ids.summary_label.text = f"Tracking {len(coins)} coins. {len(reached_targets)} reached targets."

class NewEntryScreen(Screen):
    def add_coin(self):
        name = self.ids.name_input.text.strip()
        symbol = self.ids.symbol_input.text.strip().lower()
        target = self.ids.target_input.text.strip()

        if not name or not symbol:
            self.ids.feedback_label.text = "Please enter both name and symbol."
            return

        if not is_valid_symbol(symbol, name):
            self.ids.feedback_label.text = "Invalid symbol or name."
            return

        existing = session.query(Watchlist).filter_by(symbol=symbol.upper()).first()
        if existing:
            self.ids.feedback_label.text = "Coin already exists in your watchlist."
            return

        target_price = float(target) if target else None
        new_coin = Watchlist(
            name=name,
            symbol=symbol.upper(),
            last_price=0.0,
            target_price=target_price,
            user=current_user
        )
        session.add(new_coin)
        session.commit()

        self.ids.feedback_label.text = f"{symbol.upper()} added successfully!"
        self.ids.name_input.text = ""
        self.ids.symbol_input.text = ""
        self.ids.target_input.text = ""

class ViewWatchlistScreen(Screen):
    def on_pre_enter(self):
        self.refresh_watchlist()

    def refresh_watchlist(self):
        coins = session.query(Watchlist).all()
        layout = self.ids.watchlist_layout
        layout.clear_widgets()

        if not coins:
            label = Label(
                text="No coins added yet.",
                size_hint_y=None,
                height=40,
                halign='center',
                valign='middle',
                text_size=(None, 40)
            )
            layout.add_widget(label)
        else:
            for coin in coins:
                highlight = "[color=00ff00]" if coin.target_price and coin.last_price >= coin.target_price else ""
                reset = "[/color]" if highlight else ""
                label = Label(
                    text=f"{highlight}{coin.name} ({coin.symbol}): ${coin.last_price:.2f} (Target: {coin.target_price}){reset}",
                    markup=True,
                    size_hint_y=None,
                    height=40,
                    halign='center',
                    valign='middle',
                    text_size=(None, 40)
                )
                layout.add_widget(label)

class RefreshPricesScreen(Screen):
    def on_pre_enter(self):
        self.ids.refresh_feedback.text = ""

    def refresh_prices(self):
        from pycoingecko import CoinGeckoAPI
        cg = CoinGeckoAPI()
        coins = session.query(Watchlist).filter_by(user_id=current_user.user_id).all()
        symbols = [coin.symbol.lower() for coin in coins]
        if not symbols:
            return "No coins in your watchlist."

        try:
            coin_list = cg.get_coins_list()
            symbol_to_id = {coin["symbol"].lower(): coin["id"] for coin in coin_list if
                            coin["symbol"].lower() in symbols}

            ids_to_fetch = ",".join(symbol_to_id.values())
            prices = cg.get_price(ids=ids_to_fetch, vs_currencies='usd')

            for coin in coins:
                coin_id = symbol_to_id.get(coin.symbol.lower())
                if not coin_id:
                    continue

                time.sleep(1.2)  # Respect CoinGecko rate limits
                new_price = prices.get(coin_id, {}).get("usd", 0.0)
                coin.last_price = new_price
                print(f"Updated {coin.symbol} to ${new_price}")

            session.commit()
            return "Prices refreshed successfully!"

        except Exception as e:
            print("Error refreshing prices:", e)
            return "Failed to refresh prices."


def show_target_popup(self, coin_name, price):
        popup = Popup(
            title='Target Reached!',
            content=Label(text=f"{coin_name} reached ${price:.2f}"),
            size_hint=(0.6, 0.4)
        )
        popup.open()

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
