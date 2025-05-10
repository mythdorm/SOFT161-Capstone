import time
import threading
from kivy.clock import Clock
from kivy.uix.screenmanager import Screen
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from pycoingecko import CoinGeckoAPI
from installer.db_mixin import DBMixin
from installer.database import (
    UserWatchCrypto,
    Watchlist,
    WatchCryptoMaster,
)

cg = CoinGeckoAPI()

def _popup(title: str, msg: str):
    Popup(title=title,
          content=Label(text=msg),
          size_hint=(0.7, 0.3),
          auto_dismiss=True).open()


class MenuScreen(DBMixin, Screen):
    def on_pre_enter(self):
        entries = (
            self.session
            .query(Watchlist)
            .filter_by(user_id=self.current_user.user_id)
            .all()
        )
        reached = [
            e for e in entries
            if e.master.current_price >= (e.target_price or float('inf'))
        ]
        self.ids.summary_label.text = (
            f"Tracking {len(entries)} coins; {len(reached)} reached."
        )

    def select_main_app(self):
        self.manager.current = 'main_navigation'


class NewEntryScreen(DBMixin, Screen):
    def on_pre_enter(self):
        self.ids.feedback_label.text = ""

    def add_coin(self):
        self._name = self.ids.name_input.text.strip()
        self._sym  = self.ids.symbol_input.text.strip().upper()
        tgt         = self.ids.target_input.text.strip()

        if not self._name or not self._sym:
            return _popup("Error", "Enter both name & symbol.")

        threading.Thread(target=self._worker, daemon=True).start()

    def _worker(self):
        try:
            coins = cg.get_coins_list()
        except:
            return Clock.schedule_once(
                lambda dt: _popup("Error", "Cannot reach CoinGecko."), 0)

        match = next((
            c for c in coins
            if c["symbol"].lower()==self._sym.lower()
            and c["name"].lower()==self._name.lower()
        ), None)
        if not match:
            return Clock.schedule_once(
                lambda dt: _popup("Invalid", f"No match for {self._name}/{self._sym}"), 0)

        coin_id = match["id"]
        try:
            data = cg.get_price(ids=coin_id, vs_currencies="usd")
            price = float(data[coin_id]["usd"])
        except:
            return Clock.schedule_once(
                lambda dt: _popup("Error", f"Couldn’t fetch price for {self._sym}"), 0)

        master = (
            self.session
            .query(WatchCryptoMaster)
            .filter_by(symbol=self._sym).first()
        )
        if master:
            master.name          = self._name
            master.current_price = price
        else:
            master = WatchCryptoMaster(
                name=self._name,
                symbol=self._sym,
                current_price=price
            )
            self.session.add(master)
        self.session.commit()

        exists = (
            self.session
            .query(UserWatchCrypto)
            .filter_by(user_id=self.current_user.user_id, crypto_id=master.id)
            .first()
        )
        if exists:
            return Clock.schedule_once(
                lambda dt: _popup("Duplicate", f"{self._sym} already in your list."), 0)

        link = UserWatchCrypto(
            user_id=self.current_user.user_id,
            crypto_id=master.id,
            target_price=float(self.ids.target_input.text)
                         if self.ids.target_input.text else None
        )
        self.session.add(link)
        self.session.commit()

        def done(dt):
            _popup("Added", f"{self._sym} added at ${price:.2f}")
            self.ids.feedback_label.text = f"{self._sym} added."
            self.ids.name_input.text = ""
            self.ids.symbol_input.text = ""
            self.ids.target_input.text = ""
        Clock.schedule_once(done, 0)


class ViewWatchlistScreen(DBMixin, Screen):
    def on_pre_enter(self):
        self.refresh()

    def refresh(self):
        layout = self.ids.watchlist_layout
        layout.clear_widgets()
        links = (
            self.session
            .query(UserWatchCrypto)
            .filter_by(user_id=self.current_user.user_id)
            .all()
        )
        if not links:
            layout.add_widget(Label(text="No coins.", size_hint_y=None, height=40))
            return

        for uw in links:
            price = uw.crypto.current_price
            tgt   = uw.target_price
            hit   = tgt and price>=tgt
            pre, suf = ("[color=00ff00]", "[/color]") if hit else ("","")
            txt = f"{uw.crypto.name} ({uw.crypto.symbol}): ${price:.2f}"
            if tgt: txt += f"  tgt={tgt:.2f}"
            layout.add_widget(Label(
                text=pre+txt+suf, markup=True,
                size_hint_y=None, height=40
            ))


class RefreshPricesScreen(DBMixin, Screen):
    def on_pre_enter(self):
        self.ids.refresh_feedback.text = ""

    def refresh_prices(self):
        links = (
            self.session
            .query(UserWatchCrypto)
            .filter_by(user_id=self.current_user.user_id)
            .all()
        )
        if not links:
            return _popup("Empty", "Watchlist is empty.")

        try:
            cg_list = cg.get_coins_list()
            sym2id  = {
                c["symbol"].lower(): c["id"]
                for c in cg_list
                if c["symbol"].lower() in [uw.crypto.symbol.lower() for uw in links]
            }
            ids_str = ",".join(sym2id.values())
            price_map = cg.get_price(ids=ids_str, vs_currencies="usd")
        except:
            return _popup("Error", "Failed to fetch prices.")

        for uw in links:
            cid = sym2id.get(uw.crypto.symbol.lower())
            if cid in price_map:
                uw.crypto.current_price = price_map[cid]["usd"]
                time.sleep(1.2)
        self.session.commit()
        _popup("Done", "Prices updated.")
