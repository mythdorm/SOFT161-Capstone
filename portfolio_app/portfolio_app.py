import threading
from datetime import date, timedelta

from kivy.clock import Clock
from kivy.uix.screenmanager import Screen
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.properties import ListProperty, StringProperty

from pycoingecko import CoinGeckoAPI

from installer.db_mixin import DBMixin
from installer.database import (CryptoCurrencies, PortfolioEntry, CryptoPortfolio, UserCrypto)

coin_api = CoinGeckoAPI()
def show_popup(title: str, msg: str):
    Popup(title=title,
          content=Label(text=msg),
          size_hint=(0.7, 0.3),
          auto_dismiss=True).open()

class PortfolioHomeScreen(DBMixin, Screen):
    def select_main_app(self):
        self.manager.current = 'main_navigation'

class NewCryptoScreen(DBMixin, Screen):
    symbol = ListProperty()
    user_crypto_entry = StringProperty()
    def on_pre_enter(self):
        self.refresh_user_data()
    def refresh_user_data(self):
        links = (self.session
                 .query(UserCrypto)
                 .filter_by(user_id=self.current_user.user_id)
                 .all())
        self.symbol = [l.crypto.symbol for l in links]
        self.user_crypto_entry = "  ".join(self.symbol)

    @staticmethod
    def _add_crypto(session, name, symbol, current_value):
        crypto = CryptoCurrencies(name=name, symbol=symbol, current_price=current_value)
        session.add(crypto)
        session.commit()

    def add_crypto(self):
        self._name_in   = self.ids.name_input.text.strip()
        self._symbol_in = self.ids.symbol_input.text.strip().upper()
        if not self._name_in or not self._symbol_in:
            return show_popup("Error", "Name & Symbol cannot be empty.")
        threading.Thread(target=self._add_crypto_worker, daemon=True).start()

    def _add_crypto_worker(self):
        name_in   = self._name_in
        symbol_in = self._symbol_in
        try:
            coins = coin_api.get_coins_list()
        except Exception:
            return Clock.schedule_once(lambda dt: show_popup("Error", "Cannot reach CoinGecko API."), 0)
        match = next((c for c in coins
                      if c['symbol'].lower() == symbol_in.lower()
                      and c['name'].lower()   == name_in.lower()), None)
        if not match:
            return Clock.schedule_once(
                lambda dt: show_popup(
                    "Invalid Coin",
                    f"No match for “{name_in}” / “{symbol_in}” on CoinGecko."
                ), 0)

        cg_id = match['id']
        try:
            data  = coin_api.get_price(ids=cg_id, vs_currencies='usd')
            price = float(data[cg_id]['usd'])
        except Exception:
            return Clock.schedule_once(
                lambda dt: show_popup("Price Error",
                                      f"Couldn’t fetch price for {name_in} ({symbol_in})."),
                0)
        curr = (self.session
                .query(CryptoCurrencies)
                .filter_by(symbol=symbol_in)
                .first())
        if curr:
            curr.name          = name_in
            curr.current_price = price
        else:
            curr = CryptoCurrencies(
                name          = name_in,
                symbol        = symbol_in,
                current_price = price
            )
            self.session.add(curr)
        self.session.commit()
        exists = (self.session
                  .query(UserCrypto)
                  .filter_by(user_id=self.current_user.user_id,
                             crypto_id=curr.crypto_id)
                  .first())
        if exists:
            return Clock.schedule_once(
                lambda dt: show_popup("Duplicate",
                                      f"{symbol_in} already in your list."), 0)
        uc = UserCrypto(user_id=self.current_user.user_id,
                        crypto_id=curr.crypto_id)
        self.session.add(uc)
        self.session.commit()
        def done(dt):
            show_popup("Success", f"{symbol_in} added at ${price:.2f}")
            self.refresh_user_data()
        Clock.schedule_once(done, 0)

class NewPortfolioScreen(DBMixin, Screen):
    symbol = ListProperty()
    def on_pre_enter(self):
        self.refresh_user_data()
    def refresh_user_data(self):
        user_coins = (
            self.session
            .query(UserCrypto)
            .filter_by(user_id=self.current_user.user_id)
            .all()
        )
        self.symbol = [uc.crypto.symbol for uc in user_coins]
        print(f"[DEBUG] Available symbols for new entry: {self.symbol}")
    def add_portfolio_entry(self):
        sym     = self.ids.spinner_symbol.text.upper()
        qty_txt = self.ids.input_quantity.text.strip()
        if sym not in self.symbol:
            return show_popup("Error", "Please select a valid crypto.")
        try:
            qty = float(qty_txt)
        except ValueError:
            return show_popup("Error", "Quantity must be numeric.")
        if qty <= 0:
            return show_popup("Error", "Quantity must be > 0.")
        d, m, y = (self.ids.spinner_day.text,
                   self.ids.spinner_month.text,
                   self.ids.spinner_year.text)
        if not (d.isdigit() and m.isdigit() and y.isdigit()):
            return show_popup("Error", "Select Day/Month/Year.")
        try:
            purchase_dt = date(int(y), int(m), int(d))
        except ValueError:
            return show_popup("Error", "Invalid date combination.")
        today = date.today()
        if purchase_dt > today:
            return show_popup("Error", "Cannot pick a future date.")
        if purchase_dt < today - timedelta(days=365):
            return show_popup("Error", "Date > 365 days ago not allowed.")
        existing = (self.session
                    .query(CryptoPortfolio)
                    .join(PortfolioEntry)
                    .join(CryptoCurrencies)
                    .filter(CryptoPortfolio.user_id==self.current_user.user_id,
                            CryptoCurrencies.symbol==sym)
                    .first())
        if existing:
            ent = existing.entry
            ent.quantity += qty
            ent.date      = purchase_dt
            self.session.commit()
            return show_popup("Updated",
                              f"Added +{qty} to your {sym} entry.")
        curr = (self.session
                .query(CryptoCurrencies)
                .filter_by(symbol=sym).first())
        if not curr:
            return show_popup("Error", f"{sym} not found in master list.")
        entry = PortfolioEntry(
            crypto_id      = curr.crypto_id,
            quantity       = qty,
            date           = purchase_dt,
            purchase_price = curr.current_price
        )
        self.session.add(entry)
        self.session.commit()
        link = CryptoPortfolio(
            user_id  = self.current_user.user_id,
            entry_id = entry.entry_id
        )
        self.session.add(link)
        self.session.commit()
        show_popup("Added",
                   f"New entry {sym} × {qty} on {purchase_dt:%d-%m-%Y}")
        self.refresh_user_data()

class PortfolioValueScreen(DBMixin, Screen):
    def on_pre_enter(self):
        self.ids.refresh_label.text = "Loading…"
        threading.Thread(target=self._compute_value, daemon=True).start()
    def _compute_value(self):
        rows = (self.session
                .query(PortfolioEntry, CryptoCurrencies)
                .join(CryptoPortfolio, CryptoPortfolio.entry_id==PortfolioEntry.entry_id)
                .join(CryptoCurrencies, CryptoCurrencies.crypto_id==PortfolioEntry.crypto_id)
                .filter(CryptoPortfolio.user_id==self.current_user.user_id)
                .all())
        ids     = [coin.name for _, coin in rows]
        prices  = {}
        if ids:
            try:
                resp = coin_api.get_price(ids=",".join(ids), vs_currencies='usd')
                prices = {cid: resp.get(cid,{}).get('usd',0.0) for cid in ids}
            except Exception:
                prices = {}
        lines = []
        for entry, coin in rows:
            curr     = prices.get(coin.name, 0.0)
            invested = entry.quantity * entry.purchase_price
            current  = entry.quantity * curr
            pct      = ((curr - entry.purchase_price) / entry.purchase_price * 100
                        if entry.purchase_price else 0.0)
            lines.append(f"{coin.symbol}: ${current:.2f}  ({pct:+.1f}%)")

        text = "\n".join(lines) or "No portfolio entries."
        Clock.schedule_once(lambda dt: self.ids.refresh_label.setter('text')(self.ids.refresh_label, text), 0)

class EntryDeleteScreen(DBMixin, Screen):
    def on_pre_enter(self):
        self.refresh_user_data()
    def refresh_user_data(self):
        links = (self.session
                 .query(CryptoPortfolio)
                 .filter_by(user_id=self.current_user.user_id)
                 .all())
        syms = [l.entry.crypto.symbol for l in links]
        self.ids.entries_label.text = "  ".join(syms)

    def delete_entry(self):
        sym = self.ids.delete_input.text.strip().upper()
        link = (self.session
                .query(CryptoPortfolio)
                .join(PortfolioEntry)
                .join(CryptoCurrencies)
                .filter(CryptoPortfolio.user_id==self.current_user.user_id,
                        CryptoCurrencies.symbol==sym)
                .order_by(PortfolioEntry.entry_id.desc())
                .first())
        if not link:
            return show_popup("Not Found", f"No entry for {sym}.")
        self.session.delete(link)
        self.session.delete(link.entry)
        self.session.commit()
        show_popup("Deleted", f"Removed one {sym} entry.")
        self.refresh_user_data()

class CryptoDeleteScreen(DBMixin, Screen):
    def on_pre_enter(self):
        self.refresh_user_data()
    def refresh_user_data(self):
        links = (self.session
                 .query(CryptoPortfolio)
                 .filter_by(user_id=self.current_user.user_id)
                 .all())
        syms = [l.entry.crypto.symbol for l in links]
        self.ids.crypto_list_label.text = "  ".join(f"-{s}-" for s in syms)
    def remove_crypto(self):
        sym = self.ids.crypto_input_delete.text.strip().upper()
        curr = self.session.query(CryptoCurrencies).filter_by(symbol=sym).first()
        if not curr:
            return show_popup("Not Found", f"{sym} isn’t in the database.")
        ref = (self.session.query(CryptoPortfolio)
               .join(PortfolioEntry)
               .filter(PortfolioEntry.crypto_id==curr.crypto_id)
               .first())
        if ref:
            return show_popup("Cannot Delete",
                              f"{sym} is still in your portfolio.")
        self.session.delete(curr)
        self.session.commit()
        show_popup("Deleted", f"Crypto {sym} removed.")
        self.refresh_user_data()